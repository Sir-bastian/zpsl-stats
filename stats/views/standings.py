from django.shortcuts import render

from stats.services.seasons import selected_season
from stats.services.standings import build_league_table, deductions_in_table


def standings(request):
    """The full league table for the chosen season, with each club's last five
    results and notes explaining any point deductions."""
    season = selected_season(request)
    table = build_league_table(season) if season and season.is_league else []
    context = {
        "season": season,
        "table": table,
        "deductions": deductions_in_table(table),
    }
    return render(request, "stats/standings.html", context)
