from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from stats.models import Match, Team
from stats.services.leaderboards import squad_with_goals
from stats.services.standings import get_league_table, table_window


def team_detail(request, team_id):
    """A club's page: next match, recent results, table position and squad."""
    team = get_object_or_404(Team, pk=team_id)
    club_matches = Match.objects.involving(team).with_teams()
    window = table_window(get_league_table(), team)

    context = {
        "team": team,
        "recent_results": club_matches.finished().order_by("-date", "-time"),
        "next_fixture": club_matches.scheduled()
        .filter(date__gte=timezone.localdate())
        .order_by("date", "time")
        .first(),
        "players": squad_with_goals(team),
        "team_rank": window.team_rank,
        "relative_standings": window.rows,
        "start_rank": window.first_rank,
    }
    return render(request, "stats/team_detail.html", context)
