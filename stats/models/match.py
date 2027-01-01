from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q

from .season import Season
from .team import Team


class MatchQuerySet(models.QuerySet):
    """Ready-made filters, so every page asks for matches the same way."""

    def finished(self):
        return self.filter(match_status=Match.Status.FINISHED)

    def scheduled(self):
        return self.filter(match_status=Match.Status.SCHEDULED)

    def in_season(self, season):
        return self.filter(season=season)

    def involving(self, team):
        return self.filter(Q(home_team=team) | Q(away_team=team))

    def with_teams(self):
        """Load both clubs in the same database trip (avoids one query per match)."""
        return self.select_related("home_team", "away_team")


class Match(models.Model):
    """One fixture between two clubs, in one season of one competition.

    The score is currently worked out from the goal events (see
    stats/services/scoring.py). Phase 1 adds an official score typed in by the admin.
    """

    class Status(models.TextChoices):
        FINISHED = "FINISHED", "Finished"
        SCHEDULED = "SCHEDULED", "Scheduled"
        LIVE = "LIVE", "LIVE"

    season = models.ForeignKey(Season, on_delete=models.PROTECT, related_name="matches")
    date = models.DateField()
    time = models.TimeField()
    venue = models.CharField(max_length=255)
    home_team = models.ForeignKey(Team, related_name="home_matches", on_delete=models.PROTECT)
    away_team = models.ForeignKey(Team, related_name="away_matches", on_delete=models.PROTECT)
    home_score = models.PositiveIntegerField(default=0)
    away_score = models.PositiveIntegerField(default=0)
    match_status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)

    objects = MatchQuerySet.as_manager()

    class Meta:
        constraints = [
            # The database itself refuses a match where a club plays itself.
            models.CheckConstraint(
                condition=~Q(home_team=F("away_team")),
                name="match_teams_must_differ",
            ),
        ]

    def __str__(self):
        return f"{self.home_team} vs {self.away_team} ({self.date:%d %b %Y})"

    def clean(self):
        """Friendly errors in the admin form, before anything reaches the database."""
        if self.home_team_id and self.home_team_id == self.away_team_id:
            raise ValidationError({"away_team": "A team can't play against itself."})
        self._check_teams_are_in_season()

    def _check_teams_are_in_season(self):
        if not self.season_id:
            return  # Django already reports the missing season.
        in_season = set(
            self.season.season_teams.filter(team_id__in=self.team_ids).values_list("team_id", flat=True)
        )
        errors = {}
        for field in ("home_team", "away_team"):
            team_id = getattr(self, f"{field}_id")
            if team_id and team_id not in in_season:
                team = getattr(self, field)
                errors[field] = f"{team} is not taking part in {self.season}. Add the club to the season first."
        if errors:
            raise ValidationError(errors)

    @property
    def is_finished(self):
        return self.match_status == self.Status.FINISHED

    @property
    def is_live(self):
        return self.match_status == self.Status.LIVE

    @property
    def team_ids(self):
        return {self.home_team_id, self.away_team_id}
