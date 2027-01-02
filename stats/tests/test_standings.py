"""The league table must always be right. These tests check the maths, the
order, seasons (promotion and relegation), point deductions, and that the table
follows every change to a match."""

from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from stats.models import Competition, Match, MatchEvent
from stats.services.standings import (
    TableRow,
    build_league_table,
    deductions_in_table,
    result_letter,
    sort_table,
    table_window,
)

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


def row_for(team, season=None):
    """(played, won, drawn, lost, goals for, goals against, goal difference, points)."""
    season = season or make_season()
    row = next(r for r in build_league_table(season) if r.team.pk == team.pk)
    return (row.played, row.wins, row.draws, row.losses, row.goals_for, row.goals_against,
            row.goal_difference, row.points)


class ResultLetterTests(TestCase):
    def test_win_draw_loss(self):
        self.assertEqual(result_letter(2, 1), "W")
        self.assertEqual(result_letter(1, 1), "D")
        self.assertEqual(result_letter(0, 3), "L")


class TableMathsTests(TestCase):
    def setUp(self):
        self.dynamos = make_team("Dynamos")
        self.caps = make_team("CAPS United")
        self.bosso = make_team("Highlanders")

    def test_counts_home_and_away_results(self):
        score_match(make_match(self.dynamos, self.caps, finished=True), 2, 1)  # Dynamos win at home
        score_match(make_match(self.bosso, self.dynamos, finished=True), 1, 1)  # draw away
        score_match(make_match(self.caps, self.dynamos, finished=True), 3, 0)  # loss away
        self.assertEqual(row_for(self.dynamos), (3, 1, 1, 1, 3, 5, -2, 4))

    def test_only_finished_matches_count(self):
        make_match(self.dynamos, self.caps, days_ago=-7)  # scheduled
        make_match(self.dynamos, self.bosso, status=Match.Status.LIVE)
        self.assertEqual(row_for(self.dynamos)[0], 0)

    def test_points_for_a_win_and_draw_come_from_the_season(self):
        season = make_season()
        season.points_for_win, season.points_for_draw = 2, 1
        season.save()
        score_match(make_match(self.dynamos, self.caps, finished=True), 1, 0)
        score_match(make_match(self.dynamos, self.bosso, finished=True), 0, 0)
        self.assertEqual(row_for(self.dynamos, season)[-1], 3)  # 2 for the win + 1 for the draw

    def test_table_follows_the_typed_score(self):
        match = make_match(self.dynamos, self.caps, finished=True)
        self.assertEqual(row_for(self.dynamos), (1, 0, 1, 0, 0, 0, 0, 1))  # 0-0 draw
        score_match(match, 1, 0)
        self.assertEqual(row_for(self.dynamos), (1, 1, 0, 0, 1, 0, 1, 3))
        self.assertEqual(row_for(self.caps), (1, 0, 0, 1, 0, 1, -1, 0))

    def test_whole_table_uses_three_queries_however_many_clubs(self):
        for _ in range(15):
            make_team()
        score_match(make_match(self.dynamos, self.caps, finished=True), 2, 1)
        season = make_season()
        deduct_points(season, self.caps, 3)
        with self.assertNumQueries(3):
            build_league_table(season)

    def test_no_season_gives_an_empty_table(self):
        self.assertEqual(build_league_table(None), [])


