from django.db import models


class Competition(models.Model):
    """A league or a cup, e.g. the Premier Soccer League or the Chibuku Cup.

    A competition is played once per season: "PSL 2026", "PSL 2027" and
    "Chibuku Cup 2027" are three different Season rows. A season belongs to
    exactly one competition, so cup matches can never end up in the league table.
    """

    class Kind(models.TextChoices):
        LEAGUE = "LEAGUE", "League (every team plays every team, with a table)"
        CUP = "CUP", "Cup (knockout rounds, maybe groups first)"

    name = models.CharField(max_length=100, unique=True, help_text="Full name, e.g. Premier Soccer League.")
    short_name = models.CharField(max_length=20, unique=True, help_text="Short name used on pages, e.g. PSL.")
    slug = models.SlugField(
        max_length=40, unique=True, help_text="Used in web addresses, e.g. psl. Lowercase, no spaces."
    )
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.LEAGUE)
    display_order = models.PositiveSmallIntegerField(
        default=0, help_text="Lower numbers are listed first. The main league should be 0."
    )

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name

    @property
    def is_league(self):
        return self.kind == self.Kind.LEAGUE
