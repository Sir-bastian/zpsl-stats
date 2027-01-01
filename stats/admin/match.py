from django.contrib import admin

from stats.models import Match, MatchEvent, Team
from stats.services.seasons import default_season


class MatchEventInline(admin.TabularInline):
    """Lets you add goals, cards etc. directly on the match page.

    Type to search for players. If you pick a player from neither team, saving
    shows a clear error (checked in MatchEvent.clean()).
    For a goal with an unknown scorer, leave the player empty and pick the team.
    """

    model = MatchEvent
    extra = 1
    fields = ("event_type", "minute", "player", "team", "related_player")
    autocomplete_fields = ("player", "related_player")

    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)
        if obj is not None and obj.home_team_id and obj.away_team_id:
            # Only offer the two clubs playing in this match.
            formset.form.base_fields["team"].queryset = Team.objects.filter(pk__in=obj.team_ids)
        return formset


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ("__str__", "season", "date", "home_team", "away_team", "home_score", "away_score", "match_status")
    list_filter = ("season", "match_status", "date")
    list_select_related = ("season__competition", "home_team", "away_team")
    search_fields = ("home_team__name", "away_team__name", "venue")
    date_hierarchy = "date"
    inlines = [MatchEventInline]
    # For now the score is counted from goal events (Phase 1 adds an official typed score).
    readonly_fields = ("home_score", "away_score")

    def get_changeform_initial_data(self, request):
        """New matches start in the site's current season (it can still be changed)."""
        initial = super().get_changeform_initial_data(request)
        season = default_season()
        if season and "season" not in initial:
            initial["season"] = season.pk
        return initial