class TableFollowsMatchChangesTests(TestCase):
    """Bug fixes from Phase 0: the old stored table went stale in these situations.
    The table is now calculated live, and these tests make sure it stays that way."""

    def setUp(self):
        self.dynamos = make_team("Dynamos")
        self.caps = make_team("CAPS United")
        self.bosso = make_team("Highlanders")
        self.match = score_match(make_match(self.dynamos, self.caps, finished=True), 2, 0)

    def test_changing_finished_match_back_to_scheduled_removes_it_from_table(self):
        self.match.match_status = Match.Status.SCHEDULED
        score_match(self.match, None, None)
        self.assertEqual(row_for(self.dynamos), (0, 0, 0, 0, 0, 0, 0, 0))
        self.assertEqual(row_for(self.caps), (0, 0, 0, 0, 0, 0, 0, 0))

    def test_changing_a_team_updates_the_old_team_too(self):
        self.match.away_team = self.bosso
        self.match.save()
        self.assertEqual(row_for(self.caps)[0], 0, "CAPS should no longer have played")
        self.assertEqual(row_for(self.bosso)[0], 1)

    def test_deleting_a_match_removes_it_from_the_table(self):
        self.match.delete()
        self.assertEqual(row_for(self.dynamos)[0], 0)

    def test_recalculate_command_fills_missing_event_teams(self):
        """Events loaded from an old backup file have no team; the command repairs them."""
        striker = make_player(self.dynamos)
        event = add_event(self.match, player=striker)
        MatchEvent.objects.filter(pk=event.pk).update(team=None)
        call_command("recalculate_standings", stdout=StringIO())
        event.refresh_from_db()
        self.assertEqual(event.team, self.dynamos)


class SeasonTests(TestCase):
    """Every season has its own table. Promotion and relegation = which clubs are in it."""

    def setUp(self):
        self.season_2026 = make_season("2026")
        self.season_2027 = make_season("2027", is_current=False)
        self.dynamos = make_team("Dynamos")  # in 2026 (the default season)
        self.caps = make_team("CAPS United")
        self.relegated = make_team("Bulawayo Chiefs")
        self.promoted = make_team("Promoted FC", season=self.season_2027)
        for team in (self.dynamos, self.caps):
            make_season("2027", teams=[team])

    def test_only_clubs_in_the_season_are_in_its_table(self):
        names_2026 = {row.team.name for row in build_league_table(self.season_2026)}
        names_2027 = {row.team.name for row in build_league_table(self.season_2027)}
        self.assertEqual(names_2026, {"Dynamos", "CAPS United", "Bulawayo Chiefs"})
        self.assertEqual(names_2027, {"Dynamos", "CAPS United", "Promoted FC"})

    def test_matches_from_another_season_do_not_count(self):
        score_match(make_match(self.dynamos, self.caps, finished=True, season=self.season_2026), 3, 0)
        score_match(make_match(self.caps, self.dynamos, finished=True, season=self.season_2027), 1, 0)
        self.assertEqual(row_for(self.dynamos, self.season_2026)[-1], 3)
        self.assertEqual(row_for(self.dynamos, self.season_2027)[-1], 0)
        self.assertEqual(row_for(self.caps, self.season_2027)[-1], 3)

    def test_cup_matches_never_reach_the_league_table(self):
        cup = make_competition("Chibuku Cup", "Chibuku", kind=Competition.Kind.CUP)
        cup_2026 = make_season("2026", competition=cup)
        score_match(make_match(self.dynamos, self.caps, finished=True, season=cup_2026), 4, 0)
        self.assertEqual(row_for(self.dynamos, self.season_2026)[0], 0)
        self.assertTrue(cup_2026.is_current, "each competition has its own current season")


