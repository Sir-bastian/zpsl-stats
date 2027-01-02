"""The typed score is the truth. Goal events say who scored, and are checked against
it. These tests also check that transfers can't change old results."""

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from stats.models import Match, MatchEvent
from stats.services.scoring import count_goals, events_by_side, goal_problems, scorers_known
from stats.services.standings import build_league_table

from .factories import add_event, make_match, make_player, make_season, make_team

GOAL = MatchEvent.EventType.GOAL
PENALTY = MatchEvent.EventType.PENALTY
OWN_GOAL = MatchEvent.EventType.OWN_GOAL
YELLOW = MatchEvent.EventType.YELLOW_CARD


class TypedScoreTests(TestCase):
    def setUp(self):
        self.dynamos = make_team("Dynamos")
        self.caps = make_team("CAPS United")
        self.striker = make_player(self.dynamos, "Dynamos Striker")
        self.defender = make_player(self.caps, "CAPS Defender")
        self.match = make_match(self.dynamos, self.caps, finished=True, home_score=2, away_score=1)

    def problems(self, match=None):
        match = match or self.match
        return goal_problems(match, match.events.all())

    def test_a_win_without_scorers_counts_as_a_win(self):
        """The bug that started this: 2-1 with no scorers went into the table as a 0-0 draw."""
        table = {row.team.name: row for row in build_league_table(make_season())}
        self.assertEqual((table["Dynamos"].points, table["Dynamos"].goals_for), (3, 2))
        self.assertEqual(table["CAPS United"].points, 0)

    def test_adding_changing_or_deleting_events_never_changes_the_score(self):
        goal = add_event(self.match, player=self.striker)
        goal.delete()
        self.match.refresh_from_db()
        self.assertEqual((self.match.home_score, self.match.away_score), (2, 1))

    def test_goals_count_for_the_right_side(self):
        events = [
            add_event(self.match, player=self.striker, event_type=GOAL),
            add_event(self.match, player=self.striker, event_type=PENALTY),
            add_event(self.match, player=self.defender, event_type=OWN_GOAL),  # for Dynamos
            add_event(self.match, player=self.defender, event_type=YELLOW),  # not a goal
            add_event(self.match, team=self.caps),  # scorer unknown
        ]
        self.assertEqual(count_goals(events, self.match), (3, 1))

    def test_fewer_goals_than_the_score_is_allowed(self):
        add_event(self.match, player=self.striker)
        self.assertEqual(self.problems(), [])

    def test_more_goals_than_the_score_is_refused(self):
        add_event(self.match, team=self.caps)
        add_event(self.match, team=self.caps)
        self.assertIn("CAPS United have 2 goal(s) recorded, but the score gives them 1", self.problems()[0])

    def test_goals_before_half_time_must_fit_the_half_time_score(self):
        self.match.home_half_time, self.match.away_half_time = 1, 0
        add_event(self.match, team=self.dynamos, minute=10)
        add_event(self.match, team=self.dynamos, minute=47)  # first-half added time or second half: can't tell
        self.assertEqual(self.problems(), [])
        add_event(self.match, team=self.caps, minute=45)
        self.assertIn("by minute 45", self.problems()[0])

    def test_goals_need_a_score_first(self):
        fixture = make_match(self.caps, self.dynamos, days_ago=-3)
        add_event(fixture, player=self.striker)
        self.assertEqual(self.problems(fixture), ["Type the match score before adding goals."])

    def test_scorers_known(self):
        add_event(self.match, player=self.striker)
        add_event(self.match, team=self.caps)  # goal recorded, scorer unknown
        known = scorers_known(self.match)
        self.assertEqual((known.known, known.total, known.is_complete), (1, 3, False))
        self.assertIsNone(scorers_known(make_match(self.caps, self.dynamos, days_ago=-3)))

    def test_transfer_does_not_move_old_goals(self):
        goal = add_event(self.match, player=self.striker)
        self.striker.team = self.caps
        self.striker.save()
        goal.refresh_from_db()
        self.assertEqual(count_goals([goal], self.match), (1, 0), "The old goal must still belong to Dynamos")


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

    def test_awarded_match_hides_goals_but_keeps_cards(self):
        dynamos, caps = make_team("Dynamos"), make_team("CAPS")
        match = make_match(dynamos, caps, status=Match.Status.AWARDED, home_score=3)
        add_event(match, team=caps)
        card = add_event(match, team=caps, event_type=YELLOW)
        sides = events_by_side(match)
        self.assertEqual((sides.home, [e.pk for e in sides.away]), ([], [card.pk]))
