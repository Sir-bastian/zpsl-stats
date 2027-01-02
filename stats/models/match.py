import datetime

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q
from django.utils import timezone

from .season import Season
from .team import Team


def played_to_a_result(prefix=""):
    """Filter: matches whose goals were really scored in a result that stands.

    Used for player numbers. Awarded matches are left out, because the goals of an
    overturned match leave player totals. `prefix` lets other tables reuse the
    rule, e.g. played_to_a_result("match_events__match__").
    """
    return Q(**{f"{prefix}is_published": True}) & (
        Q(**{f"{prefix}match_status": "FINISHED"})
        | Q(**{f"{prefix}match_status": "ABANDONED", f"{prefix}score_stands": True})
    )


class MatchQuerySet(models.QuerySet):
    """Ready-made filters, so every page asks for matches the same way."""

    def published(self):
        """Matches fans may see. Every public page starts here."""
        return self.filter(is_published=True)

    def counts_in_table(self):
        """Published results that earn points: finished, awarded, or abandoned with the score standing."""
        return self.filter(played_to_a_result() | Q(is_published=True, match_status=Match.Status.AWARDED))

    def counts_for_players(self):
        """Published results whose goals and clean sheets count for players."""
        return self.filter(played_to_a_result())

    def over(self):
        """Matches that will not be played further (the results lists)."""
        return self.filter(match_status__in=[Match.Status.FINISHED, Match.Status.AWARDED, Match.Status.ABANDONED])

    def finished(self):
        return self.filter(match_status=Match.Status.FINISHED)

    def scheduled(self):
        return self.filter(match_status=Match.Status.SCHEDULED)

    def called_off(self):
        return self.filter(match_status__in=[Match.Status.POSTPONED, Match.Status.CANCELLED])

    def in_season(self, season):
        return self.filter(season=season)

    def involving(self, team):
        return self.filter(Q(home_team=team) | Q(away_team=team))

    def with_teams(self):
        """Load both clubs in the same database trip (avoids one query per match)."""
        return self.select_related("home_team", "away_team")


