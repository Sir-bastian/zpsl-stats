from django.contrib import admin

from stats.models import PointDeduction, Season, SeasonTeam


class SeasonTeamInline(admin.TabularInline):
    """The clubs taking part in this season. Type a club's name to add it."""

    model = SeasonTeam
    extra = 0
    fields = ("team", "entry", "outcome", "notes")
    autocomplete_fields = ("team",)
    verbose_name = "club"
    verbose_name_plural = "Clubs in this season"


class PointDeductionInline(admin.TabularInline):
    model = PointDeduction
    extra = 0
    fields = ("team", "points", "reason", "date", "source_url")
    autocomplete_fields = ("team",)


@admin.register(Season)
class SeasonAdmin(admin.ModelAdmin):
    list_display = ("__str__", "competition", "start_date", "end_date", "is_current")
    list_filter = ("competition", "is_current")
    list_select_related = ("competition",)
    search_fields = ("name", "competition__name", "competition__short_name")
    fieldsets = (
        (None, {"fields": ("competition", "name", "slug", "start_date", "end_date", "is_current")}),
        ("League rules", {"fields": ("points_for_win", "points_for_draw")}),
    )
    inlines = [SeasonTeamInline, PointDeductionInline]

