"""
Settings for the live site (and the staging copy) on Render.

Every secret comes from an environment variable set in the Render dashboard.
If SECRET_KEY or DATABASE_URL is missing, the site refuses to start, so it can
never run with a weak key or silently fall back to a throwaway database.
See docs/operations/render-production-setup.md.
"""

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F401,F403
from .env import env_bool, env_int, env_list, env_required, env_str

DEBUG = False

SECRET_KEY = env_required("SECRET_KEY")
if len(SECRET_KEY) < 50 or SECRET_KEY.startswith(("django-insecure-", "dev-only-")):
    raise ImproperlyConfigured(
        "SECRET_KEY is too weak for production. Generate a new one "
        "(see docs/operations/render-production-setup.md)."
    )

# Which web addresses this site answers to. Render tells us its own address.
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "zpsl-stats.onrender.com")
render_host = env_str("RENDER_EXTERNAL_HOSTNAME")
if render_host and render_host not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(render_host)

CSRF_TRUSTED_ORIGINS = [f"https://{host}" for host in ALLOWED_HOSTS if not host.startswith(".")]

DATABASES = {
    "default": dj_database_url.parse(
        env_required("DATABASE_URL"),
        conn_max_age=600,
        conn_health_checks=True,
    )
}

# --- HTTPS and cookie security ---
# Render sits in front of Django and tells it whether the visitor used HTTPS.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", True)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
# HSTS tells browsers "only ever use HTTPS for this site". Start small (1 hour);
# raise it once the .co.zw domain is settled.
SECURE_HSTS_SECONDS = env_int("SECURE_HSTS_SECONDS", 3600)
# Subdomains/preload stay off until the custom domain is decided, so we silence
# Django's reminders about them.
SILENCED_SYSTEM_CHECKS = ["security.W005", "security.W021"]

# --- Static files: compressed, with fingerprinted names so browsers cache safely ---
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
# If a template asks for a file that doesn't exist (e.g. a missing badge), show
# a broken image instead of crashing the whole page.
WHITENOISE_MANIFEST_STRICT = False
