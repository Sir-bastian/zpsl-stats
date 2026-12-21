from django.shortcuts import render

from stats.models import Match
from stats.services import leaderboards
from stats.services.standings import get_league_table

HOME_LIST_LENGTH = 5


def index(request):
    """Home page: latest results, upcoming fixtures, a mini table and player leaders."""
    context = {
        "standings": get_league_table()[:HOME_LIST_LENGTH],
        "results": Match.objects.finished().with_teams().order_by("-date", "-time")[:HOME_LIST_LENGTH],
        "fixtures": Match.objects.scheduled().with_teams().order_by("date", "time")[:HOME_LIST_LENGTH],
        "top_scorers": leaderboards.top_scorers(10),
        "top_assists": leaderboards.top_assists(10),
        "clean_sheets": leaderboards.top_clean_sheets(5),
    }
    return render(request, "stats/home.html", context)
