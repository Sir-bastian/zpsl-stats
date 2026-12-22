from django.shortcuts import get_object_or_404, render

from stats.models import Match
from stats.services.scoring import events_by_side

LIST_LENGTH = 10


def results_and_fixtures(request):
    """The latest results and the next fixtures."""
    context = {
        "results": Match.objects.finished().with_teams().order_by("-date", "-time")[:LIST_LENGTH],
        "fixtures": Match.objects.scheduled().with_teams().order_by("date", "time")[:LIST_LENGTH],
    }
    return render(request, "stats/results_and_fixtures.html", context)


def match_detail(request, match_id):
    """One match: score, status and events in a home column and an away column."""
    match = get_object_or_404(
        Match.objects.with_teams().prefetch_related("events__player"),
        pk=match_id,
    )
    show_events = match.is_finished or match.is_live
    sides = events_by_side(match) if show_events else None
    context = {
        "match": match,
        "home_events": sides.home if sides else [],
        "away_events": sides.away if sides else [],
        "is_finished": match.is_finished,
        "is_live": match.is_live,
    }
    return render(request, "stats/match_detail.html", context)
