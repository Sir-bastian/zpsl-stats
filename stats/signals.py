"""Automatic reactions to database changes ("signals").

These stay thin: they only decide WHEN to recalculate, and call the services
in stats/services/ to do the actual maths.

- A match is saved or deleted  -> refresh the table rows of every club involved,
  including clubs that were in the match BEFORE an edit (e.g. the wrong team was
  picked and then corrected), and whatever the new status is.
- A match event is saved or deleted -> recount that match's score (which also
  refreshes both clubs' table rows).

`raw=True` means Django is loading a fixture file (`loaddata`); we skip work then
and you run `python manage.py recalculate_standings` afterwards.
"""

from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver

from .models import Match, MatchEvent
from .services.scoring import refresh_match_score
from .services.standings import recalculate_teams


@receiver(pre_save, sender=Match)
def remember_previous_teams(sender, instance, raw=False, **kwargs):
    instance._previous_team_ids = set()
    if raw or instance.pk is None:
        return
    previous = Match.objects.filter(pk=instance.pk).values_list("home_team_id", "away_team_id").first()
    if previous:
        instance._previous_team_ids = set(previous)


@receiver(post_save, sender=Match)
def refresh_standings_after_match_save(sender, instance, raw=False, **kwargs):
    if raw:
        return
    recalculate_teams(instance.team_ids | getattr(instance, "_previous_team_ids", set()))


@receiver(post_delete, sender=Match)
def refresh_standings_after_match_delete(sender, instance, **kwargs):
    recalculate_teams(instance.team_ids)


@receiver(post_save, sender=MatchEvent)
@receiver(post_delete, sender=MatchEvent)
def refresh_score_after_event_change(sender, instance, raw=False, **kwargs):
    if raw:
        return
    refresh_match_score(instance.match_id)
