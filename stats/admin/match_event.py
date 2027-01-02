from django import forms
from django.contrib import admin

from stats.models import MatchEvent
from stats.services.scoring import goal_problems


class MatchEventForm(forms.ModelForm):
    def _post_clean(self):
        """After the event's own checks: does the match still add up with this event in it?"""
        super()._post_clean()
        if self.errors:
            return
        match = self.instance.match
        others = match.events.exclude(pk=self.instance.pk)
        for problem in goal_problems(match, [*others, self.instance]):
            self.add_error(None, problem)


@admin.register(MatchEvent)
class MatchEventAdmin(admin.ModelAdmin):
    """A list of every event, useful for finding and fixing mistakes.

    Usually it's easier to add events on the match page itself.
    """

    form = MatchEventForm
    list_display = ("__str__", "match", "team", "event_type", "minute")
    list_filter = ("event_type", "team")
    list_select_related = ("match__home_team", "match__away_team", "player", "team")
    search_fields = ("player__name", "match__home_team__name", "match__away_team__name")
    autocomplete_fields = ("match", "player", "related_player")
    fields = ("match", "event_type", "minute", "player", "team", "related_player")
