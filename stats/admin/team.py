from django.contrib import admin

from stats.models import SeasonTeam, Team


class SeasonEntryInline(admin.TabularInline):
    """The seasons this club took part in (promotion and relegation history)."""

    model = SeasonTeam
    extra = 0
    fields = ("season", "entry", "outcome", "notes")
    verbose_name = "season"
    verbose_name_plural = "Seasons this club took part in"


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "homeground")
    list_filter = ("season_entries__season",)
    # search_fields also powers the type-to-search boxes that pick a club elsewhere.
    search_fields = ("name", "city")
    fieldsets = (
        ("Basic info", {"fields": ("name", "city", "founded_year", "homeground", "logo")}),
        ("Online", {"fields": ("website", "twitter_handle", "instagram_handle")}),
    )
    inlines = [SeasonEntryInline]
