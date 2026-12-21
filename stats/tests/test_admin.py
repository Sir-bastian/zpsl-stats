"""The admin panel: pages load, and saving works (including the old crash when adding a team)."""

import secrets

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from stats.models import Match, MatchEvent, Team

from .factories import add_event, make_match, make_player, make_team


class AdminTests(TestCase):
    def setUp(self):
        admin_user = get_user_model().objects.create_superuser(
            username="admin", email="admin@example.com", password=secrets.token_urlsafe(16)
        )
        self.client.force_login(admin_user)
        self.dynamos = make_team("Dynamos")
        self.caps = make_team("CAPS United")
        self.player = make_player(self.dynamos, "Striker")
        self.match = make_match(self.dynamos, self.caps, finished=True)
        add_event(self.match, player=self.player)

    def test_admin_list_and_edit_pages_load(self):
        for model in ("team", "player", "match", "matchevent"):
            with self.subTest(model=model):
                self.assertEqual(self.client.get(reverse(f"admin:stats_{model}_changelist")).status_code, 200)
                self.assertEqual(self.client.get(reverse(f"admin:stats_{model}_add")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:stats_match_change", args=[self.match.pk])).status_code, 200)

    def test_adding_a_team_works(self):
        """Bug fix: this used to crash because founded_year was missing from the form."""
        response = self.client.post(
            reverse("admin:stats_team_add"),
            {"name": "Simba Bhora", "city": "Shamva", "founded_year": 2014, "homeground": "Wadzanai",
             "logo": "", "is_in_premier_league": "on", "website": "", "twitter_handle": "",
             "instagram_handle": ""},
        )
        self.assertEqual(response.status_code, 302, response.content[:2000])
        self.assertTrue(Team.objects.filter(name="Simba Bhora").exists())

    def test_adding_a_goal_with_unknown_scorer_on_the_match_page(self):
        url = reverse("admin:stats_match_change", args=[self.match.pk])
        existing = self.match.events.get()
        data = {
            "date": self.match.date.isoformat(), "time": "15:00", "venue": self.match.venue,
            "home_team": self.dynamos.pk, "away_team": self.caps.pk, "match_status": Match.Status.FINISHED,
            "events-TOTAL_FORMS": "2", "events-INITIAL_FORMS": "1",
            "events-MIN_NUM_FORMS": "0", "events-MAX_NUM_FORMS": "1000",
            "events-0-id": existing.pk, "events-0-match": self.match.pk,
            "events-0-event_type": "GOAL", "events-0-minute": "10",
            "events-0-player": self.player.pk, "events-0-team": self.dynamos.pk,
            "events-1-match": self.match.pk, "events-1-event_type": "GOAL", "events-1-minute": "80",
            "events-1-player": "", "events-1-team": self.caps.pk,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302, response.content[:3000])
        self.match.refresh_from_db()
        self.assertEqual((self.match.home_score, self.match.away_score), (1, 1))
        self.assertEqual(MatchEvent.objects.filter(match=self.match).count(), 2)

    def test_recalculate_action(self):
        Team.objects.filter(pk=self.dynamos.pk).update(points=50)
        self.client.post(
            reverse("admin:stats_team_changelist"),
            {"action": "recalculate_stats", "_selected_action": [self.dynamos.pk]},
        )
        self.assertEqual(Team.objects.get(pk=self.dynamos.pk).points, 3)
