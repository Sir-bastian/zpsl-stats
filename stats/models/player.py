from datetime import date

from django.db import models

from .team import Team


class Player(models.Model):
    """A footballer. `team` is the club they play for *now*.

    Never use `player.team` to work out what happened in an old match: the
    player may have transferred since. Match events store their own `team`.
    """

    class Position(models.TextChoices):
        GOALKEEPER = "GK", "Goalkeeper"
        DEFENDER = "DEF", "Defender"
        MIDFIELDER = "MID", "Midfielder"
        FORWARD = "FWD", "Forward"

    name = models.CharField(max_length=100)
    team = models.ForeignKey(Team, on_delete=models.PROTECT)
    position = models.CharField(max_length=5, choices=Position.choices, default=Position.MIDFIELDER)
    date_of_birth = models.DateField(null=True, blank=True)
    nationality = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        # The same name can't be registered twice at the same club.
        unique_together = ("name", "team")

    def __str__(self):
        return f"{self.name} ({self.team})"

    @property
    def age(self):
        """Age in whole years today, or None when the date of birth is unknown."""
        if not self.date_of_birth:
            return None
        today = date.today()
        birthday_not_passed = (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        return today.year - self.date_of_birth.year - (1 if birthday_not_passed else 0)
