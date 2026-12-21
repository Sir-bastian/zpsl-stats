"""Every public page loads, shows honest content, and stays fast (few database queries)."""

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from stats.models import MatchEvent, Player

from .factories import add_event, make_match, make_player, make_team, score_match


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
        cls.result = make_match(cls.dynamos, cls.caps, finished=True)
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


class QueryBudgetTests(PagesTestCase):
    """Pages must stay fast on mobile data: the number of database queries must not
    grow with the number of clubs or players (the standings page used to need ~105)."""

    BUDGETS = {"index": 8, "standings": 4, "results_and_fixtures": 4}

    def test_pages_stay_within_query_budget(self):
        for name, budget in self.BUDGETS.items():
            with self.subTest(page=name), CaptureQueriesContext(connection) as queries:
                self.get(name)
            self.assertLessEqual(len(queries), budget, f"{name} used {len(queries)} queries")

    def test_detail_pages_stay_within_query_budget(self):
        for name, pk, budget in [("team_detail", self.dynamos.pk, 8), ("match_detail", self.result.pk, 5)]:
            with self.subTest(page=name), CaptureQueriesContext(connection) as queries:
                self.get(name, pk)
            self.assertLessEqual(len(queries), budget, f"{name} used {len(queries)} queries")
