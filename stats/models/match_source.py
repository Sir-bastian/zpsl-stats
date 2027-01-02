from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from .match import Match


class MatchSource(models.Model):
    """Where a fact about a match came from, e.g. a Facebook post.

    One match can have several. Each says what it covers, because the league's
    page usually gives only the score while a club's post names the scorers.
    """

    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name="sources")
    name = models.CharField(max_length=100, help_text='Who posted it, e.g. "PSL Facebook page".')
    url = models.URLField("link", max_length=500, blank=True, help_text="Link to the post, if there is one.")
    is_official = models.BooleanField(
        "official", default=False, help_text="Tick only for the league itself (the PSL or ZIFA), not a club."
    )
    covers_score = models.BooleanField("score", default=True)
    covers_scorers = models.BooleanField("scorers", default=False)
    covers_lineups = models.BooleanField("lineups", default=False)
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, editable=False, related_name="+"
    )
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["added_at", "pk"]

    def __str__(self):
        return self.name

    def clean(self):
        if not (self.covers_score or self.covers_scorers or self.covers_lineups):
            raise ValidationError("Tick what this source covers: the score, the scorers or the lineups.")
