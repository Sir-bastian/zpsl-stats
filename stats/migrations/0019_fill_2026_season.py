"""Move the existing data into the new structure.

Before this, the site had one unnamed "season": every match, and every club
with is_in_premier_league ticked. This migration:

1. creates the competitions we track: the Premier Soccer League (a league), and
   the Chibuku Cup and Munhumutapa Cup (cups, with no seasons yet);
2. creates the season "PSL 2026" and marks it as current;
3. puts every Premier League club, and every club that played in a match, into
   PSL 2026;
4. puts every existing match into PSL 2026.

A brand-new empty database (for example the one the automated tests use) has
no clubs and no matches, so nothing is created there: the admin sets it up.
"""

import datetime

from django.db import migrations

SEASON_NAME = "2026"


def fill_2026_season(apps, schema_editor):
    Competition = apps.get_model("stats", "Competition")
    Season = apps.get_model("stats", "Season")
    SeasonTeam = apps.get_model("stats", "SeasonTeam")
    Match = apps.get_model("stats", "Match")
    Team = apps.get_model("stats", "Team")

    if not Team.objects.exists() and not Match.objects.exists():
        return  # empty database: nothing to move

    psl, _ = Competition.objects.get_or_create(
        slug="psl",
        defaults={"name": "Premier Soccer League", "short_name": "PSL", "kind": "LEAGUE", "display_order": 0},
    )
    for order, (slug, name, short_name) in enumerate(
        [("chibuku-cup", "Chibuku Cup", "Chibuku"), ("munhumutapa-cup", "Munhumutapa Cup", "Munhumutapa")],
        start=1,
    ):
        Competition.objects.get_or_create(
            slug=slug, defaults={"name": name, "short_name": short_name, "kind": "CUP", "display_order": order}
        )

    first_match = Match.objects.order_by("date").values_list("date", flat=True).first()
    season, _ = Season.objects.get_or_create(
        competition=psl,
        name=SEASON_NAME,
        defaults={
            "slug": "psl-2026",
            "start_date": first_match or datetime.date(2026, 1, 1),
            "is_current": not Season.objects.filter(competition=psl, is_current=True).exists(),
        },
    )

    team_ids = set(Team.objects.filter(is_in_premier_league=True).values_list("pk", flat=True))
    for home_id, away_id in Match.objects.values_list("home_team_id", "away_team_id"):
        team_ids.update([home_id, away_id])
    for team_id in sorted(team_ids):
        SeasonTeam.objects.get_or_create(season=season, team_id=team_id)

    Match.objects.filter(season__isnull=True).update(season=season)


class Migration(migrations.Migration):
    dependencies = [
        ("stats", "0018_competitions_and_seasons"),
    ]

    operations = [
        # Going backwards needs no undo here: the previous migration removes the new tables.
        migrations.RunPython(fill_2026_season, migrations.RunPython.noop),
    ]
