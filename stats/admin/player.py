from django.contrib import admin

from stats.models import Player


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    # search_fields also powers the type-to-search boxes when picking a player for an event.
    search_fields = ("name", "team__name")
    list_display = ("name", "team", "position", "age")
    list_filter = ("position", "team")
    list_select_related = ("team",)
