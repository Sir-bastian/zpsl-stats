from django.core.management.base import BaseCommand

from stats.services.scoring import fill_missing_event_teams


class Command(BaseCommand):
    help = (
        "Repair data after loading an old backup file: give old match events the team "
        "the player played for. (League tables are calculated live, so they need no recount.)"
    )

    def handle(self, *args, **options):
        fixed = fill_missing_event_teams()
        self.stdout.write(self.style.SUCCESS(f"Filled in the team on {fixed} old match event(s)."))
