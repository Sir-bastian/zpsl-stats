"""Match scores are counted from goal events. These tests check who gets each goal,
that transfers can't change old results, and that bad events are rejected."""

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from stats.models import Match, MatchEvent
from stats.services.scoring import events_by_side

from .factories import add_event, make_match, make_player, make_team

GOAL = MatchEvent.EventType.GOAL
PENALTY = MatchEvent.EventType.PENALTY
OWN_GOAL = MatchEvent.EventType.OWN_GOAL
YELLOW = MatchEvent.EventType.YELLOW_CARD


class ScoreFromEventsTests(TestCase):
    def setUp(self):
        self.dynamos = make_team("Dynamos")
        self.caps = make_team("CAPS United")
        self.striker = make_player(self.dynamos, "Dynamos Striker")
        self.defender = make_player(self.caps, "CAPS Defender")
        self.match = make_match(self.dynamos, self.caps, finished=True)

    def score(self):
        self.match.refresh_from_db()
        return self.match.home_score, self.match.away_score

    def test_goal_and_penalty_count_for_scorers_team(self):
        add_event(self.match, player=self.striker, event_type=GOAL)
        add_event(self.match, player=self.striker, event_type=PENALTY)
        self.assertEqual(self.score(), (2, 0))

    def test_own_goal_counts_for_the_other_team(self):
        add_event(self.match, player=self.defender, event_type=OWN_GOAL)
        self.assertEqual(self.score(), (1, 0))

    def test_cards_do_not_change_the_score(self):
        add_event(self.match, player=self.striker, event_type=YELLOW)
        self.assertEqual(self.score(), (0, 0))

    def test_goal_with_unknown_scorer_still_counts(self):
        add_event(self.match, team=self.caps)
        self.assertEqual(self.score(), (0, 1))

    def test_event_team_is_filled_in_from_the_player(self):
        event = add_event(self.match, player=self.striker)
        self.assertEqual(event.team, self.dynamos)

    def test_deleting_a_goal_lowers_the_score(self):
        goal = add_event(self.match, player=self.striker)
        goal.delete()
        self.assertEqual(self.score(), (0, 0))

    def test_transfer_does_not_rewrite_old_results(self):
        """Bug fix: scores used to be recounted from the player's CURRENT club."""
        add_event(self.match, player=self.striker)
        self.assertEqual(self.score(), (1, 0))
        # The striker moves to CAPS, then someone edits a card in the old match.
        self.striker.team = self.caps
        self.striker.save()
        add_event(self.match, player=self.defender, event_type=YELLOW)
        self.assertEqual(self.score(), (1, 0), "The old goal must still belong to Dynamos")


class EventValidationTests(TestCase):
    def setUp(self):
        self.dynamos = make_team("Dynamos")
        self.caps = make_team("CAPS United")
        self.bosso = make_team("Highlanders")
        self.match = make_match(self.dynamos, self.caps, finished=True)

    def test_player_from_a_team_not_in_the_match_is_rejected_with_a_clear_message(self):
        outsider = make_player(self.bosso, "Bosso Player")
        event = MatchEvent(match=self.match, player=outsider, event_type=GOAL, minute=5)
        with self.assertRaises(ValidationError) as caught:
            event.full_clean()
        self.assertIn("currently plays for Highlanders", str(caught.exception))

    def test_transferred_player_can_be_recorded_for_the_team_they_played_for(self):
        moved = make_player(self.bosso, "Moved Player")  # now at Highlanders, played for Dynamos then
        event = MatchEvent(match=self.match, player=moved, team=self.dynamos, event_type=GOAL, minute=5)
        event.full_clean()  # no error

    def test_event_needs_a_player_or_a_team(self):
        event = MatchEvent(match=self.match, event_type=GOAL, minute=5)
        with self.assertRaises(ValidationError):
            event.full_clean()

    def test_minute_must_be_in_range(self):
        player = make_player(self.dynamos)
        for bad_minute in (0, 131):
            event = MatchEvent(match=self.match, player=player, event_type=GOAL, minute=bad_minute)
            with self.assertRaises(ValidationError):
                event.full_clean()

    def test_a_team_cannot_play_itself(self):
        match = Match(date=self.match.date, time=self.match.time, venue="X",
                      home_team=self.dynamos, away_team=self.dynamos)
        with self.assertRaises(ValidationError):
            match.full_clean()

    def test_database_also_refuses_a_team_playing_itself(self):
        with self.assertRaises(IntegrityError):
            make_match(self.dynamos, self.dynamos)


class EventsBySideTests(TestCase):
    def test_own_goal_is_shown_on_the_side_that_benefited(self):
        dynamos, caps = make_team("Dynamos"), make_team("CAPS")
        caps_defender = make_player(caps)
        match = make_match(dynamos, caps, finished=True)
        own_goal = add_event(match, player=caps_defender, event_type=OWN_GOAL)
        card = add_event(match, player=caps_defender, event_type=YELLOW)

        sides = events_by_side(match)
        self.assertEqual([e.pk for e in sides.home], [own_goal.pk])
        self.assertTrue(sides.home[0].is_own_goal)
        self.assertEqual([e.pk for e in sides.away], [card.pk])
