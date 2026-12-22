"""Small helpers for templates. Load with {% load stats_extras %}."""

import logging
from functools import lru_cache
from pathlib import PurePosixPath

from django import template
from django.contrib.staticfiles import finders
from django.templatetags.static import static

register = template.Library()
logger = logging.getLogger(__name__)

LOGO_FOLDER = "stats/images/team_logos"


@lru_cache(maxsize=512)
def _static_file_exists(path: str) -> bool:
    """Checked once per file name, then remembered (badges only change with a new deploy)."""
    exists = finders.find(path) is not None
    if not exists:
        logger.warning("Club badge file is missing: %s (showing a placeholder instead)", path)
    return exists


@register.filter
def logo_url(team):
    """Web address of a club's badge, or "" if it has none or the file is missing.

    Works whether the stored value is "dynamos_fc.jpg" or "team_logos/dynamos_fc.jpg".
    A missing file must never crash a page: in production, asking for the address
    of a file that doesn't exist raises an error, so we check first.
    """
    if not team or not team.logo:
        return ""
    path = f"{LOGO_FOLDER}/{PurePosixPath(team.logo).name}"
    if not _static_file_exists(path):
        return ""
    try:
        return static(path)
    except ValueError:  # file exists but wasn't collected (e.g. collectstatic not re-run)
        logger.warning("Club badge not collected for production: %s", path)
        return ""


@register.filter
def social_handle(value):
    """'@dynamos_fc' -> 'dynamos_fc', for building social-media links."""
    return (value or "").strip().lstrip("@")


@register.filter
def stat_value(obj, attribute_name):
    """Read a number by name, e.g. {{ player|stat_value:"goals_count" }}. Missing -> 0."""
    return getattr(obj, attribute_name, 0) or 0
