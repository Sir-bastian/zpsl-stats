"""Which season a page shows (the season switcher).

Every public page shows ONE season. Fans pick it from the season menu, which
adds `?season=psl-2026` to the web address. Without that, they see the
default season: the current season of the main league.

Putting the season in the address (instead of remembering it in a cookie)
means a link someone shares on WhatsApp opens the same season for everyone.
"""

from stats.models import Season, Team

SEASON_PARAM = "season"
_CACHE_ATTR = "_zpsl_season"
_EXPLICIT_ATTR = "_zpsl_season_explicit"


def _seasons():
    return Season.objects.select_related("competition")


def default_season():
    """The season fans see first: the current season of the main competition
    (lowest display order). If no season is marked current, the newest one.
    Returns None when no season exists yet."""
    current = _seasons().filter(is_current=True).order_by("competition__display_order", "competition__name")
    return current.first() or _seasons().order_by("-start_date").first()


def season_from_slug(slug: str):
    """The season with this web-address name, or None."""
    return _seasons().filter(slug=slug).first() if slug else None


def selected_season(request):
    """The season this page should show. Worked out once per page view, then remembered."""
    if hasattr(request, _CACHE_ATTR):
        return getattr(request, _CACHE_ATTR)
    season = season_from_slug(request.GET.get(SEASON_PARAM, "").strip())
    explicit = season is not None
    if season is None:
        season = default_season()  # unknown or missing ?season= falls back quietly
    setattr(request, _CACHE_ATTR, season)
    setattr(request, _EXPLICIT_ATTR, explicit)
    return season


def use_season(request, season) -> None:
    """Make the page show this season, e.g. a match page shows its match's season."""
    setattr(request, _CACHE_ATTR, season)
    setattr(request, _EXPLICIT_ATTR, season is not None)


def season_query(request) -> str:
    """'?season=psl-2026' to add to links, so the chosen season stays chosen
    from page to page. Empty when the fan is on the default season."""
    season = selected_season(request)
    if season is None or not getattr(request, _EXPLICIT_ATTR, False):
        return ""
    return f"?{SEASON_PARAM}={season.slug}"


def all_seasons():
    """Every season, grouped by competition (main league first), newest first."""
    return _seasons().order_by("competition__display_order", "competition__name", "-start_date")


def teams_in_season(season):
    """The clubs taking part in a season, A to Z."""
    if season is None:
        return Team.objects.none()
    return Team.objects.filter(season_entries__season=season).order_by("name")
