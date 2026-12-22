"""Helpers that quickly create test data (clubs, players, matches, goals).

Tests use these so each test reads like a football story, e.g.
    dynamos = make_team("Dynamos")
    match = make_match(dynamos, caps, finished=True)
    add_event(match, player=scorer)
"""

import datetime
import itertools

from stats.models import Match, MatchEvent, Player, Team

_counter = itertools.count(1)


def make_team(name=None, **extra):
    number = next(_counter)
    defaults = {
        "name": name or f"Team {number}",
        "city": "Harare",
        "founded_year": 1960,
        "homeground": "Rufaro Stadium",
    }
    defaults.update(extra)
    return Team.objects.create(**defaults)


def make_player(team, name=None, position=Player.Position.FORWARD, **extra):
    return Player.objects.create(
        name=name or f"Player {next(_counter)}", team=team, position=position, **extra
    )


def make_match(home, away, *, finished=False, days_ago=1, status=None, **extra):
    """A match `days_ago` days in the past (negative = in the future)."""
    if status is None:
        status = Match.Status.FINISHED if finished else Match.Status.SCHEDULED
    return Match.objects.create(
        date=datetime.date.today() - datetime.timedelta(days=days_ago),
        time=datetime.time(15, 0),
        venue="Rufaro Stadium",
        home_team=home,
        away_team=away,
        match_status=status,
        **extra,
    )


def add_event(match, *, player=None, team=None, event_type=MatchEvent.EventType.GOAL, minute=10):
    return MatchEvent.objects.create(
        match=match, player=player, team=team, event_type=event_type, minute=minute
    )


def score_match(match, home_goals, away_goals):
    """Give a match a final score by adding goals with unknown scorers."""
    for _ in range(home_goals):
        add_event(match, team=match.home_team)
    for _ in range(away_goals):
        add_event(match, team=match.away_team)
    match.refresh_from_db()
    return match
