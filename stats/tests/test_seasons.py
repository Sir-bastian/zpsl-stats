"""Competitions, seasons, clubs per season and point deductions: the rules that
stop wrong data being saved, the season switcher logic, and the move of the old
data into PSL 2026."""

import datetime

from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection
from django.db.migrations.executor import MigrationExecutor
from django.test import RequestFactory, TestCase, TransactionTestCase

from stats.models import Match, PointDeduction, Season, SeasonTeam
from stats.services.seasons import default_season, season_query, selected_season, use_season

from .factories import make_competition, make_season, make_team


class SeasonRuleTests(TestCase):
    def test_slug_is_filled_in_from_competition_and_name(self):
        self.assertEqual(make_season("2027").slug, "psl-2027")

    def test_season_cannot_end_before_it_starts(self):
        season = make_season()
        season.end_date = season.start_date - datetime.timedelta(days=1)
        with self.assertRaises(ValidationError) as error:
            season.full_clean()
        self.assertIn("end_date", error.exception.message_dict)

    def test_only_one_current_season_per_competition(self):
        make_season("2026")  # current
        second = Season(competition=make_competition(), name="2027", start_date=datetime.date(2027, 2, 26),
                        is_current=True)
        with self.assertRaises(ValidationError) as error:
            second.full_clean()
        self.assertIn("is_current", error.exception.message_dict)
        with self.assertRaises(IntegrityError):  # the database refuses it too
            second.save()

    def test_same_season_name_twice_in_one_competition_is_refused(self):
        make_season("2026")
        with self.assertRaises(IntegrityError):
            Season.objects.create(competition=make_competition(), name="2026", slug="psl-2026-copy",
                                  start_date=datetime.date(2026, 3, 1))

    def test_a_club_can_only_be_in_a_season_once(self):
        team = make_team("Dynamos")  # joins the default season
        with self.assertRaises(IntegrityError):
            SeasonTeam.objects.create(season=make_season(), team=team)


class MatchSeasonRuleTests(TestCase):
    def test_both_clubs_must_be_in_the_matchs_season(self):
        season_2027 = make_season("2027", is_current=False)
        dynamos = make_team("Dynamos", season=season_2027)
        relegated = make_team("Relegated FC")  # only in 2026
        match = Match(season=season_2027, date=datetime.date(2027, 3, 1), time=datetime.time(15),
                      venue="Rufaro", home_team=dynamos, away_team=relegated)
        with self.assertRaises(ValidationError) as error:
            match.full_clean()
        self.assertEqual(
            error.exception.message_dict["away_team"],
            ["Relegated FC is not taking part in PSL 2027. Add the club to the season first."],
        )


class PointDeductionRuleTests(TestCase):
    def test_club_must_be_in_the_season(self):
        outsider = make_team("Outsider", season=None)
        deduction = PointDeduction(season=make_season(), team=outsider, points=3, reason="Test",
                                   date=datetime.date(2026, 5, 1))
        with self.assertRaises(ValidationError) as error:
            deduction.full_clean()
        self.assertIn("team", error.exception.message_dict)

    def test_zero_points_is_not_a_deduction(self):
        deduction = PointDeduction(season=make_season(), team=make_team(), points=0, reason="Test",
                                   date=datetime.date(2026, 5, 1))
        with self.assertRaises(ValidationError) as error:
            deduction.full_clean()
        self.assertIn("points", error.exception.message_dict)


class SeasonChoiceTests(TestCase):
    def setUp(self):
        self.requests = RequestFactory()
        self.psl_2026 = make_season("2026")
        self.psl_2027 = make_season("2027", is_current=False)
        cup = make_competition("Chibuku Cup", "Chibuku", display_order=1)
        self.cup_2026 = make_season("2026", competition=cup)  # current in its own competition

    def test_default_is_the_current_season_of_the_main_competition(self):
        self.assertEqual(default_season(), self.psl_2026)

    def test_without_any_current_season_the_newest_season_is_used(self):
        Season.objects.update(is_current=False)
        self.assertEqual(default_season(), self.psl_2027)

    def test_no_seasons_at_all(self):
        Match.objects.all().delete()
        Season.objects.all().delete()
        self.assertIsNone(default_season())
        self.assertEqual(season_query(self.requests.get("/")), "")

    def test_season_in_the_address_is_used_and_kept_in_links(self):
        request = self.requests.get("/", {"season": "chibuku-2026"})
        self.assertEqual(selected_season(request), self.cup_2026)
        self.assertEqual(season_query(request), "?season=chibuku-2026")

    def test_default_season_adds_nothing_to_links(self):
        request = self.requests.get("/")
        self.assertEqual(selected_season(request), self.psl_2026)
        self.assertEqual(season_query(request), "")

    def test_season_is_worked_out_once_per_page(self):
        request = self.requests.get("/", {"season": "psl-2027"})
        selected_season(request)
        with self.assertNumQueries(0):
            selected_season(request)
            season_query(request)

    def test_a_page_can_choose_its_season(self):
        request = self.requests.get("/")
        use_season(request, self.psl_2027)
        self.assertEqual(selected_season(request), self.psl_2027)
        self.assertEqual(season_query(request), "?season=psl-2027")


class MoveOldDataInto2026Tests(TransactionTestCase):
    """Migration 0019 moves the existing clubs and matches into PSL 2026."""

    before = [("stats", "0018_competitions_and_seasons")]
    after = [("stats", "0020_season_required_retire_old_team_fields")]

    def setUp(self):
        executor = MigrationExecutor(connection)
        executor.migrate(self.before)
        old_apps = executor.loader.project_state(self.before).apps
        Team = old_apps.get_model("stats", "Team")
        Match = old_apps.get_model("stats", "Match")
        team_info = {"city": "Harare", "founded_year": 1963, "homeground": "Rufaro"}
        self.dynamos = Team.objects.create(name="Dynamos", **team_info)
        self.caps = Team.objects.create(name="CAPS United", **team_info)
        Team.objects.create(name="Not In League", is_in_premier_league=False, **team_info)
        self.visitor = Team.objects.create(name="Visitor", is_in_premier_league=False, **team_info)
        Match.objects.create(home_team=self.dynamos, away_team=self.visitor, date=datetime.date(2026, 3, 6),
                             time=datetime.time(15), venue="Rufaro")
        Match.objects.create(home_team=self.caps, away_team=self.dynamos, date=datetime.date(2026, 4, 7),
                             time=datetime.time(15), venue="Rufaro")
        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        executor.migrate(self.after)

    def tearDown(self):
        MigrationExecutor(connection).migrate(MigrationExecutor(connection).loader.graph.leaf_nodes())

    def test_old_data_lands_in_psl_2026(self):
        season = Season.objects.get(slug="psl-2026")
        self.assertTrue(season.is_current)
        self.assertEqual(season.start_date, datetime.date(2026, 3, 6))  # the first match
        self.assertEqual(
            set(season.season_teams.values_list("team__name", flat=True)),
            {"Dynamos", "CAPS United", "Visitor"},  # league clubs + any club that played a match
        )
        self.assertEqual(Match.objects.filter(season=season).count(), 2)

    def test_the_two_cups_are_created_without_seasons(self):
        from stats.models import Competition

        cups = Competition.objects.filter(kind=Competition.Kind.CUP)
        self.assertEqual(set(cups.values_list("name", flat=True)), {"Chibuku Cup", "Munhumutapa Cup"})
        self.assertFalse(Season.objects.filter(competition__in=cups).exists())
