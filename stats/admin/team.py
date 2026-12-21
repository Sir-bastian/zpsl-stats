from django.contrib import admin, messages

from stats.models import Team
from stats.services.standings import recalculate_teams

TABLE_FIELDS = (
    "points",
    "played",
    "wins",
    "draws",
    "losses",
    "goals_for",
    "goals_against",
    "goal_difference",
)


@admin.action(description="Recalculate the selected teams' table numbers")
def recalculate_stats(modeladmin, request, queryset):
    recalculate_teams(queryset.values_list("pk", flat=True))
    modeladmin.message_user(request, f"Recalculated {queryset.count()} team(s).", messages.SUCCESS)


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "is_in_premier_league", "played", "points")
    list_filter = ("is_in_premier_league",)
    search_fields = ("name", "city")
    # Table numbers are calculated automatically, so they can be seen but not edited.
    readonly_fields = TABLE_FIELDS
    fieldsets = (
        ("Basic info", {"fields": ("name", "city", "founded_year", "homeground", "logo", "is_in_premier_league")}),
        ("Online", {"fields": ("website", "twitter_handle", "instagram_handle")}),
        ("Auto-calculated table numbers", {"fields": TABLE_FIELDS}),
    )
    actions = [recalculate_stats]
