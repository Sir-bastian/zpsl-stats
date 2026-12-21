"""The league table must always be right. These tests check the maths and that
the table updates itself whenever a match changes."""

from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from stats.models import Match, Team
from stats.services.standings import (
    attach_recent_form,
    calculate_team_record,
    get_league_table,
    result_letter,
    table_window,
)

from .factories import make_match, make_team, score_match


def table_row(team):
    team = Team.objects.get(pk=team.pk)
    return (team.played, team.wins, team.draws, team.losses, team.goals_for, team.goals_against,
            team.goal_difference, team.points)


class ResultLetterTests(TestCase):
    def test_win_draw_loss(self):
        self.assertEqual(result_letter(2, 1), "W")
        self.assertEqual(result_letter(1, 1), "D")
        self.assertEqual(result_letter(0, 3), "L")


class TeamRecordTests(TestCase):
    def setUp(self):
        self.dynamos = make_team("Dynamos")
        self.caps = make_team("CAPS United")
        self.bosso = make_team("Highlanders")

    def test_counts_home_and_away_results(self):
        score_match(make_match(self.dynamos, self.caps, finished=True), 2, 1)  # Dynamos win at home
        score_match(make_match(self.bosso, self.dynamos, finished=True), 1, 1)  # draw away
        score_match(make_match(self.caps, self.dynamos, finished=True), 3, 0)  # loss away

        record = calculate_team_record(self.dynamos.pk)
        self.assertEqual((record.played, record.wins, record.draws, record.losses), (3, 1, 1, 1))
        self.assertEqual((record.goals_for, record.goals_against), (3, 5))
        self.assertEqual(record.goal_difference, -2)
        self.assertEqual(record.points, 4)

    def test_only_finished_matches_count(self):
        make_match(self.dynamos, self.caps, days_ago=-7)  # scheduled
        make_match(self.dynamos, self.bosso, status=Match.Status.LIVE)
        self.assertEqual(calculate_team_record(self.dynamos.pk).played, 0)

    def test_stored_table_updates_when_goals_are_added(self):
        match = make_match(self.dynamos, self.caps, finished=True)
        self.assertEqual(table_row(self.dynamos), (1, 0, 1, 0, 0, 0, 0, 1))  # 0-0 draw
        score_match(match, 1, 0)
        self.assertEqual(table_row(self.dynamos), (1, 1, 0, 0, 1, 0, 1, 3))
        self.assertEqual(table_row(self.caps), (1, 0, 0, 1, 0, 1, -1, 0))


class TableStaysCorrectWhenMatchesChangeTests(TestCase):
    """Bug fixes: the table used to go stale in these situations."""

    def setUp(self):
        self.dynamos = make_team("Dynamos")
        self.caps = make_team("CAPS United")
        self.bosso = make_team("Highlanders")
        self.match = score_match(make_match(self.dynamos, self.caps, finished=True), 2, 0)

    def test_changing_finished_match_back_to_scheduled_removes_it_from_table(self):
        self.assertEqual(table_row(self.dynamos)[0], 1)
        self.match.match_status = Match.Status.SCHEDULED
        self.match.save()
        self.assertEqual(table_row(self.dynamos), (0, 0, 0, 0, 0, 0, 0, 0))
        self.assertEqual(table_row(self.caps), (0, 0, 0, 0, 0, 0, 0, 0))

    def test_changing_a_team_updates_the_old_team_too(self):
        self.match.away_team = self.bosso
        self.match.save()
        self.assertEqual(table_row(self.caps)[0], 0, "CAPS should no longer have played")
        self.assertEqual(table_row(self.bosso)[0], 1)

    def test_deleting_a_match_removes_it_from_the_table(self):
        self.match.delete()
        self.assertEqual(table_row(self.dynamos)[0], 0)
        self.assertEqual(table_row(self.caps)[0], 0)

    def test_recalculate_command_fills_missing_event_teams(self):
        """Events loaded from an old backup file have no team; the command repairs them."""
        from stats.models import MatchEvent

        from .factories import add_event, make_player

        striker = make_player(self.dynamos)
        event = add_event(self.match, player=striker)
        MatchEvent.objects.filter(pk=event.pk).update(team=None)
        call_command("recalculate_standings", stdout=StringIO())
        event.refresh_from_db()
        self.assertEqual(event.team, self.dynamos)

    def test_recalculate_command_repairs_wrong_numbers(self):
        Team.objects.filter(pk=self.dynamos.pk).update(points=99)
        call_command("recalculate_standings", stdout=StringIO())
        self.assertEqual(table_row(self.dynamos)[-1], 3)


