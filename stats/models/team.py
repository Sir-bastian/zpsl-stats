from django.db import models


class Team(models.Model):
    """A football club.

    The numbers at the bottom (points, played, wins, ...) are *stored copies* of
    the league table, kept up to date by stats/services/standings.py whenever a
    match changes. Never edit them by hand.
    """

    name = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    founded_year = models.IntegerField()
    homeground = models.CharField(max_length=100)
    # File name of the club badge in stats/static/stats/images/team_logos/
    logo = models.CharField(max_length=255, null=True, blank=True)
    # Phase 1 replaces this with per-season membership (promotion/relegation).
    is_in_premier_league = models.BooleanField(default=True)

    website = models.URLField(blank=True, null=True)
    twitter_handle = models.CharField(max_length=50, blank=True, null=True)
    instagram_handle = models.CharField(max_length=50, blank=True, null=True)

    # Stored league-table numbers (recalculated automatically).
    points = models.IntegerField(default=0)
    played = models.IntegerField(default=0)
    wins = models.IntegerField(default=0)
    draws = models.IntegerField(default=0)
    losses = models.IntegerField(default=0)
    goals_for = models.IntegerField(default=0)
    goals_against = models.IntegerField(default=0)
    goal_difference = models.IntegerField(default=0)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
