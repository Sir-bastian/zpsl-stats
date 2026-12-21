"""
Settings for working on your own computer. `python manage.py ...` uses these.

- Reads an optional `.env` file in the project folder (never committed; see .env.example).
- Debug pages are ON, so errors show full details while you develop.
- Uses a local SQLite database file unless DATABASE_URL is set.
"""

import warnings

from dotenv import load_dotenv

from .base import BASE_DIR

# Load .env BEFORE reading any variables. Real environment variables win over the file.
load_dotenv(BASE_DIR / ".env", override=False)

import dj_database_url  # noqa: E402

from .base import *  # noqa: E402,F401,F403
from .env import env_bool, env_list, env_str  # noqa: E402

DEBUG = env_bool("DEBUG", True)

# Not a real secret: only ever used on your own computer. Production refuses to
# start without its own SECRET_KEY, and rejects this placeholder.
SECRET_KEY = env_str("SECRET_KEY") or "dev-only-placeholder-key-never-used-in-production"

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]", "testserver", *env_list("ALLOWED_HOSTS")]

DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=0,
    )
}

# WhiteNoise warns when the `staticfiles` folder doesn't exist yet. Locally that's
# normal (Django serves static files itself), so hide the warning.
warnings.filterwarnings("ignore", message="No directory at", module="whitenoise.base")
