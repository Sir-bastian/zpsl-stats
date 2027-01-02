"""How far a score can be trusted, worked out from its sources.

Nobody types the trust level in, so it can never disagree with the sources listed.
"""

from django.db import models

from stats.models import Match


class Trust(models.TextChoices):
    UNVERIFIED = "unverified", "Unverified"
    SINGLE = "single", "Single source"
    MULTIPLE = "multiple", "Multiple sources"
    OFFICIAL = "official", "Official"


def trust_level(match) -> Trust:
    """Only sources that cover the SCORE count here."""
    sources = [source for source in match.sources.all() if source.covers_score]
    if any(source.is_official for source in sources):
        return Trust.OFFICIAL
    if len(sources) > 1:
        return Trust.MULTIPLE
    return Trust.SINGLE if sources else Trust.UNVERIFIED


def needs_score_source(match) -> bool:
    """Is this a new or changed result that is about to go public?

    Results entered before sources existed may still be edited without one (they
    show as Unverified), as long as their score and status stay the same.
    """
    if not (match.is_published and match.has_score):
        return False
    if match.pk is None:
        return True
    saved = Match.objects.filter(pk=match.pk).values_list(
        "is_published", "match_status", "home_score", "away_score"
    ).first()
    return saved != (match.is_published, match.match_status, match.home_score, match.away_score)
