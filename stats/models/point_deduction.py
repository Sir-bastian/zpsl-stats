from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.core.validators import MinValueValidator
from django.db import models

from .season import Season
from .team import Team


class PointDeduction(models.Model):
    """Points taken off a club by the league, e.g. "3 points for fielding an
    ineligible player". The table subtracts these and shows the reason, so fans
    can see why the numbers don't simply add up."""

    season = models.ForeignKey(Season, on_delete=models.CASCADE, related_name="point_deductions")
    team = models.ForeignKey(Team, on_delete=models.PROTECT, related_name="point_deductions")
    points = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    reason = models.CharField(max_length=255)
    date = models.DateField(help_text="The date the league announced the deduction.")
    source_url = models.URLField(blank=True, help_text="Where the deduction was announced (optional).")

    class Meta:
        ordering = ["date", "pk"]

    def __str__(self):
        return f"-{self.points} pts: {self.team} ({self.season})"

    def clean(self):
        try:
            season, team = self.season, self.team
        except ObjectDoesNotExist:
            return  # Django will already say which field is missing.
        if not season.season_teams.filter(team=team).exists():
            raise ValidationError({"team": f"{team} is not taking part in {season}."})
