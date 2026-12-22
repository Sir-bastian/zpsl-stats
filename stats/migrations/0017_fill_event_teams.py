"""Fill in MatchEvent.team for events that existed before the field was added.

Uses each player's current club, which is correct for existing data because no
recorded player has transferred since their events were entered. From now on,
the team is saved with the event, so later transfers can't change old matches.
"""

from django.db import migrations


def fill_event_teams(apps, schema_editor):
    MatchEvent = apps.get_model("stats", "MatchEvent")
    events = MatchEvent.objects.filter(team__isnull=True, player__isnull=False).select_related("player")
    for event in events:
        event.team_id = event.player.team_id
        event.save(update_fields=["team"])


class Migration(migrations.Migration):
    dependencies = [
        ("stats", "0016_event_team_and_match_rules"),
    ]

    operations = [
        migrations.RunPython(fill_event_teams, migrations.RunPython.noop),
    ]
