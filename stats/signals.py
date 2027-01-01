"""Automatic reactions to database changes ("signals").

These stay thin: they only decide WHEN something must be recounted, and call
the services in stats/services/ to do the work.

- A match event is saved or deleted -> recount that match's score from its events.

The league table needs no signal: it is calculated live from the matches
whenever a page shows it (stats/services/standings.py).

`raw=True` means Django is loading a fixture file (`loaddata`); we skip work then
and you run `python manage.py recalculate_standings` afterwards.
"""

from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import MatchEvent
from .services.scoring import refresh_match_score


@receiver(post_save, sender=MatchEvent)
@receiver(post_delete, sender=MatchEvent)
def refresh_score_after_event_change(sender, instance, raw=False, **kwargs):
    if raw:
        return
    refresh_match_score(instance.match_id)
