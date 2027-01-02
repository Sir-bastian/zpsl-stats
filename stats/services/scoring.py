"""Match scores and match events.

The admin types the official score, and nothing here ever changes it. Goal events
say who scored. They may fall short of the score (some scorers are unknown) but
may never go past it. Each event remembers the club the player played for IN THAT
MATCH (`event.team`), so a player's transfer can never change an old result.
"""

from dataclasses import dataclass, field

from stats.models import Match, MatchEvent

LAST_FIRST_HALF_MINUTE = 45


def scoring_side(event, match) -> str | None:
    """"home" or "away": the side a goal event counts for. None if it isn't a goal.

    - Goal or penalty: counts for the scorer's team.
    - Own goal: counts for the OTHER team.
    """
    if event.event_type not in MatchEvent.GOAL_TYPES:
        return None
    by_home = event.team_id == match.home_team_id
    if event.event_type == MatchEvent.EventType.OWN_GOAL:
        by_home = not by_home
    return "home" if by_home else "away"


def count_goals(events, match) -> tuple[int, int]:
    """(home goals, away goals) among these events."""
    sides = [scoring_side(event, match) for event in events]
    return sides.count("home"), sides.count("away")


def goal_problems(match, events) -> list[str]:
    """Ways these events contradict the typed score. Empty list = they fit."""
    events = list(events)
    home, away = count_goals(events, match)
    if not home and not away:
        return []

    home_score, away_score = match.score_from_play
    if home_score is None:
        if match.is_awarded:
            return []  # the score before the ruling isn't known, so there is nothing to compare
        return ["Type the match score before adding goals."]

    problems = []
    for team, goals, score in ((match.home_team, home, home_score), (match.away_team, away, away_score)):
        if goals > score:
            problems.append(
                f"{team} have {goals} goal(s) recorded, but the score gives them {score}. "
                "Correct the score, or the goals."
            )

    if match.home_half_time is not None:
        early = [event for event in events if event.minute and event.minute <= LAST_FIRST_HALF_MINUTE]
        early_home, early_away = count_goals(early, match)
        for team, goals, score in (
            (match.home_team, early_home, match.home_half_time),
            (match.away_team, early_away, match.away_half_time),
        ):
            if goals > score:
                problems.append(
                    f"{team} have {goals} goal(s) by minute 45, but the half-time score gives them {score}. "
                    "Check the minutes, or the half-time score."
                )
    return problems


@dataclass
class ScorersKnown:
    known: int
    total: int

    @property
    def is_complete(self):
        return self.known >= self.total


def scorers_known(match) -> ScorersKnown | None:
    """How many of a match's goals have a named scorer ("2 of 3 known").

    None when the question makes no sense: no score yet, or a result awarded by the league.
    """
    if not match.has_score or match.is_awarded:
        return None
    named = [e for e in match.events.all() if e.event_type in MatchEvent.GOAL_TYPES and e.player_id]
    return ScorersKnown(known=len(named), total=match.home_score + match.away_score)


def fill_missing_event_teams() -> int:
    """Give a team to old events that have a player but no team (e.g. loaded from an old
    backup file). Uses the player's current club. Returns how many events were fixed."""
    fixed = 0
    events = MatchEvent.objects.filter(team__isnull=True, player__isnull=False).select_related("player")
    for event in events:
        MatchEvent.objects.filter(pk=event.pk).update(team_id=event.player.team_id)
        fixed += 1
    return fixed


@dataclass
class EventsBySide:
    home: list = field(default_factory=list)
    away: list = field(default_factory=list)


def events_by_side(match: Match) -> EventsBySide:
    """Split a match's events into the home column and away column of the match page.

    Own goals are shown on the side of the team that BENEFITED (the scoreboard
    side), and flagged with `is_own_goal` so the page can print "(OG)".
    An awarded match leaves its goals and assists out: the ruling replaced them.
    """
    sides = EventsBySide()
    for event in match.events.all():
        if match.is_awarded and event.event_type in (*MatchEvent.GOAL_TYPES, MatchEvent.EventType.ASSIST):
            continue
        event.is_own_goal = event.event_type == MatchEvent.EventType.OWN_GOAL
        on_home_side = event.team_id == match.home_team_id
        if event.is_own_goal:
            on_home_side = not on_home_side
        (sides.home if on_home_side else sides.away).append(event)
    return sides
