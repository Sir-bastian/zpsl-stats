from django.shortcuts import get_object_or_404, render

from stats.models import Match
from stats.services.scoring import events_by_side, scorers_known
from stats.services.seasons import selected_season, use_season
from stats.services.sources import trust_level

LIST_LENGTH = 10


def results_and_fixtures(request):
    """The chosen season's latest results and next fixtures."""
    season = selected_season(request)
    matches = Match.objects.published().in_season(season).with_teams()
    context = {
        "season": season,
        "results": matches.over().order_by("-date", "-time")[:LIST_LENGTH],
        "fixtures": matches.scheduled().order_by("date", "time")[:LIST_LENGTH],
        "called_off": matches.called_off().order_by("-date", "-time")[:LIST_LENGTH],
    }
    return render(request, "stats/results_and_fixtures.html", context)


def match_detail(request, match_id):
    """One match: score, status and events in a home column and an away column.

    The page shows the match's own season, so the menu and links follow it.
    """
    match = get_object_or_404(
        Match.objects.published()
        .with_teams()
        .select_related("season__competition")
        .prefetch_related("events__player", "sources"),
        pk=match_id,
    )
    use_season(request, match.season)
    sides = events_by_side(match)
    context = {
        "match": match,
        "season": match.season,
        "home_events": sides.home,
        "away_events": sides.away,
        "scorers": scorers_known(match),
        "sources": match.sources.all(),
        "trust": trust_level(match) if match.has_score else None,
    }
    return render(request, "stats/match_detail.html", context)
