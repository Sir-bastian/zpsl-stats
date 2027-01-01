from django.db import models

from .season import Season
from .team import Team


class SeasonTeam(models.Model):
    """A club taking part in one season.

    This is how promotion and relegation are recorded: a club relegated after
    PSL 2026 simply has no SeasonTeam row in PSL 2027, and a promoted club gets
    a new one. Nothing is stored on the club itself, so old seasons stay correct.
    """

    class Entry(models.TextChoices):
        PROMOTED = "PROMOTED", "Promoted into this season"
        RELEGATED = "RELEGATED", "Relegated into this season (from a higher league)"
        ADMITTED = "ADMITTED", "Admitted (new club or special entry)"

    class Outcome(models.TextChoices):
        CHAMPIONS = "CHAMPIONS", "Champions / winners"
        RELEGATED = "RELEGATED", "Relegated at the end of the season"
        PROMOTED = "PROMOTED", "Promoted at the end of the season"
        WITHDREW = "WITHDREW", "Withdrew during the season"
        EXPELLED = "EXPELLED", "Expelled"

    season = models.ForeignKey(Season, on_delete=models.CASCADE, related_name="season_teams")
    team = models.ForeignKey(Team, on_delete=models.PROTECT, related_name="season_entries")
    entry = models.CharField(
        max_length=12,
        choices=Entry.choices,
        blank=True,
        help_text="How the club got into this season. Leave empty if it was already in this league.",
    )
    outcome = models.CharField(
        max_length=12,
        choices=Outcome.choices,
        blank=True,
        help_text="What happened to the club at the end. Leave empty while the season is running.",
    )
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["season", "team__name"]
        constraints = [
            models.UniqueConstraint(fields=["season", "team"], name="team_once_per_season"),
        ]

    def __str__(self):
        return f"{self.team} in {self.season}"
