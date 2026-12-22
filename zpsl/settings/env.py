"""Small helpers for reading settings from environment variables.

An environment variable is a named value that lives outside the code, for
example SECRET_KEY or DATABASE_URL. Keeping secrets there means they are never
written into a file that gets pushed to GitHub.
"""

import os

from django.core.exceptions import ImproperlyConfigured

TRUE_WORDS = {"1", "true", "yes", "on"}


def env_str(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def env_bool(name: str, default: bool = False) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in TRUE_WORDS


def env_int(name: str, default: int) -> int:
    value = os.environ.get(name)
    return int(value) if value not in (None, "") else default


def env_list(name: str, default: str = "") -> list[str]:
    """Read a comma-separated list, e.g. "a.com, b.com" -> ["a.com", "b.com"]."""
    return [item.strip() for item in os.environ.get(name, default).split(",") if item.strip()]


def env_required(name: str) -> str:
    """Read a variable that MUST exist. Stops the site with a clear message if it is missing."""
    value = env_str(name)
    if not value:
        raise ImproperlyConfigured(
            f"The {name} environment variable is not set. "
            "Production refuses to start without it (see docs/operations/render-production-setup.md)."
        )
    return value
