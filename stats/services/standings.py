"""The league table: the ONE place it is calculated.

How it works:
1. Start with every club taking part in the season (SeasonTeam), on zero.
2. Go through the season's published results, oldest first (finished, awarded by
   the league, or abandoned with the score standing), adding each one
   to both clubs: played, won/drawn/lost, goals, and the last five results.
3. Points = wins x points_for_win + draws x points_for_draw (set per season),
   minus any point deductions.
4. Sort: points, then goal difference, then goals scored, then name.
   (Head-to-head and a per-season choice of tiebreakers arrive later in Phase 1.)

The table is worked out fresh every time a page needs it, with three small
database queries. Nothing is stored, so it can never go stale, and it is
correct for every season, including old ones.
"""

from dataclasses import dataclass, field

from stats.models import Match, PointDeduction, SeasonTeam, Team

FORM_LENGTH = 5

WIN, DRAW, LOSS = "W", "D", "L"


def result_letter(scored: int, conceded: int) -> str:
    """'W', 'D' or 'L' from one team's point of view."""
    if scored > conceded:
        return WIN
    if scored < conceded:
        return LOSS
    return DRAW


@dataclass
class TableRow:
    """One line of the table."""

    team: Team
    played: int = 0
    wins: int = 0
    draws: int = 0
    losses: int = 0
    goals_for: int = 0
    goals_against: int = 0
    points_deducted: int = 0
    points: int = 0
    position: int = 0
    form: list = field(default_factory=list)  # oldest first, newest last
    deductions: list = field(default_factory=list)  # PointDeduction rows, for the notes under the table

    @property
    def goal_difference(self) -> int:
        return self.goals_for - self.goals_against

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
        self.form = (self.form + [outcome])[-FORM_LENGTH:]


def _table_order(row: TableRow):
    """Points, then goal difference, then goals scored (all highest first), then name A-Z."""
    return (-row.points, -row.goal_difference, -row.goals_for, row.team.name.casefold())


def build_league_table(season) -> list[TableRow]:
    """The table for one season, in order, with positions filled in.

    Only clubs taking part in the season appear. Returns [] when there is no season.
    """
    if season is None:
        return []

    rows = {
        entry.team_id: TableRow(team=entry.team)
        for entry in SeasonTeam.objects.filter(season=season).select_related("team").order_by()
    }

    for deduction in PointDeduction.objects.filter(season=season).order_by():
        row = rows.get(deduction.team_id)
        if row is not None:
            deduction.team = row.team  # reuse the club already loaded (saves a query per note)
            row.points_deducted += deduction.points
            row.deductions.append(deduction)

    matches = (
        Match.objects.in_season(season)
        .counts_in_table()
        .order_by("date", "time", "pk")
        .values_list("home_team_id", "away_team_id", "home_score", "away_score")
    )
    for home_id, away_id, home_score, away_score in matches:
        if home_id in rows:
            rows[home_id].add_result(home_score, away_score)
        if away_id in rows:
            rows[away_id].add_result(away_score, home_score)

    for row in rows.values():
        row.points = row.wins * season.points_for_win + row.draws * season.points_for_draw - row.points_deducted

    return sort_table(rows.values())


def sort_table(rows) -> list[TableRow]:
    """Put rows in table order and number their positions 1, 2, 3..."""
    table = sorted(rows, key=_table_order)
    for position, row in enumerate(table, start=1):
        row.position = position
    return table


def deductions_in_table(table) -> list:
    """Every point deduction for the clubs in a table, oldest first (for the notes)."""
    found = [deduction for row in table for deduction in row.deductions]
    return sorted(found, key=lambda deduction: (deduction.date, deduction.pk))


@dataclass
class TableWindow:
    rows: list
    team_rank: int | None  # the club's own position, or None if not in the table


def table_window(table, team, size: int = 7) -> TableWindow:
    """A slice of the table around one club, e.g. 3 above and 3 below it."""
    table = list(table)
    rank = next((row.position for row in table if row.team.pk == team.pk), None)
    if rank is None:
        return TableWindow(rows=[], team_rank=None)
    start = max(0, rank - 1 - size // 2)
    end = min(len(table), start + size)
    start = max(0, end - size)
    return TableWindow(rows=table[start:end], team_rank=rank)
