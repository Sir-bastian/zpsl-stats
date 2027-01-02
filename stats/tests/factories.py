"""Helpers that quickly create test data (competitions, seasons, clubs, players,
matches, goals).

Tests use these so each test reads like a football story, e.g.
    dynamos = make_team("Dynamos")
    match = make_match(dynamos, caps, finished=True)
    add_event(match, player=scorer)

Unless a test says otherwise, matches go into one default season, "PSL 2026",
and both clubs are added to that season automatically.
"""

import datetime
import itertools

from stats.models import Competition, Match, MatchEvent, MatchSource, Player, PointDeduction, Season, SeasonTeam, Team

_counter = itertools.count(1)


def make_competition(name="Premier Soccer League", short_name="PSL", kind=Competition.Kind.LEAGUE, **extra):
    competition, _ = Competition.objects.get_or_create(
        short_name=short_name,
        defaults={"name": name, "slug": short_name.lower(), "kind": kind, **extra},
    )
    return competition


def make_season(name="2026", competition=None, *, is_current=None, teams=(), **extra):
    """A season (created once, then reused). The first season of a competition is
    its current season unless `is_current` says otherwise."""
    competition = competition or make_competition()
    if is_current is None:
        is_current = not competition.seasons.filter(is_current=True).exists()
    year = int(name[:4]) if name[:4].isdigit() else 2026
    season, _ = Season.objects.get_or_create(
        competition=competition,
        name=name,
        defaults={"start_date": datetime.date(year, 2, 1), "is_current": is_current, **extra},
    )
    for team in teams:
        add_to_season(season, team)
    return season


def default_season():
    return make_season()


def add_to_season(season, team, **extra):
    entry, _ = SeasonTeam.objects.get_or_create(season=season, team=team, defaults=extra)
    return entry


def deduct_points(season, team, points, reason="Fielded an ineligible player", **extra):
    return PointDeduction.objects.create(
        season=season, team=team, points=points, reason=reason,
        date=extra.pop("date", season.start_date + datetime.timedelta(days=30)), **extra,
    )


def make_team(name=None, *, season="default", **extra):
    """A club. It joins the default season unless season=None (or another season) is given."""
    number = next(_counter)
    defaults = {
        "name": name or f"Team {number}",
        "city": "Harare",
        "founded_year": 1960,
        "homeground": "Rufaro Stadium",
    }
    defaults.update(extra)
    team = Team.objects.create(**defaults)
    if season == "default":
        season = default_season()
    if season is not None:
        add_to_season(season, team)
    return team


def make_player(team, name=None, position=Player.Position.FORWARD, **extra):
    return Player.objects.create(
        name=name or f"Player {next(_counter)}", team=team, position=position, **extra
    )


def make_match(home, away, *, finished=False, days_ago=1, status=None, season=None, **extra):
    """A match `days_ago` days in the past (negative = in the future), in `season`
    (the default season if not given). Both clubs are added to the season.
    A finished match is 0-0 unless home_score and away_score are given."""
    if status is None:
        status = Match.Status.FINISHED if finished else Match.Status.SCHEDULED
    season = season or default_season()
    add_to_season(season, home)
    add_to_season(season, away)
    if status in (Match.Status.FINISHED, Match.Status.AWARDED):
        extra.setdefault("home_score", 0)
        extra.setdefault("away_score", 0)
    return Match.objects.create(
        season=season,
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
    """Type in a match's official score."""
    match.home_score, match.away_score = home_goals, away_goals
    match.save()
    return match


def add_source(match, name="PSL Facebook page", **extra):
    return MatchSource.objects.create(match=match, name=name, **extra)
