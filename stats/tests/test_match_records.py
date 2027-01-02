"""What a match record accepts and refuses: statuses, scores, duplicates, drafts,
sources, and how the matches entered before this change were carried over."""

import datetime
import secrets

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from stats.models import Match, MatchEvent, MatchSource, Player
from stats.services import leaderboards
from stats.services.sources import Trust, trust_level
from stats.services.standings import build_league_table

from .factories import add_event, add_source, make_match, make_player, make_season, make_team, score_match

Status = Match.Status


class MatchTestCase(TestCase):
    def setUp(self):
        self.dynamos = make_team("Dynamos")
        self.caps = make_team("CAPS United")
        self.season = make_season()

    def match(self, **extra):
        """An unsaved match, ready for full_clean()."""
        values = {"date": timezone.localdate() - datetime.timedelta(days=1), "time": datetime.time(15),
                  "home_team": self.dynamos, "away_team": self.caps, "season": self.season, **extra}
        return Match(**values)

    def assertRefused(self, match, field, text=""):
        with self.assertRaises(ValidationError) as caught:
            match.full_clean()
        self.assertIn(field, caught.exception.message_dict)
        self.assertIn(text, str(caught.exception))

    def points(self):
        return {row.team.name: row.points for row in build_league_table(self.season)}


class ScoreRuleTests(MatchTestCase):
    def test_normal_result_is_accepted(self):
        self.match(match_status=Status.FINISHED, home_score=2, away_score=1,
                   home_half_time=1, away_half_time=1, matchweek=5).full_clean()

    def test_finished_match_needs_a_score(self):
        self.assertRefused(self.match(match_status=Status.FINISHED), "__all__", "Type the full-time score")

    def test_database_also_refuses_a_result_without_a_score(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.match(match_status=Status.FINISHED).save()

    def test_half_a_score_is_refused(self):
        self.assertRefused(self.match(match_status=Status.FINISHED, home_score=2), "away_score")

    def test_half_time_cannot_be_higher_than_full_time(self):
        self.assertRefused(self.match(match_status=Status.FINISHED, home_score=1, away_score=0,
                                      home_half_time=2, away_half_time=0), "home_half_time")

    def test_fixture_cannot_have_a_score(self):
        for status in Match.WITHOUT_SCORE:
            with self.subTest(status=status):
                self.assertRefused(self.match(match_status=status, status_note="x", home_score=0, away_score=0),
                                   "match_status")

    def test_future_match_cannot_be_finished(self):
        tomorrow = timezone.localdate() + datetime.timedelta(days=1)
        for status in Match.STARTED:
            with self.subTest(status=status):
                self.assertRefused(self.match(date=tomorrow, match_status=status, home_score=1, away_score=0),
                                   "date", "hasn't kicked off yet")


class DuplicateTests(MatchTestCase):
    def test_same_match_twice_is_refused(self):
        make_match(self.dynamos, self.caps, finished=True)
        self.assertRefused(self.match(), "__all__", "already recorded")
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.match().save()

    def test_return_match_and_next_season_are_fine(self):
        make_match(self.dynamos, self.caps, finished=True)
        self.match(home_team=self.caps, away_team=self.dynamos).full_clean()
        next_season = make_season("2027", teams=[self.dynamos, self.caps])
        self.match(season=next_season).full_clean()

    def test_abandoned_match_can_be_replayed(self):
        make_match(self.dynamos, self.caps, status=Status.ABANDONED)
        self.match().full_clean()


class UnusualStatusTests(MatchTestCase):
    def test_awarded_and_cancelled_need_a_reason(self):
        self.assertRefused(self.match(match_status=Status.AWARDED, home_score=3, away_score=0), "status_note")
        self.assertRefused(self.match(match_status=Status.CANCELLED), "status_note")

    def test_postponed_and_cancelled_do_not_reach_the_table(self):
        make_match(self.dynamos, self.caps, status=Status.POSTPONED)
        make_match(self.caps, self.dynamos, status=Status.CANCELLED)
        self.assertEqual([row.played for row in build_league_table(self.season)], [0, 0])

    def test_abandoned_counts_only_if_the_score_stands(self):
        match = make_match(self.dynamos, self.caps, status=Status.ABANDONED, home_score=1, away_score=0)
        add_event(match, player=make_player(self.dynamos))
        self.assertEqual(self.points()["Dynamos"], 0)
        self.assertEqual(len(leaderboards.top_scorers(self.season)), 0)
        match.score_stands = True
        match.full_clean()
        match.save()
        self.assertEqual(self.points()["Dynamos"], 3)
        self.assertEqual(len(leaderboards.top_scorers(self.season)), 1)

    def test_score_stands_is_only_for_abandoned_matches(self):
        self.assertRefused(self.match(match_status=Status.FINISHED, home_score=1, away_score=0, score_stands=True),
                           "score_stands")

    def test_overturned_result_moves_the_points_and_removes_the_players_numbers(self):
        """Ended 1-0 to Dynamos, then awarded 3-0 to CAPS."""
        match = make_match(self.dynamos, self.caps, finished=True, home_score=1)
        striker = make_player(self.dynamos)
        make_player(self.dynamos, position=Player.Position.GOALKEEPER)
        add_event(match, player=striker)
        add_event(match, player=striker, event_type=MatchEvent.EventType.ASSIST)

        match.match_status, match.status_note = Status.AWARDED, "Dynamos fielded an ineligible player."
        match.home_score_on_pitch, match.away_score_on_pitch = 1, 0
        score_match(match, 0, 3)
        match.full_clean()

        self.assertEqual(self.points(), {"CAPS United": 3, "Dynamos": 0})
        for leaders in (leaderboards.top_scorers, leaderboards.top_assists, leaderboards.top_clean_sheets):
            self.assertEqual(list(leaders(self.season)), [])
        self.assertEqual(match.events.count(), 2, "the goals stay in the history")

        page = self.client.get(reverse("match_detail", args=[match.pk]))
        self.assertContains(page, "0 - 3")
        self.assertContains(page, "Dynamos fielded an ineligible player.")
        self.assertNotContains(page, striker.name)


class DraftTests(MatchTestCase):
    def test_draft_is_hidden_everywhere(self):
        match = make_match(self.dynamos, self.caps, finished=True, home_score=4, is_published=False)
        add_event(match, player=make_player(self.dynamos, "Hidden Scorer"))
        self.assertEqual(self.points()["Dynamos"], 0)
        self.assertEqual(len(leaderboards.top_scorers(self.season)), 0)
        self.assertEqual(self.client.get(reverse("match_detail", args=[match.pk])).status_code, 404)
        for page in (reverse("index"), reverse("results_and_fixtures"), reverse("team_detail", args=[self.dynamos.pk])):
            self.assertNotContains(self.client.get(page), "4 - 0")


class SourceTests(MatchTestCase):
    def test_trust_level_comes_from_the_sources_of_the_score(self):
        match = make_match(self.dynamos, self.caps, finished=True)
        self.assertEqual(trust_level(match), Trust.UNVERIFIED)
        add_source(match, "Fan page", covers_score=False, covers_scorers=True)
        self.assertEqual(trust_level(match), Trust.UNVERIFIED, "it says nothing about the score")
        add_source(match, "Dynamos Facebook page")
        self.assertEqual(trust_level(match), Trust.SINGLE)
        add_source(match, "A journalist")
        self.assertEqual(trust_level(match), Trust.MULTIPLE)
        add_source(match, "PSL Facebook page", is_official=True)
        self.assertEqual(trust_level(match), Trust.OFFICIAL)

    def test_source_must_cover_something(self):
        with self.assertRaises(ValidationError):
            MatchSource(match=make_match(self.dynamos, self.caps), name="X", covers_score=False).full_clean()


class PageTests(MatchTestCase):
    def test_match_page_shows_source_gaps_matchweek_and_half_time(self):
        match = make_match(self.dynamos, self.caps, finished=True, home_score=2, away_score=1,
                           home_half_time=1, away_half_time=0, matchweek=7)
        add_source(match, url="https://example.com/post", is_official=True)
        page = self.client.get(reverse("match_detail", args=[match.pk]))
        for text in ("2 - 1", "Half-time 1 - 0", "Matchweek 7", "0 of 3 scorers known", "Official",
                     'href="https://example.com/post"'):
            self.assertContains(page, text)

    def test_postponed_match_is_listed_with_its_reason(self):
        make_match(self.dynamos, self.caps, status=Status.POSTPONED, status_note="Waterlogged pitch", matchweek=3)
        page = self.client.get(reverse("results_and_fixtures"))
        self.assertContains(page, "Postponed and cancelled")
        self.assertContains(page, "Waterlogged pitch")


class AdminEntryTests(MatchTestCase):
    """The same checks, through the real admin form."""

    def setUp(self):
        super().setUp()
        self.admin = get_user_model().objects.create_superuser(
            username="admin", email="admin@example.com", password=secrets.token_urlsafe(16)
        )
        self.client.force_login(self.admin)

    def post(self, match=None, sources=(), events=(), **changes):
        data = {
            "season": self.season.pk, "matchweek": "5", "date": "2026-03-07", "time": "15:00", "venue": "",
            "home_team": self.dynamos.pk, "away_team": self.caps.pk, "match_status": "FINISHED",
            "home_score": "2", "away_score": "1", "is_published": "on", **changes,
        }
        for prefix, rows in (("sources", sources), ("events", events)):
            data |= {f"{prefix}-TOTAL_FORMS": len(rows), f"{prefix}-INITIAL_FORMS": 0}
            for number, row in enumerate(rows):
                data |= {f"{prefix}-{number}-{name}": value for name, value in row.items()}
        url = reverse("admin:stats_match_change", args=[match.pk]) if match else reverse("admin:stats_match_add")
        return self.client.post(url, {k: v for k, v in data.items() if v is not None})

    psl_page = {"name": "PSL Facebook page", "is_official": "on", "covers_score": "on"}

    def test_result_with_source_and_no_scorers_is_saved(self):
        self.assertEqual(self.post(sources=[self.psl_page]).status_code, 302)
        match = Match.objects.get()
        self.assertEqual((match.home_score, match.away_score, match.matchweek), (2, 1, 5))
        self.assertEqual(match.sources.get().added_by, self.admin)
        self.assertEqual(self.points()["Dynamos"], 3)

    def test_published_result_needs_a_source_but_a_draft_does_not(self):
        self.assertContains(self.post(), "Add the source of this score")
        self.assertFalse(Match.objects.exists())
        self.assertEqual(self.post(is_published=None).status_code, 302)

    def test_old_result_can_be_edited_without_a_source_until_its_score_changes(self):
        old = make_match(self.dynamos, self.caps, finished=True, home_score=2, away_score=1)
        self.assertEqual(self.post(old, venue="Rufaro").status_code, 302)
        self.assertContains(self.post(old, home_score="3"), "Add the source of this score")

    def test_too_many_goals_are_refused(self):
        goals = [{"event_type": "GOAL", "team": self.caps.pk}] * 2
        response = self.post(sources=[self.psl_page], events=goals)
        self.assertContains(response, "CAPS United have 2 goal(s) recorded, but the score gives them 1")
        self.assertFalse(Match.objects.exists())

    def test_event_page_also_checks_the_score(self):
        match = make_match(self.dynamos, self.caps, finished=True, home_score=1)
        add_event(match, team=self.dynamos)
        response = self.client.post(reverse("admin:stats_matchevent_add"),
                                    {"match": match.pk, "event_type": "GOAL", "team": self.dynamos.pk})
        self.assertContains(response, "but the score gives them 1")

    def test_needs_checking_filter(self):
        unsourced = make_match(self.dynamos, self.caps, finished=True)
        sourced = make_match(self.caps, self.dynamos, finished=True)
        add_source(sourced)
        for choice in ("no_source", "empty_draw"):
            response = self.client.get(reverse("admin:stats_match_changelist") + f"?check={choice}")
            self.assertEqual(list(response.context["cl"].queryset), [unsourced])


class CarryOldMatchesOverTests(TransactionTestCase):
    """Migrations 0021-0023 on a database that already has matches."""

    before = [("stats", "0020_season_required_retire_old_team_fields")]
    after = [("stats", "0023_match_rules")]

    def setUp(self):
        executor = MigrationExecutor(connection)
        executor.migrate(self.before)
        apps = executor.loader.project_state(self.before).apps
        Team, self.OldMatch = apps.get_model("stats", "Team"), apps.get_model("stats", "Match")
        psl = apps.get_model("stats", "Competition").objects.create(name="PSL", short_name="PSL", slug="psl")
        self.old_season = apps.get_model("stats", "Season").objects.create(
            competition=psl, name="2026", slug="psl-2026", start_date=datetime.date(2026, 3, 6))
        self.home, self.away = (
            Team.objects.create(name=n, city="Harare", founded_year=1963, homeground="Rufaro") for n in ("A", "B"))

    def tearDown(self):
        self.OldMatch.objects.all().delete()
        self.migrate([node for node in MigrationExecutor(connection).loader.graph.leaf_nodes()])

    def migrate(self, target):
        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        executor.migrate(target)

    def old_match(self, home, away, **extra):
        return self.OldMatch.objects.create(season=self.old_season, home_team=home, away_team=away, venue="Rufaro",
                                            date=datetime.date(2026, 3, 6), time=datetime.time(15), **extra)

    def test_scores_are_kept_and_fixtures_become_empty(self):
        played = self.old_match(self.home, self.away, match_status="FINISHED", home_score=2, away_score=1)
        fixture = self.old_match(self.away, self.home, match_status="SCHEDULED")
        self.migrate(self.after)
        kept = Match.objects.get(pk=played.pk)
        self.assertEqual((kept.home_score, kept.away_score, kept.is_published), (2, 1, True))
        self.assertEqual(trust_level(kept), Trust.UNVERIFIED)
        self.assertFalse(Match.objects.get(pk=fixture.pk).has_score)

    def test_double_entry_stops_the_move_with_a_list(self):
        self.old_match(self.home, self.away)
        self.old_match(self.home, self.away)
        with self.assertRaisesMessage(RuntimeError, "A v B (psl-2026, 2 times)"):
            self.migrate(self.after)
