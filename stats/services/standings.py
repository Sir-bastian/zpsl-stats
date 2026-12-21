"""League table calculations.

How it works:
1. `calculate_team_record` reads a club's FINISHED matches and counts wins,
   draws, losses, goals and points.
2. `recalculate_team_standings` stores those numbers on the Team row, so the
   table page can read them without recounting every match.
3. `get_league_table` sorts the clubs: points, then goal difference, then goals
   scored, then name. (Head-to-head and per-season tiebreakers arrive in Phase 1.)
"""

from collections import defaultdict
from dataclasses import dataclass

from django.db import transaction

from stats.models import Match, Team

POINTS_FOR_WIN = 3
POINTS_FOR_DRAW = 1
FORM_LENGTH = 5

WIN, DRAW, LOSS = "W", "D", "L"


@dataclass
class TeamRecord:
    played: int = 0
    wins: int = 0
    draws: int = 0
    losses: int = 0
    goals_for: int = 0
    goals_against: int = 0

    @property
    def goal_difference(self) -> int:
        return self.goals_for - self.goals_against

    @property
    def points(self) -> int:
        return self.wins * POINTS_FOR_WIN + self.draws * POINTS_FOR_DRAW

    def add_result(self, scored: int, conceded: int) -> None:
        self.played += 1
        self.goals_for += scored
        self.goals_against += conceded
        outcome = result_letter(scored, conceded)
        if outcome == WIN:
            self.wins += 1
        elif outcome == DRAW:
            self.draws += 1
        else:
            self.losses += 1


def result_letter(scored: int, conceded: int) -> str:
    """'W', 'D' or 'L' from one team's point of view."""
    if scored > conceded:
        return WIN
    if scored < conceded:
        return LOSS
    return DRAW


def calculate_team_record(team_id: int) -> TeamRecord:
    """Count a club's record from all of its FINISHED matches (one database query)."""
    record = TeamRecord()
    matches = Match.objects.finished().involving(team_id).values_list(
        "home_team_id", "home_score", "away_score"
    )
    for home_team_id, home_score, away_score in matches:
        if home_team_id == team_id:
            record.add_result(home_score, away_score)
        else:
            record.add_result(away_score, home_score)
    return record


def recalculate_team_standings(team_id: int) -> None:
    """Recount one club's record and store it on the Team row."""
    record = calculate_team_record(team_id)
    Team.objects.filter(pk=team_id).update(
        played=record.played,
        wins=record.wins,
        draws=record.draws,
        losses=record.losses,
        goals_for=record.goals_for,
        goals_against=record.goals_against,
        goal_difference=record.goal_difference,
        points=record.points,
    )


def recalculate_teams(team_ids) -> None:
    """Recount several clubs together; either all are updated or none are."""
    with transaction.atomic():
        for team_id in sorted({tid for tid in team_ids if tid}):
            recalculate_team_standings(team_id)


def recalculate_all_standings() -> int:
    """Recount every club. Returns how many clubs were updated."""
    team_ids = list(Team.objects.values_list("pk", flat=True))
    recalculate_teams(team_ids)
    return len(team_ids)


def get_league_table():
    """Premier League clubs in table order. The ONE place the table order is defined."""
    return Team.objects.filter(is_in_premier_league=True).order_by(
        "-points", "-goal_difference", "-goals_for", "name"
    )


def attach_recent_form(teams, length: int = FORM_LENGTH):
    """Give each team a `recent_form` list like ['W', 'D', 'L'] (oldest first, newest last).

    Uses ONE query for all teams, instead of one or more queries per team.
    """
    teams = list(teams)
    form_by_team = defaultdict(list)
    wanted = {team.pk for team in teams}
    matches = (
        Match.objects.finished()
        .order_by("-date", "-time", "-pk")
        .values_list("home_team_id", "away_team_id", "home_score", "away_score")
    )
    for home_id, away_id, home_score, away_score in matches:
        if home_id in wanted and len(form_by_team[home_id]) < length:
            form_by_team[home_id].append(result_letter(home_score, away_score))
        if away_id in wanted and len(form_by_team[away_id]) < length:
            form_by_team[away_id].append(result_letter(away_score, home_score))
    for team in teams:
        team.recent_form = list(reversed(form_by_team[team.pk]))
    return teams


@dataclass
class TableWindow:
    rows: list
    first_rank: int  # the position of the first row shown
    team_rank: int | None  # the club's own position, or None if not in the table


def table_window(table, team, size: int = 7) -> TableWindow:
    """A slice of the table around one club, e.g. 3 above and 3 below it."""
    table = list(table)
    rank = next((i + 1 for i, row in enumerate(table) if row.pk == team.pk), None)
    if rank is None:
        return TableWindow(rows=[], first_rank=1, team_rank=None)
    start = max(0, rank - 1 - size // 2)
    end = min(len(table), start + size)
    start = max(0, end - size)
    return TableWindow(rows=table[start:end], first_rank=start + 1, team_rank=rank)
