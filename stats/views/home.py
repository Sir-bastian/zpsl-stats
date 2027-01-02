from django.shortcuts import render

from stats.models import Match
from stats.services import leaderboards
from stats.services.seasons import selected_season
from stats.services.standings import build_league_table

HOME_LIST_LENGTH = 5


def index(request):
    """Home page for the chosen season: latest results, next fixtures, a mini table
    (leagues only) and player leaders."""
    season = selected_season(request)
    matches = Match.objects.published().in_season(season).with_teams()
    context = {
        "season": season,
        "standings": build_league_table(season)[:HOME_LIST_LENGTH] if season and season.is_league else [],
        "results": matches.over().order_by("-date", "-time")[:HOME_LIST_LENGTH],
        "fixtures": matches.scheduled().order_by("date", "time")[:HOME_LIST_LENGTH],
        "top_scorers": leaderboards.top_scorers(season, 10),
        "top_assists": leaderboards.top_assists(season, 10),
        "clean_sheets": leaderboards.top_clean_sheets(season, 5),
    }
    return render(request, "stats/home.html", context)
