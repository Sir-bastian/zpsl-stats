"""Step 2 of 3: bring the matches already entered into the new shape.

- Finished matches keep exactly the score they have.
- Matches not played yet had a stored 0-0 that meant nothing. It becomes empty,
  which now means "no score yet".
- If the same match was entered twice, stop with a list, so a person decides which
  one is right. Nothing is changed and the running site is not affected.

On an empty database this does nothing.
"""

from django.db import migrations
from django.db.models import Count


def convert(apps, schema_editor):
    Match = apps.get_model("stats", "Match")

    doubles = (
        Match.objects.order_by()
        .values("season__slug", "home_team__name", "away_team__name")
        .annotate(copies=Count("pk"))
        .filter(copies__gt=1)
    )
    if doubles:
        listed = "; ".join(
            f"{d['home_team__name']} v {d['away_team__name']} ({d['season__slug']}, {d['copies']} times)"
            for d in doubles
        )
        raise RuntimeError(
            f"These matches are entered more than once. Delete the extra ones in the admin first: {listed}"
        )

    Match.objects.filter(match_status="SCHEDULED", home_score=0, away_score=0).update(
        home_score=None, away_score=None
    )


def undo(apps, schema_editor):
    """The old shape can't store an empty score."""
    Match = apps.get_model("stats", "Match")
    Match.objects.filter(home_score=None).update(home_score=0)
    Match.objects.filter(away_score=None).update(away_score=0)


class Migration(migrations.Migration):
    dependencies = [
        ("stats", "0021_match_records"),
    ]

    operations = [
        migrations.RunPython(convert, undo),
    ]
