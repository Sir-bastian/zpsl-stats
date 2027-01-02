from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet

from stats.models import Match, MatchEvent, MatchSource, Team
from stats.services.scoring import goal_problems
from stats.services.seasons import default_season
from stats.services.sources import needs_score_source


def _kept_forms(formset):
    """The rows that will exist after saving: filled in, and not ticked for deletion."""
    return [form for form in formset.forms if form.cleaned_data and not form.cleaned_data.get("DELETE")]


class MatchEventFormSet(BaseInlineFormSet):
    """Checks all the goals together against the score being saved with them."""

    def clean(self):
        super().clean()
        if any(self.errors) or None in self.instance.team_ids:
            return  # those mistakes are reported first
        problems = goal_problems(self.instance, [form.instance for form in _kept_forms(self)])
        if problems:
            raise ValidationError(problems)


class MatchSourceFormSet(BaseInlineFormSet):
    """A new or changed result can't be published without saying where it came from."""

    def clean(self):
        super().clean()
        if any(self.errors) or not needs_score_source(self.instance):
            return
        if not any(form.cleaned_data.get("covers_score") for form in _kept_forms(self)):
            raise ValidationError("Add the source of this score, or untick Published to save it as a draft.")


class MatchSourceInline(admin.TabularInline):
    model = MatchSource
    formset = MatchSourceFormSet
    extra = 1
    fields = ("name", "url", "is_official", "covers_score", "covers_scorers", "covers_lineups")


class MatchEventInline(admin.TabularInline):
    """Lets you add goals, cards etc. directly on the match page.

    Type to search for players. If you pick a player from neither team, saving
    shows a clear error (checked in MatchEvent.clean()).
    For a goal with an unknown scorer, leave the player empty and pick the team.
    """

    model = MatchEvent
    formset = MatchEventFormSet
    extra = 1
    fields = ("event_type", "minute", "player", "team", "related_player")
    autocomplete_fields = ("player", "related_player")

    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)
        if obj is not None and obj.home_team_id and obj.away_team_id:
            # Only offer the two clubs playing in this match.
            formset.form.base_fields["team"].queryset = Team.objects.filter(pk__in=obj.team_ids)
        return formset


class NeedsCheckingFilter(admin.SimpleListFilter):
    title = "needs checking"
    parameter_name = "check"

    def lookups(self, request, model_admin):
        return [("no_source", "Result with no source"), ("empty_draw", "0-0 with no source or events")]

    def queryset(self, request, queryset):
        if self.value() == "no_source":
            return queryset.filter(home_score__isnull=False, sources__isnull=True)
        if self.value() == "empty_draw":
            return queryset.filter(home_score=0, away_score=0, sources__isnull=True, events__isnull=True)
        return queryset


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = (
        "__str__", "season", "matchweek", "date", "home_score", "away_score", "match_status", "is_published",
    )
    list_filter = (NeedsCheckingFilter, "season", "match_status", "is_published", "matchweek", "date")
    list_select_related = ("season__competition", "home_team", "away_team")
    search_fields = ("home_team__name", "away_team__name", "venue")
    date_hierarchy = "date"
    inlines = [MatchSourceInline, MatchEventInline]
    fieldsets = (
        (None, {"fields": ("season", "matchweek", ("home_team", "away_team"), ("date", "time"), "venue")}),
        (
            "Result",
            {
                "fields": (
                    "match_status",
                    ("home_score", "away_score"),
                    ("home_half_time", "away_half_time"),
                    "is_published",
                )
            },
        ),
        (
            "If the match was postponed, abandoned, cancelled or awarded",
            {"fields": ("status_note", "score_stands", ("home_score_on_pitch", "away_score_on_pitch"))},
        ),
    )

    def get_changeform_initial_data(self, request):
        """New matches start in the site's current season (it can still be changed)."""
        initial = super().get_changeform_initial_data(request)
        season = default_season()
        if season and "season" not in initial:
            initial["season"] = season.pk
        return initial

    def save_formset(self, request, form, formset, change):
        """Remember who added each source."""
        if formset.model is MatchSource:
            for row in formset.forms:
                if row.instance.pk is None:
                    row.instance.added_by = request.user
        super().save_formset(request, form, formset, change)
