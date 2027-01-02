"""Every public page loads, shows honest content, and stays fast (few database queries)."""

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from stats.models import Competition, MatchEvent, Player

from .factories import (
    add_event,
    deduct_points,
    make_competition,
    make_match,
    make_player,
    make_season,
    make_team,
    score_match,
)


class PagesTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dynamos = make_team("Dynamos", logo="team_logos/dynamos_fc.jpg")
        cls.caps = make_team("CAPS United", logo="CAPS_United_(logo).png")
        cls.bosso = make_team("Highlanders")  # no badge
        cls.extra_teams = [make_team() for _ in range(15)]
        cls.striker = make_player(cls.dynamos, "Dynamos Striker")
        make_player(cls.dynamos, "Dynamos Keeper", position=Player.Position.GOALKEEPER)
        cls.defender = make_player(cls.caps, "CAPS Defender")
        cls.result = make_match(cls.dynamos, cls.caps, finished=True, home_score=2)
        add_event(cls.result, player=cls.striker, minute=12)
        add_event(cls.result, player=cls.defender, event_type=MatchEvent.EventType.OWN_GOAL, minute=50)
        cls.fixture = make_match(cls.bosso, cls.dynamos, days_ago=-7)
        for i, team in enumerate(cls.extra_teams):
            opponent = cls.extra_teams[i - 1]
            score_match(make_match(team, opponent, finished=True, days_ago=10 + i), i % 3, 1)

    def get(self, name, *args):
        return self.client.get(reverse(name, args=args))


class PageLoadTests(PagesTestCase):
    def test_every_page_loads(self):
        pages = [
            ("index",),
            ("standings",),
            ("results_and_fixtures",),
            ("match_detail", self.result.pk),
            ("match_detail", self.fixture.pk),
            ("team_detail", self.dynamos.pk),
            ("team_detail", self.bosso.pk),
        ]
        for name, *args in pages:
            with self.subTest(page=name, args=args):
                self.assertEqual(self.get(name, *args).status_code, 200)

    def test_missing_match_and_team_give_404(self):
        self.assertEqual(self.get("match_detail", 999999).status_code, 404)
        self.assertEqual(self.get("team_detail", 999999).status_code, 404)


class HonestContentTests(PagesTestCase):
    def test_no_fake_live_scores_and_unofficial_notice_shown(self):
        html = self.get("index").content.decode()
        self.assertNotIn("LIVE SCORES", html)
        self.assertIn("independent, unofficial statistics website", html)

    def test_menu_lists_real_clubs(self):
        html = self.get("standings").content.decode()
        self.assertIn(reverse("team_detail", args=[self.dynamos.pk]), html)

    def test_shared_stylesheet_and_icons_are_linked_correctly(self):
        html = self.get("standings").content.decode()
        self.assertIn('href="/static/stats/css/base.css"', html)
        self.assertIn("bootstrap-icons", html)

    def test_badges_work_with_both_stored_formats_and_missing_badge_shows_placeholder(self):
        html = self.get("index").content.decode()
        self.assertIn("/static/stats/images/team_logos/dynamos_fc.jpg", html)
        self.assertIn("/static/stats/images/team_logos/CAPS_United_(logo).png", html)
        team_html = self.get("team_detail", self.bosso.pk).content.decode()
        self.assertIn("team-badge-placeholder", team_html)

    def test_badge_file_that_does_not_exist_shows_placeholder_instead_of_crashing(self):
        """Bug found while testing in production mode: a wrong badge file name crashed the page."""
        self.caps.logo = "team_logos/no-such-file.png"
        self.caps.save()
        with self.assertLogs("stats.templatetags.stats_extras", level="WARNING"):
            response = self.get("team_detail", self.caps.pk)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "team-badge-placeholder")

    def test_home_fixture_shows_kick_off_time(self):
        self.assertContains(self.get("index"), "15:00")

    def test_social_links_are_well_formed(self):
        self.dynamos.twitter_handle = "@DynamosFC"
        self.dynamos.instagram_handle = "dynamos_fc"
        self.dynamos.save()
        html = self.get("team_detail", self.dynamos.pk).content.decode()
        self.assertIn('href="https://x.com/DynamosFC"', html)
        self.assertIn('href="https://www.instagram.com/dynamos_fc"', html)


class MatchPageTests(PagesTestCase):
    def test_own_goal_shown_for_benefiting_team(self):
        response = self.get("match_detail", self.result.pk)
        self.assertContains(response, "(OG)")
        self.assertContains(response, "2 - 0")

    def test_event_whose_player_was_deleted_does_not_crash(self):
        """Bug fix: this used to be a 500 error."""
        MatchEvent.objects.filter(player=self.striker).update(player=None)
        response = self.get("match_detail", self.result.pk)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Unknown player")

    def test_match_without_events_says_so(self):
        match = make_match(self.bosso, self.caps, finished=True, days_ago=30)
        self.assertContains(self.get("match_detail", match.pk), "Match events not yet confirmed")


