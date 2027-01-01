"""Values every page template can use, without each view passing them in.

Everything here is "lazy": the database is only asked if a template actually
uses the value (the admin pages, for example, never do).
"""

from django.utils.functional import SimpleLazyObject

from stats.services.seasons import all_seasons, season_query, selected_season, teams_in_season


def navigation(request):
    return {
        # The season the page shows, and '?season=...' to keep it chosen in links.
        "selected_season": SimpleLazyObject(lambda: selected_season(request)),
        "season_query": lambda: season_query(request),
        # The season menu.
        "season_choices": all_seasons(),
        # The clubs listed in the menu: those taking part in the chosen season.
        # Loaded once as a list, because the menu appears twice (desktop and phone).
        "nav_teams": SimpleLazyObject(lambda: list(teams_in_season(selected_season(request)).only("pk", "name"))),
    }
