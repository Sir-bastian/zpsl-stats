from django.core.management.base import BaseCommand

from stats.services.scoring import fill_missing_event_teams
from stats.services.standings import recalculate_all_standings


class Command(BaseCommand):
    help = (
        "Repair stored numbers: give old match events their team (e.g. after loading an old "
        "backup), then recount every club's league-table numbers from its finished matches."
    )

    def handle(self, *args, **options):
        fixed = fill_missing_event_teams()
        if fixed:
            self.stdout.write(f"Filled in the team on {fixed} old match event(s).")
        count = recalculate_all_standings()
        self.stdout.write(self.style.SUCCESS(f"Recalculated the table numbers for {count} team(s)."))
