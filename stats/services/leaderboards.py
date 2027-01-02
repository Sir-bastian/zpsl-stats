"""Player leaderboards: top scorers, assists, clean sheets, and squad goal counts.

Every count is for ONE season: only events and matches from that season count,
and only published results whose goals stand (`played_to_a_result`). Goals from a
match the league awarded or overturned are left out.
Each function asks the database to do the counting in ONE query (an
"annotation"), instead of asking once per player.
"""

from django.db.models import Case, Count, IntegerField, OuterRef, Q, Subquery, Value, When
from django.db.models.functions import Coalesce

from stats.models import Match, MatchEvent, Player
from stats.models.match import played_to_a_result

SCORING_TYPES = [MatchEvent.EventType.GOAL, MatchEvent.EventType.PENALTY]

POSITION_ORDER = Case(
    When(position=Player.Position.GOALKEEPER, then=Value(0)),
    When(position=Player.Position.DEFENDER, then=Value(1)),
    When(position=Player.Position.MIDFIELDER, then=Value(2)),
    When(position=Player.Position.FORWARD, then=Value(3)),
    default=Value(4),
    output_field=IntegerField(),
)


def _goals_count(season):
    return Count(
        "match_events",
        filter=Q(match_events__event_type__in=SCORING_TYPES, match_events__match__season=season)
        & played_to_a_result("match_events__match__"),
    )


def top_scorers(season, limit: int = 10):
    """Players with at least one goal in the season (penalties included, own goals not), most first."""
    if season is None:
        return Player.objects.none()
    return (
        Player.objects.select_related("team")
        .annotate(goals_count=_goals_count(season))
        .filter(goals_count__gt=0)
        .order_by("-goals_count", "name")[:limit]
    )


def top_assists(season, limit: int = 10):
    """Players with at least one assist in the season, most first."""
    if season is None:
        return Player.objects.none()
    return (
        Player.objects.select_related("team")
        .annotate(
            assists_count=Count(
                "match_events",
                filter=Q(
                    match_events__event_type=MatchEvent.EventType.ASSIST,
                    match_events__match__season=season,
                )
                & played_to_a_result("match_events__match__"),
            )
        )
        .filter(assists_count__gt=0)
        .order_by("-assists_count", "name")[:limit]
    )


def _clean_sheets_subquery(season, team_field: str, opponent_score_field: str):
    """Count the season's played results where the club (home or away) conceded nothing."""
    matches = (
        Match.objects.in_season(season)
        .counts_for_players()
        .filter(**{team_field: OuterRef("team"), opponent_score_field: 0})
        .order_by()
        .values(team_field)
        .annotate(total=Count("pk"))
        .values("total")
    )
    return Coalesce(Subquery(matches, output_field=IntegerField()), 0)


def top_clean_sheets(season, limit: int = 5):
    """Goalkeepers ranked by their club's clean sheets.

    Each side (home and away) is counted in its own sub-query, so the two
    counts can't multiply each other (the old double-join bug).
    Until lineups exist (Phase 1), every keeper registered at a club gets that
    club's clean sheets.
    """
    if season is None:
        return Player.objects.none()
    return (
        Player.objects.filter(position=Player.Position.GOALKEEPER)
        .select_related("team")
        .annotate(
            clean_sheets_count=_clean_sheets_subquery(season, "home_team", "away_score")
            + _clean_sheets_subquery(season, "away_team", "home_score")
        )
        .filter(clean_sheets_count__gt=0)
        .order_by("-clean_sheets_count", "name")[:limit]
    )


def squad_with_goals(team, season):
    """A club's current squad, keepers first, each with a `goals_count` for the season.

    Until player registrations exist (later in Phase 1), the squad is the club's
    CURRENT players, even when an older season is chosen.
    """
    return (
        Player.objects.filter(team=team)
        .annotate(goals_count=_goals_count(season), position_order=POSITION_ORDER)
        .order_by("position_order", "name")
    )