class PointDeductionTests(TestCase):
    def setUp(self):
        self.season = make_season()
        self.dynamos = make_team("Dynamos")
        self.caps = make_team("CAPS United")
        score_match(make_match(self.dynamos, self.caps, finished=True), 1, 0)  # Dynamos 3 pts

    def test_deduction_is_subtracted_and_can_go_below_zero(self):
        deduct_points(self.season, self.dynamos, 2)
        deduct_points(self.season, self.caps, 6, reason="Unpaid player wages")
        self.assertEqual(row_for(self.dynamos)[-1], 1)
        self.assertEqual(row_for(self.caps)[-1], -6)

    def test_deduction_can_change_the_order(self):
        score_match(make_match(self.caps, self.dynamos, finished=True), 1, 1)  # Dynamos 4, CAPS 1
        deduct_points(self.season, self.dynamos, 9)
        self.assertEqual([row.team.name for row in build_league_table(self.season)], ["CAPS United", "Dynamos"])

    def test_deductions_are_listed_with_their_reason_for_the_notes(self):
        deduct_points(self.season, self.dynamos, 3, reason="Crowd trouble")
        table = build_league_table(self.season)
        notes = deductions_in_table(table)
        self.assertEqual([(d.team.name, d.points, d.reason) for d in notes], [("Dynamos", 3, "Crowd trouble")])
        self.assertEqual(next(r for r in table if r.team == self.dynamos).points_deducted, 3)

    def test_deduction_in_another_season_does_not_count(self):
        other = make_season("2027", is_current=False, teams=[self.dynamos])
        deduct_points(other, self.dynamos, 3)
        self.assertEqual(row_for(self.dynamos, self.season)[-1], 3)


class TableOrderTests(TestCase):
    """Order: points, then goal difference, then goals scored, then name (A-Z)."""

    @staticmethod
    def row(name, points, goals_for=0, goals_against=0):
        from stats.models import Team

        return TableRow(team=Team(name=name), points=points, goals_for=goals_for, goals_against=goals_against)

    def test_points_then_goal_difference_then_goals_scored_then_name(self):
        rows = [
            self.row("Alpha", 10, goals_for=5, goals_against=4),  # GD +1
            self.row("Bravo", 10, goals_for=4, goals_against=1),  # GD +3, 4 scored
            self.row("Charlie", 10, goals_for=6, goals_against=3),  # GD +3, 6 scored
            self.row("Delta", 12),
            self.row("echo", 0),  # tied with Able on everything: A-Z, ignoring capitals
            self.row("Able", 0),
        ]
        table = sort_table(rows)
        self.assertEqual([r.team.name for r in table], ["Delta", "Charlie", "Bravo", "Alpha", "Able", "echo"])
        self.assertEqual([r.position for r in table], [1, 2, 3, 4, 5, 6])


class RecentFormTests(TestCase):
    def test_last_five_results_oldest_first(self):
        dynamos = make_team("Dynamos")
        # Oldest (days_ago=7) to newest (days_ago=2): W W D L L W -> last five: W D L L W
        for days_ago, (home_goals, away_goals) in zip(
            [7, 6, 5, 4, 3, 2], [(1, 0), (2, 0), (1, 1), (0, 1), (0, 2), (3, 0)]
        ):
            visitors = make_team(f"Visitors {days_ago}")
            score_match(make_match(dynamos, visitors, finished=True, days_ago=days_ago), home_goals, away_goals)
        table = {row.team.name: row for row in build_league_table(make_season())}
        self.assertEqual(table["Dynamos"].form, ["W", "D", "L", "L", "W"])
        self.assertEqual(table["Visitors 4"].form, ["W"])


class TableWindowTests(TestCase):
    def setUp(self):
        self.teams = [make_team(f"Club {i:02d}", season=None) for i in range(1, 19)]
        self.table = sort_table(
            TableRow(team=team, points=points) for points, team in zip(range(180, 0, -10), self.teams)
        )

    def test_window_centred_on_team(self):
        window = table_window(self.table, self.teams[9])  # 10th place
        self.assertEqual(window.team_rank, 10)
        self.assertEqual([row.position for row in window.rows], [7, 8, 9, 10, 11, 12, 13])

    def test_window_at_top_and_bottom(self):
        top = table_window(self.table, self.teams[0])
        self.assertEqual((top.rows[0].position, top.team_rank), (1, 1))
        bottom = table_window(self.table, self.teams[-1])
        self.assertEqual((bottom.rows[0].position, bottom.team_rank, len(bottom.rows)), (12, 18, 7))

    def test_team_not_in_table(self):
        outsider = make_team("Outsider", season=None)
        window = table_window(self.table, outsider)
        self.assertIsNone(window.team_rank)
        self.assertEqual(window.rows, [])
