"""Values every page template can use, without each view passing them in."""

from stats.models import Team


def navigation(request):
    """The clubs listed in the menu. Only queried if a template actually uses it."""
    return {"nav_teams": Team.objects.filter(is_in_premier_league=True).only("pk", "name").order_by("name")}
