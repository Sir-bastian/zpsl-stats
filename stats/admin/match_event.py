from django.contrib import admin

from stats.models import MatchEvent


@admin.register(MatchEvent)
class MatchEventAdmin(admin.ModelAdmin):
    """A list of every event, useful for finding and fixing mistakes.

    Usually it's easier to add events on the match page itself.
    """

    list_display = ("__str__", "match", "team", "event_type", "minute")
    list_filter = ("event_type", "team")
    list_select_related = ("match__home_team", "match__away_team", "player", "team")
    search_fields = ("player__name", "match__home_team__name", "match__away_team__name")
    autocomplete_fields = ("match", "player", "related_player")
    fields = ("match", "event_type", "minute", "player", "team", "related_player")
