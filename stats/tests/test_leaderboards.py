"""Leaderboards count ONE season at a time."""

from django.test import TestCase

from stats.models import MatchEvent, Player
from stats.services import leaderboards

from .factories import add_event, make_match, make_player, make_season, make_team, score_match


class TopScorersTests(TestCase):
    def test_ranked_by_goals_and_players_without_goals_left_out(self):
        dynamos, caps = make_team("Dynamos"), make_team("CAPS")
        one = make_player(dynamos, "One Goal")
        three = make_player(caps, "Three Goals")
        make_player(dynamos, "No Goals")
        match = make_match(dynamos, caps, finished=True)
        add_event(match, player=one)
        for event_type in (MatchEvent.EventType.GOAL, MatchEvent.EventType.PENALTY, MatchEvent.EventType.GOAL):
            add_event(match, player=three, event_type=event_type)
        add_event(match, player=one, event_type=MatchEvent.EventType.OWN_GOAL)  # own goals don't count

        result = [(p.name, p.goals_count) for p in leaderboards.top_scorers(make_season())]
        self.assertEqual(result, [("Three Goals", 3), ("One Goal", 1)])

    def test_assists(self):
        dynamos, caps = make_team(), make_team()
        provider = make_player(dynamos, "Provider")
        add_event(make_match(dynamos, caps, finished=True), player=provider, event_type=MatchEvent.EventType.ASSIST)
        self.assertEqual([(p.name, p.assists_count) for p in leaderboards.top_assists(make_season())], [("Provider", 1)])


class CleanSheetTests(TestCase):
    def test_clean_sheets_are_not_multiplied(self):
        """Bug fix: the old query multiplied home and away clean sheets (it showed 6 instead of 2)."""
        dynamos, caps, bosso = make_team("Dynamos"), make_team("CAPS"), make_team("Highlanders")
        keeper = make_player(dynamos, "Dynamos Keeper", position=Player.Position.GOALKEEPER)
        score_match(make_match(dynamos, caps, finished=True, days_ago=5), 1, 0)  # home clean sheet
        score_match(make_match(dynamos, bosso, finished=True, days_ago=4), 2, 1)  # conceded
        score_match(make_match(caps, dynamos, finished=True, days_ago=3), 0, 0)  # away clean sheet
        score_match(make_match(bosso, dynamos, finished=True, days_ago=2), 1, 1)  # conceded
        make_match(caps, bosso, days_ago=-3)  # future match: doesn't count

        result = {p.name: p.clean_sheets_count for p in leaderboards.top_clean_sheets(make_season())}
        self.assertEqual(result, {"Dynamos Keeper": 2})
        self.assertEqual(keeper.position, Player.Position.GOALKEEPER)


class SquadTests(TestCase):
    def test_keepers_first_with_goal_counts(self):
        dynamos, caps = make_team(), make_team()
        striker = make_player(dynamos, "Striker", position=Player.Position.FORWARD)
        make_player(dynamos, "Keeper", position=Player.Position.GOALKEEPER)
        add_event(make_match(dynamos, caps, finished=True), player=striker)
        squad = [(p.name, p.goals_count) for p in leaderboards.squad_with_goals(dynamos, make_season())]
        self.assertEqual(squad, [("Keeper", 0), ("Striker", 1)])


class SeasonScopeTests(TestCase):
    def setUp(self):
        self.season_2026 = make_season("2026")
        self.season_2027 = make_season("2027", is_current=False)
        self.dynamos, self.caps = make_team("Dynamos"), make_team("CAPS")
        self.striker = make_player(self.dynamos, "Striker")
        self.keeper = make_player(self.caps, "CAPS Keeper", position=Player.Position.GOALKEEPER)
        match_2026 = make_match(self.dynamos, self.caps, finished=True, season=self.season_2026, home_score=2)
        add_event(match_2026, player=self.striker)
        add_event(match_2026, player=self.striker)
        match_2027 = make_match(self.dynamos, self.caps, finished=True, season=self.season_2027, home_score=1)
        add_event(match_2027, player=self.striker)

    def test_goals_are_counted_per_season(self):
        self.assertEqual([p.goals_count for p in leaderboards.top_scorers(self.season_2026)], [2])
        self.assertEqual([p.goals_count for p in leaderboards.top_scorers(self.season_2027)], [1])
        squad = leaderboards.squad_with_goals(self.dynamos, self.season_2027)
        self.assertEqual([p.goals_count for p in squad], [1])

    def test_clean_sheets_are_counted_per_season(self):
        third = make_season("2028", is_current=False)
        make_match(self.caps, self.dynamos, finished=True, season=third)  # 0-0
        self.assertEqual(list(leaderboards.top_clean_sheets(self.season_2026)), [])
        self.assertEqual([p.clean_sheets_count for p in leaderboards.top_clean_sheets(third)], [1])

    def test_no_season_means_empty_leaderboards(self):
        self.assertEqual(list(leaderboards.top_scorers(None)), [])
        self.assertEqual(list(leaderboards.top_assists(None)), [])
        self.assertEqual(list(leaderboards.top_clean_sheets(None)), [])
