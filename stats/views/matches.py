from django.shortcuts import get_object_or_404, render

from stats.models import Match
from stats.services.scoring import events_by_side
from stats.services.seasons import selected_season, use_season

LIST_LENGTH = 10


def results_and_fixtures(request):
    """The chosen season's latest results and next fixtures."""
    season = selected_season(request)
    matches = Match.objects.in_season(season).with_teams()
    context = {
        "season": season,
        "results": matches.finished().order_by("-date", "-time")[:LIST_LENGTH],
        "fixtures": matches.scheduled().order_by("date", "time")[:LIST_LENGTH],
    }
    return render(request, "stats/results_and_fixtures.html", context)


def match_detail(request, match_id):
    """One match: score, status and events in a home column and an away column.

    The page shows the match's own season, so the menu and links follow it.
    """
    match = get_object_or_404(
        Match.objects.with_teams().select_related("season__competition").prefetch_related("events__player"),
        pk=match_id,
    )
    use_season(request, match.season)
    show_events = match.is_finished or match.is_live
    sides = events_by_side(match) if show_events else None
    context = {
        "match": match,
        "season": match.season,
        "home_events": sides.home if sides else [],
        "away_events": sides.away if sides else [],
        "is_finished": match.is_finished,
        "is_live": match.is_live,
    }
    return render(request, "stats/match_detail.html", context)
