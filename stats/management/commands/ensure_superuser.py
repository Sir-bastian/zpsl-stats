"""Create the admin account from environment variables, if it doesn't exist yet.

Replaces the old createsuperuser.py, which had the login written in the code.

Environment variables (set them in Render or in your local .env file, never in code):
    DJANGO_SUPERUSER_USERNAME
    DJANGO_SUPERUSER_EMAIL
    DJANGO_SUPERUSER_PASSWORD

If the account already exists, nothing changes. To change a forgotten password,
use `python manage.py changepassword <username>` instead
(see docs/operations/reset-admin-password.md).
"""

import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

REQUIRED = ("DJANGO_SUPERUSER_USERNAME", "DJANGO_SUPERUSER_EMAIL", "DJANGO_SUPERUSER_PASSWORD")


class Command(BaseCommand):
    help = "Create the admin (superuser) account from environment variables if it doesn't exist."

    def handle(self, *args, **options):
        missing = [name for name in REQUIRED if not os.environ.get(name)]
        if missing:
            raise CommandError(f"These environment variables are not set: {', '.join(missing)}")

        username = os.environ["DJANGO_SUPERUSER_USERNAME"]
        User = get_user_model()
        if User.objects.filter(username=username).exists():
            self.stdout.write(f"Admin account '{username}' already exists. Nothing changed.")
            return

        User.objects.create_superuser(
            username=username,
            email=os.environ["DJANGO_SUPERUSER_EMAIL"],
            password=os.environ["DJANGO_SUPERUSER_PASSWORD"],
        )
        self.stdout.write(self.style.SUCCESS(f"Admin account '{username}' created."))
