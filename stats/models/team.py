from django.db import models


class Team(models.Model):
    """A football club: the facts that don't change from season to season.

    Which seasons a club played in is recorded in SeasonTeam (promotion and
    relegation). League-table numbers are NOT stored here: the table is
    calculated from the matches whenever it is needed (stats/services/standings.py),
    so it can never go out of date and is correct for every season.
    """

    name = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    founded_year = models.IntegerField()
    homeground = models.CharField(max_length=100)
    # File name of the club badge in stats/static/stats/images/team_logos/
    logo = models.CharField(max_length=255, null=True, blank=True)

    website = models.URLField(blank=True, null=True)
    twitter_handle = models.CharField(max_length=50, blank=True, null=True)
    instagram_handle = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
