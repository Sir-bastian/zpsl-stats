"""Match scores and match events.

For now the score of a match is worked out from its goal events. Each event
remembers the club the player played for IN THAT MATCH (`event.team`), so a
player's transfer can never change an old result.

Phase 1 adds an official score typed by the admin; events will then be checked
against it instead of replacing it.
"""

from dataclasses import dataclass, field

from django.db import transaction

from stats.models import Match, MatchEvent

from .standings import recalculate_teams


def goals_for_each_side(match_id: int, home_team_id: int, away_team_id: int) -> tuple[int, int]:
    """(home goals, away goals) counted from the match's events.

    - Goal or penalty: counts for the scorer's team.
    - Own goal: counts for the OTHER team.
    """
    home = away = 0
    events = MatchEvent.objects.filter(match_id=match_id).values_list("event_type", "team_id")
    for event_type, team_id in events:
        if event_type in MatchEvent.SCORING_TYPES:
            beneficiary = team_id
        elif event_type == MatchEvent.EventType.OWN_GOAL:
            beneficiary = away_team_id if team_id == home_team_id else home_team_id
        else:
            continue
        if beneficiary == home_team_id:
            home += 1
        elif beneficiary == away_team_id:
            away += 1
    return home, away


def fill_missing_event_teams() -> int:
    """Give a team to old events that have a player but no team (e.g. loaded from an old
    backup file). Uses the player's current club. Returns how many events were fixed."""
    fixed = 0
    events = MatchEvent.objects.filter(team__isnull=True, player__isnull=False).select_related("player")
    for event in events:
        MatchEvent.objects.filter(pk=event.pk).update(team_id=event.player.team_id)
        fixed += 1
    return fixed


def refresh_match_score(match_id: int) -> None:
    """Recount a match's score from its events, then refresh both clubs' table rows."""
    teams = Match.objects.filter(pk=match_id).values_list("home_team_id", "away_team_id").first()
    if teams is None:
        return  # The match is being deleted; nothing to update.
    home_team_id, away_team_id = teams
    with transaction.atomic():
        home, away = goals_for_each_side(match_id, home_team_id, away_team_id)
        # .update() writes straight to the database without re-running the Match signals.
        Match.objects.filter(pk=match_id).update(home_score=home, away_score=away)
        recalculate_teams([home_team_id, away_team_id])


@dataclass
class EventsBySide:
    home: list = field(default_factory=list)
    away: list = field(default_factory=list)


def events_by_side(match: Match) -> EventsBySide:
    """Split a match's events into the home column and away column of the match page.

    Own goals are shown on the side of the team that BENEFITED (the scoreboard
    side), and flagged with `is_own_goal` so the page can print "(OG)".
    """
    sides = EventsBySide()
    for event in match.events.all():
        event.is_own_goal = event.event_type == MatchEvent.EventType.OWN_GOAL
        on_home_side = event.team_id == match.home_team_id
        if event.is_own_goal:
            on_home_side = not on_home_side
        (sides.home if on_home_side else sides.away).append(event)
    return sides