class SeasonSwitcherTests(PagesTestCase):
    """Every page shows one season; ?season=... in the address chooses which."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.season_2026 = make_season("2026")
        cls.season_2025 = make_season("2025", is_current=False)
        cls.old_club = make_team("Old Club", season=cls.season_2025)
        cls.old_match = score_match(
            make_match(cls.old_club, cls.dynamos, finished=True, season=cls.season_2025, days_ago=400), 2, 0
        )

    def test_default_season_is_the_current_one(self):
        response = self.get("standings")
        self.assertEqual(response.context["season"], self.season_2026)
        self.assertNotContains(response, "Old Club")

    def test_choosing_a_season_changes_the_data(self):
        response = self.client.get(reverse("standings") + "?season=psl-2025")
        self.assertEqual(response.context["season"], self.season_2025)
        self.assertContains(response, "Old Club")
        self.assertNotContains(response, "Highlanders")

    def test_links_keep_the_chosen_season(self):
        html = self.client.get(reverse("index") + "?season=psl-2025").content.decode()
        self.assertIn(reverse("standings") + "?season=psl-2025", html)
        self.assertIn(reverse("team_detail", args=[self.old_club.pk]) + "?season=psl-2025", html)

    def test_links_on_the_default_season_stay_clean(self):
        html = self.get("index").content.decode()
        self.assertIn(f'href="{reverse("standings")}"', html)

    def test_unknown_season_falls_back_to_the_default(self):
        response = self.client.get(reverse("standings") + "?season=nonsense")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["season"], self.season_2026)

    def test_season_menu_lists_every_season_and_marks_the_chosen_one(self):
        html = self.client.get(reverse("standings") + "?season=psl-2025").content.decode()
        self.assertIn('<option value="psl-2025" selected>PSL 2025</option>', html)
        self.assertIn('<option value="psl-2026">PSL 2026</option>', html)

    def test_club_menu_lists_only_clubs_in_the_chosen_season(self):
        html = self.client.get(reverse("standings") + "?season=psl-2025").content.decode()
        self.assertIn(f'{reverse("team_detail", args=[self.old_club.pk])}?season=psl-2025', html)
        self.assertNotIn(f'{reverse("team_detail", args=[self.bosso.pk])}?season=psl-2025', html)

    def test_match_page_shows_its_own_season(self):
        response = self.get("match_detail", self.old_match.pk)
        self.assertContains(response, "Premier Soccer League 2025")
        self.assertContains(response, reverse("results_and_fixtures") + "?season=psl-2025")

    def test_team_page_for_a_season_the_club_missed(self):
        response = self.client.get(reverse("team_detail", args=[self.old_club.pk]))
        self.assertContains(response, "Old Club did not take part in PSL 2026.")
        response = self.client.get(reverse("team_detail", args=[self.old_club.pk]) + "?season=psl-2025")
        self.assertEqual(response.context["team_rank"], 1)  # beat Dynamos 2-0

    def test_cup_season_has_no_league_table(self):
        cup = make_competition("Chibuku Cup", "Chibuku", kind=Competition.Kind.CUP)
        make_season("2026", competition=cup, teams=[self.dynamos, self.caps])
        response = self.client.get(reverse("standings") + "?season=chibuku-2026")
        self.assertContains(response, "Chibuku 2026 is a cup, so it has no league table.")

    def test_point_deduction_is_explained_under_the_table(self):
        deduct_points(self.season_2026, self.caps, 3, reason="Fielded an ineligible player")
        response = self.get("standings")
        self.assertContains(response, "CAPS United: 3 points deducted on")
        self.assertContains(response, "Fielded an ineligible player")


class EmptySiteTests(PagesTestCase):
    """A brand-new site with no season yet must not crash."""

    @classmethod
    def setUpTestData(cls):
        pass  # no data at all

    def test_pages_load_without_any_season(self):
        for name in ("index", "standings", "results_and_fixtures"):
            with self.subTest(page=name):
                response = self.get(name)
                self.assertEqual(response.status_code, 200)
        self.assertContains(self.get("standings"), "No season has been set up yet.")


class QueryBudgetTests(PagesTestCase):
    """Pages must stay fast on mobile data: the number of database queries must not
    grow with the number of clubs or players (the standings page used to need ~105).

    Each page pays a fixed cost for seasons: choosing the season, the season menu
    and the club menu (one query each)."""

    BUDGETS = {"index": 11, "standings": 6, "results_and_fixtures": 6}

    def test_pages_stay_within_query_budget(self):
        for name, budget in self.BUDGETS.items():
            with self.subTest(page=name), CaptureQueriesContext(connection) as queries:
                self.get(name)
            self.assertLessEqual(len(queries), budget, f"{name} used {len(queries)} queries")

    def test_detail_pages_stay_within_query_budget(self):
        for name, pk, budget in [("team_detail", self.dynamos.pk, 10), ("match_detail", self.result.pk, 6)]:
            with self.subTest(page=name), CaptureQueriesContext(connection) as queries:
                self.get(name, pk)
            self.assertLessEqual(len(queries), budget, f"{name} used {len(queries)} queries")
