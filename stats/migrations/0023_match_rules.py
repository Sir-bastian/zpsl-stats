"""Step 3 of 3: now that the old matches are in shape, the database itself refuses
duplicate matches and results without a score."""

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("stats", "0022_keep_old_scores"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name="match",
            constraint=models.UniqueConstraint(
                condition=models.Q(
                    ("match_status__in", ["ABANDONED", "CANCELLED"]), _negated=True
                ),
                fields=("season", "home_team", "away_team"),
                name="one_home_match_per_pair_per_season",
                violation_error_message="This match is already recorded: these clubs already meet at this home side in this season. Edit the existing match instead.",
            ),
        ),
        migrations.AddConstraint(
            model_name="match",
            constraint=models.CheckConstraint(
                condition=models.Q(
                    models.Q(
                        ("match_status__in", ["FINISHED", "AWARDED"]), _negated=True
                    ),
                    models.Q(
                        ("away_score__isnull", False), ("home_score__isnull", False)
                    ),
                    _connector="OR",
                ),
                name="result_needs_a_score",
                violation_error_message="Type the full-time score for both clubs.",
            ),
        ),
    ]
