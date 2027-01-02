from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from .match import Match
from .player import Player
from .team import Team


class MatchEvent(models.Model):
    """Something that happened in a match: a goal, a card, a substitution...

    `team` is the club the player was playing for IN THIS MATCH. It is filled in
    automatically from the player when the event is first saved, and never
    changes after that, so a later transfer can't rewrite old results.
    A goal with an unknown scorer can still be recorded: leave the player empty
    and choose the team.
    """

    class EventType(models.TextChoices):
        GOAL = "GOAL", "Goal"
        ASSIST = "ASSIST", "Assist"
        YELLOW_CARD = "YELLOW", "Yellow Card"
        RED_CARD = "RED", "Red Card"
        OWN_GOAL = "OWN_GOAL", "Own Goal"
        SUBSTITUTION = "SUB", "Substitution"
        PENALTY = "PENALTY", "Penalty"

    # Goals credited to the player who scored them.
    SCORING_TYPES = (EventType.GOAL, EventType.PENALTY)
    # Everything that puts a goal on the scoreboard.
    GOAL_TYPES = (*SCORING_TYPES, EventType.OWN_GOAL)

    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name="events")
    player = models.ForeignKey(
        Player, on_delete=models.SET_NULL, related_name="match_events", null=True, blank=True
    )
    team = models.ForeignKey(
        Team,
        on_delete=models.PROTECT,
        related_name="match_events",
        null=True,
        blank=True,
        help_text="The club the player played for in this match. Filled in from the player if left empty.",
    )
    # Optional: the other player involved (e.g. the player coming on in a substitution).
    related_player = models.ForeignKey(
        Player, on_delete=models.SET_NULL, null=True, blank=True, related_name="related_match_events"
    )
    event_type = models.CharField(max_length=20, choices=EventType.choices, default=EventType.GOAL)
    minute = models.PositiveIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(130)]
    )

    class Meta:
        ordering = ["minute"]

    def __str__(self):
        who = self.player.name if self.player else "Unknown player"
        minute = f" {self.minute}'" if self.minute else ""
        return f"{self.get_event_type_display()} - {who}{minute}"

    def save(self, *args, **kwargs):
        self._fill_team_from_player()
        super().save(*args, **kwargs)

    def _fill_team_from_player(self):
        if self.team_id is None and self.player_id is not None:
            self.team_id = self.player.team_id

    def clean(self):
        team_was_chosen = self.team_id is not None
        self._fill_team_from_player()
        try:
            match = self.match
        except ObjectDoesNotExist:
            return  # Django will already complain that the match is missing.

        if self.team_id is None:
            raise ValidationError("Choose the player, or at least the team, for this event.")

        if self.team_id not in {match.home_team_id, match.away_team_id}:
            if not team_was_chosen and self.player_id:
                # The team was filled in from the player's CURRENT club, which isn't in
                # this match. Common when entering old matches for transferred players.
                raise ValidationError(
                    {
                        "team": (
                            f"{self.player.name} currently plays for {self.player.team}, who are not in "
                            "this match. Choose the team they played for in this match."
                        )
                    }
                )
            raise ValidationError({"team": "This team is not playing in this match."})
