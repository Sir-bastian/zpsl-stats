from django.shortcuts import render

from stats.services.standings import attach_recent_form, get_league_table


def standings(request):
    """The full league table, with each club's last five results."""
    teams = attach_recent_form(get_league_table())
    return render(request, "stats/standings.html", {"teams": teams})
