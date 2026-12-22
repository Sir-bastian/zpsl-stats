# 02 · Settings and keeping secrets safe

> **Test guide:** [02 Secret protection](../testing/02-secret-protection.md)
> **Related operations:** [Reset the admin password](../operations/reset-admin-password.md) · [Render production setup](../operations/render-production-setup.md)

## What went wrong before

Two secrets were written straight into the code, and the code is on public GitHub:

1. **The Django `SECRET_KEY`** in `zpsl/settings.py`. Django uses this key to sign login cookies. Anyone who has it could pretend to be logged in as the admin.
2. **The admin password** in `createsuperuser.py` (commit `6ae1587`). It was later blanked, but **git keeps every old version forever**, so the password can still be read in the history.

Think of it like writing your house key's shape on a public noticeboard, then rubbing it out. People who already photographed the board still have it. The fix is **not** to rub harder. The fix is to **change the locks**: a new admin password and a new secret key. Then the old ones are useless.

## Rule 1: secrets live in environment variables, never in code

An **environment variable** is a named value that lives *outside* the code, set on the computer running the site. For example, `SECRET_KEY` and `DATABASE_URL`.

- On **Render**, you type them into the dashboard (Settings → Environment).
- On **your computer**, you can put them in a file called **`.env`**. Git is told never to upload it.

The code just asks "what's the value of `SECRET_KEY`?" and never contains the answer:

```python
# zpsl/settings/production.py
SECRET_KEY = env_required("SECRET_KEY")
```

`env_required` comes from `zpsl/settings/env.py`. If the variable is missing, it **stops the site from starting** with a clear message, so production can never run with a missing or weak key.

## Rule 2: different settings for different places

The site runs in three places, and each needs slightly different settings. So `settings.py` became a folder of four files:

| File | Used where | Key differences |
|---|---|---|
| `base.py` | Everywhere | Apps, templates, time zone (Africa/Harare), static files |
| `development.py` | Your computer (`manage.py` uses it by default) | Debug pages on, local SQLite database, reads your `.env` |
| `production.py` | Render (`wsgi.py` uses it by default) | Debug off, HTTPS only, secure cookies, **refuses to start** without `SECRET_KEY` and `DATABASE_URL` |
| `env.py` | Helper | Small functions to read environment variables safely |

**Example: why debug must be off on the live site.** When something breaks with debug ON, Django shows a detailed error page with code, file paths and settings. That's helpful on your computer and dangerous on the internet. The old site had `DEBUG = True` hardcoded, so every fan who hit an error saw the insides of the site. Now `production.py` always sets `DEBUG = False`.

**Example: why production refuses to start without a database.** The old settings silently fell back to a SQLite file if `DATABASE_URL` was missing. On Render that file is wiped on every deploy, so results could have quietly disappeared. Now a missing `DATABASE_URL` stops the site with a clear error.

## Rule 3: `.gitignore` keeps private files off GitHub

`.gitignore` is a list of files git pretends don't exist. It now covers:
- **Secrets:** `.env` files (but not `.env.example`, which is a blank template), keys and certificates.
- **Databases and backups:** `*.sqlite3`, database dumps, and files like `zpsl_backup.json`. These can contain private data such as emails and password hashes.
- **Python and editor clutter:** `.venv/`, `__pycache__/`, `.vscode/`, and so on.

`zpsl_backup.json` was removed from git tracking. It's still on your computer, just no longer uploaded.

## Rule 4: a robot checks every commit for secrets

Even careful people slip. So we use **gitleaks**, a secret scanner, in two places:

1. **Before every commit, on your computer** (the *pre-commit hook*). If you try to commit something like `create_superuser("admin", "me@example.com", "<a real password>")`, the commit is **stopped** and you see which file and rule caught it.
2. **On every push, on GitHub** (CI). This is a second net in case the hook wasn't installed.

gitleaks' built-in rules know about API tokens and private keys, but they missed both of our real leaks. So [`.gitleaks.toml`](../../.gitleaks.toml) adds rules for:
- a `SECRET_KEY` written into code;
- keys starting with `django-insecure-`;
- passwords typed into `create_superuser`, `create_user` or `set_password`;
- `password = "..."` style assignments;
- database addresses with a username and password inside.

**Placeholders are allowed.** Writing `<password>` in documentation isn't a secret, so anything inside `< >` is ignored.

**`.gitleaksignore`** lists the three *old* leaks already in history, so CI doesn't fail forever on history we can't change. Every *new* leak still fails.

> **Belt and braces:** turn on GitHub's own *push protection* too. It blocks a push containing a known secret format before it ever reaches GitHub. See [operations/github-push-protection.md](../operations/github-push-protection.md).

## The admin account: created from environment variables

`createsuperuser.py` (with its typed-in login) is gone. In its place:

```bash
python manage.py ensure_superuser
```

It reads `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL` and `DJANGO_SUPERUSER_PASSWORD` from the environment. If the account already exists it does **nothing**, so it never overwrites your password. To change a forgotten password, use [the reset guide](../operations/reset-admin-password.md).

## Words to know from this chapter

[Environment variable](glossary.md#environment-variable) · [Secret key](glossary.md#secret-key) · [Debug mode](glossary.md#debug-mode) · [`.gitignore`](glossary.md#gitignore) · [Pre-commit hook](glossary.md#pre-commit-hook) · [gitleaks](glossary.md#gitleaks) · [HTTPS](glossary.md#https)
