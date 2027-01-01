# Render production setup

After the `chore/code-structure` change, production **refuses to start** unless its secrets are set in Render. This is deliberate: it stops the site ever running with a weak key or a throwaway database. It also means you **must do steps 1–3 before merging into `main`**, or the next deploy will fail.

## 1. Generate a new secret key

The old key is in public git history, so make a fresh one:

```bash
cd ~/projects/zpsl-stats && source .venv/bin/activate
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

Copy the output (about 50 random characters). Don't save it in any file.

## 2. Set the environment variables in Render

Render → your web service → **Environment** → add or edit:

| Key | Value | Notes |
|---|---|---|
| `SECRET_KEY` | the key from step 1 | Required. Must be 50+ characters |
| `DATABASE_URL` | the Neon connection string | Probably already set. Required |
| `ALLOWED_HOSTS` | `zpsl-stats.onrender.com` | Add your `.co.zw` domain later, comma-separated |
| `PYTHON_VERSION` | `3.13.1` | Optional: pins the Python version Render uses |

Optional (only to create the admin account on a *new* database):
`DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD`.

You don't need to set `DEBUG`: production always has debug off.

## 3. Set the build and start commands

Render → your web service → **Settings**:

| Setting | Value |
|---|---|
| Build Command | `./build.sh` |
| Start Command | `gunicorn zpsl.wsgi:application` |

`build.sh` installs packages, collects static files, applies migrations (see [deploying database changes](deploying-database-changes.md)), repairs old match events if needed, and creates the admin account if those variables are set.

> If your old build command ran `python createsuperuser.py`, it **must** be replaced. That file no longer exists.

## 4. Merge and deploy

1. On GitHub, open a pull request from the feature branch into `main`. (The first one, `chore/code-structure`, was merged on 22 Dec 2026 as pull request #1.)
2. Check that CI shows a **green tick** and that you've approved it on staging (step 5) before merging (see [test 07](../testing/07-ci-on-github.md)). If the branch adds files in `stats/migrations/`, follow [deploying database changes](deploying-database-changes.md) and back up the live database first.
3. Render deploys automatically. Watch **Logs** for `Build successful` and then `Booting worker`.
4. Open the live site and run through [test 05](../testing/05-public-pages.md) quickly.

**If the deploy fails** with `The SECRET_KEY environment variable is not set` (or `DATABASE_URL`), the variable is missing or misspelled in step 2. Fix it and click **Manual Deploy → Deploy latest commit**.

## 5. Staging (a free test copy of the site)

So you can test changes before fans see them:

1. In **Neon**, create a **branch** of your database called `staging`. It's an independent copy, so changes there never touch live data. Copy its connection string.
2. In **Render**, create a **new Web Service** from the same GitHub repo:
   - Instance type: **Free**.
   - Branch: the feature branch you're testing (change it per feature).
   - Same build and start commands as step 3.
   - Environment: a **different** `SECRET_KEY` (generate another), `DATABASE_URL` = the Neon **staging** branch, and `ALLOWED_HOSTS` = the staging service's `.onrender.com` address.
3. Free services sleep when idle, so the first visit takes 30–60 seconds. That's fine for testing.

## 6. Upgrade production before kickoff

Before the 2027 season starts, switch the **production** service to the paid always-on plan (about $7/month), so fans never wait for a sleeping site.
