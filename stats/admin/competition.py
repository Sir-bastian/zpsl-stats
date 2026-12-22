from django.contrib import admin

from stats.models import Competition, Season


class SeasonListInline(admin.TabularInline):
    """A quick list of the competition's seasons. Open a season to edit its clubs."""

    model = Season
    extra = 0
    fields = ("name", "start_date", "end_date", "is_current")
    show_change_link = True


@admin.register(Competition)
class CompetitionAdmin(admin.ModelAdmin):
    list_display = ("name", "short_name", "kind", "display_order")
    prepopulated_fields = {"slug": ("short_name",)}
    inlines = [SeasonListInline]