class Match(models.Model):
    """One fixture between two clubs, in one season of one competition.

    The score is typed in by the admin and is the truth. Goal events add detail
    (who scored, when) and are checked against it, but never change it
    (see stats/services/scoring.py). An empty score means "not known", never 0-0.
    """

    class Status(models.TextChoices):
        SCHEDULED = "SCHEDULED", "Scheduled"
        LIVE = "LIVE", "Live"
        FINISHED = "FINISHED", "Finished"
        POSTPONED = "POSTPONED", "Postponed"
        ABANDONED = "ABANDONED", "Abandoned"
        CANCELLED = "CANCELLED", "Cancelled"
        AWARDED = "AWARDED", "Awarded by the league"

    # A match with one of these statuses has kicked off, so it can't be in the future.
    STARTED = (Status.LIVE, Status.FINISHED, Status.ABANDONED)
    # A match with one of these statuses has no score.
    WITHOUT_SCORE = (Status.SCHEDULED, Status.POSTPONED, Status.CANCELLED)

    season = models.ForeignKey(Season, on_delete=models.PROTECT, related_name="matches")
    matchweek = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(60)],
        help_text="The league round, e.g. 5. A postponed match keeps its original matchweek.",
    )
    date = models.DateField()
    time = models.TimeField(help_text="Kick-off, Zimbabwe time.")
    venue = models.CharField(max_length=255, blank=True, help_text="Leave empty if not yet confirmed.")
    home_team = models.ForeignKey(Team, related_name="home_matches", on_delete=models.PROTECT)
    away_team = models.ForeignKey(Team, related_name="away_matches", on_delete=models.PROTECT)
    home_score = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="Official full-time score. Leave empty until it is known."
    )
    away_score = models.PositiveSmallIntegerField(null=True, blank=True)
    home_half_time = models.PositiveSmallIntegerField(
        "home half-time score", null=True, blank=True, help_text="Leave empty if not known."
    )
    away_half_time = models.PositiveSmallIntegerField("away half-time score", null=True, blank=True)
    match_status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    status_note = models.CharField(
        "reason or ruling",
        max_length=255,
        blank=True,
        help_text="Why the match was postponed, abandoned, cancelled or awarded. Fans can see this.",
    )
    score_stands = models.BooleanField(
        default=False,
        help_text="Abandoned matches only: tick if the league ruled that the score stands.",
    )
    home_score_on_pitch = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="Awarded matches only: the score before the ruling. Kept for the record, not shown to fans.",
    )
    away_score_on_pitch = models.PositiveSmallIntegerField(null=True, blank=True)
    is_published = models.BooleanField(
        "published",
        default=True,
        help_text="Untick to keep this match as a draft that fans can't see and no table counts.",
    )

    objects = MatchQuerySet.as_manager()

    class Meta:
        constraints = [
            # The database itself refuses a match where a club plays itself.
            models.CheckConstraint(
                condition=~Q(home_team=F("away_team")),
                name="match_teams_must_differ",
            ),
            # One home and one away meeting per season. An abandoned or cancelled
            # match may be played again, so those don't block a second record.
            models.UniqueConstraint(
                fields=["season", "home_team", "away_team"],
                condition=~Q(match_status__in=["ABANDONED", "CANCELLED"]),
                name="one_home_match_per_pair_per_season",
                violation_error_message=(
                    "This match is already recorded: these clubs already meet at this home side in this season. "
                    "Edit the existing match instead."
                ),
            ),
            # A result without a score can never reach the table.
            models.CheckConstraint(
                condition=~Q(match_status__in=["FINISHED", "AWARDED"])
                | Q(home_score__isnull=False, away_score__isnull=False),
                name="result_needs_a_score",
                violation_error_message="Type the full-time score for both clubs.",
            ),
        ]

    def __str__(self):
        return f"{self.home_team} vs {self.away_team} ({self.date:%d %b %Y})"

    def clean(self):
        """Friendly errors in the admin form, before anything reaches the database."""
        if self.home_team_id and self.home_team_id == self.away_team_id:
            raise ValidationError({"away_team": "A team can't play against itself."})
        self._check_teams_are_in_season()
        self._check_scores()
        self._check_status()

    def _check_scores(self):
        pairs = (
            ("home_score", "away_score", "full-time score"),
            ("home_half_time", "away_half_time", "half-time score"),
            ("home_score_on_pitch", "away_score_on_pitch", "score on the pitch"),
        )
        for home, away, label in pairs:
            if (getattr(self, home) is None) != (getattr(self, away) is None):
                missing = home if getattr(self, home) is None else away
                raise ValidationError({missing: f"Type the {label} for both clubs, or leave both empty."})

        if self.match_status in self.WITHOUT_SCORE and (self.home_score is not None or self.home_half_time is not None):
            raise ValidationError(
                {"match_status": f"A {self.get_match_status_display().lower()} match can't have a score. "
                                 "Change the status, or clear the scores."}
            )

        if self.home_half_time is not None and self.match_status != self.Status.LIVE:
            home, away = self.score_from_play
            if home is not None and (self.home_half_time > home or self.away_half_time > away):
                raise ValidationError({"home_half_time": "The half-time score can't be higher than the full-time score."})

    def _check_status(self):
        errors = {}
        status = self.match_status
        if status in self.STARTED and self.date and self.time and self.kickoff > timezone.now():
            errors["date"] = f"This match hasn't kicked off yet, so it can't be {self.get_match_status_display().lower()}."
        if status in (self.Status.AWARDED, self.Status.CANCELLED) and not self.status_note.strip():
            errors["status_note"] = "Write the reason or ruling, so fans know what happened."
        if self.score_stands:
            if status != self.Status.ABANDONED:
                errors["score_stands"] = "Only an abandoned match needs this tick."
            elif self.home_score is None:
                errors["home_score"] = "Type the score that stands."
        if self.home_score_on_pitch is not None and status != self.Status.AWARDED:
            errors["home_score_on_pitch"] = "Only an awarded match has a separate score on the pitch."
        if errors:
            raise ValidationError(errors)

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
    def kickoff(self):
        """Date and time together, in Zimbabwe time."""
        return timezone.make_aware(datetime.datetime.combine(self.date, self.time))

    @property
    def score_from_play(self):
        """(home, away) that the goals on the pitch must add up to, or (None, None) if unknown."""
        if self.is_awarded:
            return self.home_score_on_pitch, self.away_score_on_pitch
        return self.home_score, self.away_score

    @property
    def has_score(self):
        return self.home_score is not None and self.away_score is not None

    @property
    def is_awarded(self):
        return self.match_status == self.Status.AWARDED

    @property
    def is_finished(self):
        return self.match_status == self.Status.FINISHED

    @property
    def is_live(self):
        return self.match_status == self.Status.LIVE

    @property
    def team_ids(self):
        return {self.home_team_id, self.away_team_id}
