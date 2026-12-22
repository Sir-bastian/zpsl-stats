from django.contrib import admin

from stats.models import PointDeduction


@admin.register(PointDeduction)
class PointDeductionAdmin(admin.ModelAdmin):
    """Every deduction in one list. Usually added on the season page instead."""

    list_display = ("team", "season", "points", "reason", "date")
    list_filter = ("season",)
    list_select_related = ("team", "season__competition")
    autocomplete_fields = ("team",)