class LeagueTableOrderTests(TestCase):
    def test_order_is_points_then_goal_difference_then_goals_scored_then_name(self):
        a, b, c, d, e = (make_team(name) for name in ["Alpha", "Bravo", "Charlie", "Delta", "Echo"])
        Team.objects.filter(pk=a.pk).update(points=10, goal_difference=1, goals_for=5)
        Team.objects.filter(pk=b.pk).update(points=10, goal_difference=3, goals_for=4)
        Team.objects.filter(pk=c.pk).update(points=10, goal_difference=3, goals_for=6)
        Team.objects.filter(pk=d.pk).update(points=12)
        # Echo and an equal "Able" are tied on everything: alphabetical
        able = make_team("Able")
        names = [t.name for t in get_league_table()]
        self.assertEqual(names, ["Delta", "Charlie", "Bravo", "Alpha", "Able", "Echo"])

    def test_teams_outside_the_premier_league_are_not_in_the_table(self):
        make_team("In League")
        make_team("Relegated", is_in_premier_league=False)
        self.assertEqual([t.name for t in get_league_table()], ["In League"])


class RecentFormTests(TestCase):
    def test_last_five_results_oldest_first(self):
        dynamos, caps = make_team("Dynamos"), make_team("CAPS")
        # Oldest (days_ago=7) to newest (days_ago=1): W W D L L W -> last five: W D L L W
        for days_ago, (home_goals, away_goals) in zip(
            [7, 6, 5, 4, 3, 2], [(1, 0), (2, 0), (1, 1), (0, 1), (0, 2), (3, 0)]
        ):
            score_match(make_match(dynamos, caps, finished=True, days_ago=days_ago), home_goals, away_goals)
        teams = {t.name: t for t in attach_recent_form(get_league_table())}
        self.assertEqual(teams["Dynamos"].recent_form, ["W", "D", "L", "L", "W"])
        self.assertEqual(teams["CAPS"].recent_form, ["L", "D", "W", "W", "L"])

    def test_form_uses_one_query_for_the_whole_table(self):
        for _ in range(6):
            make_team()
        table = list(get_league_table())
        with self.assertNumQueries(1):
            attach_recent_form(table)


class TableWindowTests(TestCase):
    def setUp(self):
        self.teams = [make_team(f"Club {i:02d}") for i in range(1, 19)]
        for points, team in zip(range(180, 0, -10), self.teams):
            Team.objects.filter(pk=team.pk).update(points=points)

    def test_window_centred_on_team(self):
        window = table_window(get_league_table(), self.teams[9])  # 10th place
        self.assertEqual(window.team_rank, 10)
        self.assertEqual(window.first_rank, 7)
        self.assertEqual(len(window.rows), 7)

    def test_window_at_top_and_bottom(self):
        top = table_window(get_league_table(), self.teams[0])
        self.assertEqual((top.first_rank, top.team_rank), (1, 1))
        bottom = table_window(get_league_table(), self.teams[-1])
        self.assertEqual((bottom.first_rank, bottom.team_rank, len(bottom.rows)), (12, 18, 7))

    def test_team_not_in_table(self):
        outsider = make_team("Outsider", is_in_premier_league=False)
        window = table_window(get_league_table(), outsider)
        self.assertIsNone(window.team_rank)
        self.assertEqual(window.rows, [])
