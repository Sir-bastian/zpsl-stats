from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils.text import slugify

from .competition import Competition


class Season(models.Model):
    """One edition of a competition, e.g. "PSL 2027" or "Chibuku Cup 2027".

    Everything on the public site is shown for ONE season at a time (the season
    switcher). The rules that can differ between seasons are stored here, so a
    change of rules is a setting, not a code change.
    """

    competition = models.ForeignKey(Competition, on_delete=models.PROTECT, related_name="seasons")
    name = models.CharField(max_length=20, help_text='Usually the year, e.g. "2027".')
    slug = models.SlugField(
        max_length=60,
        unique=True,
        blank=True,
        help_text='Used in web addresses, e.g. "psl-2027". Filled in automatically if left empty.',
    )
    start_date = models.DateField(help_text="The date of the first match (or the planned start).")
    end_date = models.DateField(null=True, blank=True, help_text="Leave empty until the season is over.")
    is_current = models.BooleanField(
        default=False,
        help_text=(
            "The season fans see first. Only one season per competition can be current; "
            "the current season of the main league is the site's default."
        ),
    )

    # League rules (used by the table). Losing always gives 0 points.
    points_for_win = models.PositiveSmallIntegerField(default=3)
    points_for_draw = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["competition__display_order", "-start_date"]
        constraints = [
            models.UniqueConstraint(fields=["competition", "name"], name="one_season_name_per_competition"),
            models.UniqueConstraint(
                fields=["competition"],
                condition=Q(is_current=True),
                name="one_current_season_per_competition",
            ),
        ]

    def __str__(self):
        return f"{self.competition.short_name} {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.competition.short_name} {self.name}")
        super().save(*args, **kwargs)

    def clean(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "The season can't end before it starts."})
        if self.is_current and self.competition_id:
            others = Season.objects.filter(competition_id=self.competition_id, is_current=True).exclude(pk=self.pk)
            if others.exists():
                raise ValidationError(
                    {"is_current": f"{others.first()} is already the current season. Untick it there first."}
                )

    @property
    def is_league(self):
        return self.competition.is_league
