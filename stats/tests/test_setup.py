"""Settings and admin-account safety checks."""

import os
import secrets
import subprocess
import sys
from pathlib import Path
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.test import SimpleTestCase, TestCase

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_production_settings(extra_env):
    """Import the production settings in a fresh Python process with only `extra_env` set."""
    env = {key: value for key, value in os.environ.items()
           if key not in {"SECRET_KEY", "DATABASE_URL", "DJANGO_SETTINGS_MODULE"}}
    env.update(extra_env)
    code = "import django.conf as c; c.settings.DEBUG"
    env["DJANGO_SETTINGS_MODULE"] = "zpsl.settings.production"
    return subprocess.run([sys.executable, "-c", code], cwd=PROJECT_ROOT, env=env,
                          capture_output=True, text=True)


class ProductionSettingsTests(SimpleTestCase):
    def test_refuses_to_start_without_secret_key(self):
        result = load_production_settings({"DATABASE_URL": "sqlite:///x.sqlite3"})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SECRET_KEY environment variable is not set", result.stderr)

    def test_refuses_to_start_without_database(self):
        result = load_production_settings({"SECRET_KEY": secrets.token_urlsafe(64)})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DATABASE_URL environment variable is not set", result.stderr)

    def test_refuses_a_weak_key(self):
        result = load_production_settings({"SECRET_KEY": "short", "DATABASE_URL": "sqlite:///x.sqlite3"})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("too weak", result.stderr)

    def test_starts_with_proper_settings(self):
        result = load_production_settings(
            {"SECRET_KEY": secrets.token_urlsafe(64), "DATABASE_URL": "sqlite:///x.sqlite3"}
        )
        self.assertEqual(result.returncode, 0, result.stderr)


class EnsureSuperuserTests(TestCase):
    def env(self, **overrides):
        values = {
            "DJANGO_SUPERUSER_USERNAME": "boss",
            "DJANGO_SUPERUSER_EMAIL": "boss@example.com",
            "DJANGO_SUPERUSER_PASSWORD": secrets.token_urlsafe(16),
        }
        values.update(overrides)
        return mock.patch.dict(os.environ, values)

    def test_creates_admin_from_environment_once(self):
        with self.env():
            call_command("ensure_superuser", stdout=open(os.devnull, "w"))
            call_command("ensure_superuser", stdout=open(os.devnull, "w"))  # second run changes nothing
        self.assertEqual(get_user_model().objects.filter(username="boss", is_superuser=True).count(), 1)

    def test_fails_clearly_when_variables_missing(self):
        with self.env(DJANGO_SUPERUSER_PASSWORD=""):
            with self.assertRaisesMessage(CommandError, "DJANGO_SUPERUSER_PASSWORD"):
                call_command("ensure_superuser")
