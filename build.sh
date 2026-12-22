#!/usr/bin/env bash
# Render runs this script to build the site on every deploy.
# Render dashboard -> Settings -> Build Command:  ./build.sh
# Render dashboard -> Settings -> Start Command:  gunicorn zpsl.wsgi:application
# See docs/operations/render-production-setup.md
set -o errexit  # stop at the first error

export DJANGO_SETTINGS_MODULE=zpsl.settings.production

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
python manage.py recalculate_standings

# Create the admin account only if its environment variables are set in Render.
if [ -n "${DJANGO_SUPERUSER_USERNAME:-}" ]; then
    python manage.py ensure_superuser
fi
