from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from stats.models import Match, Team
from stats.services.leaderboards import squad_with_goals
from stats.services.seasons import selected_season
from stats.services.standings import build_league_table, table_window


def team_detail(request, team_id):
    """A club's page for the chosen season: next match, results, table position and squad."""
    team = get_object_or_404(Team, pk=team_id)
    season = selected_season(request)
    club_matches = Match.objects.published().in_season(season).involving(team).with_teams()
    table = build_league_table(season)  # every club in the season (cups too), so it also tells us...
    in_season = any(row.team.pk == team.pk for row in table)  # ...whether this club took part
    window = table_window(table, team) if in_season and season.is_league else None

    context = {
        "team": team,
        "season": season,
        "in_season": in_season,
        "recent_results": club_matches.over().order_by("-date", "-time"),
        "next_fixture": club_matches.scheduled()
        .filter(date__gte=timezone.localdate())
        .order_by("date", "time")
        .first(),
        "players": squad_with_goals(team, season),
        "team_rank": window.team_rank if window else None,
        "relative_standings": window.rows if window else [],
    }
    return render(request, "stats/team_detail.html", context)
