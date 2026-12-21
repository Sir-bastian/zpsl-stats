# Test 01 · Run the project on your computer

> **Explains how it works:** [learn 01](../learn/01-how-the-project-is-organised.md)
> **Time:** about 15 minutes the first time.

## A. One-time setup

Open a WSL terminal in the project folder (`~/projects/zpsl-stats`).

```bash
python3 -m venv .venv                     # a private box for this project's packages
source .venv/bin/activate                 # step into the box (your prompt shows "(.venv)")
pip install -r requirements-dev.txt       # all packages, including the test tools
./scripts/install_gitleaks.sh             # the secret scanner
pre-commit install                        # switch on the check-before-commit robot
```

✅ **Pass:** every command finishes without red `ERROR` lines. The last one prints `pre-commit installed at .git/hooks/pre-commit`.

> On Sir-bastian's machine all of this has already been done. Run only `source .venv/bin/activate` each time you open a new terminal.

## B. Run the automated tests

```bash
python manage.py test stats
```

✅ **Pass:** lots of dots, then `Ran 58 tests` (or more) and **`OK`**.
❌ **Fail:** `FAILED (failures=…)`. Copy the lines starting at `FAIL:` and send them to Claude.

## C. Load your backup data into a local database

```bash
python manage.py migrate                           # build the empty local database
python manage.py loaddata zpsl_backup.json         # load teams, players, matches
python manage.py recalculate_standings             # repair old events + count the table
python manage.py createsuperuser                   # make a LOCAL admin login (just for testing)
```

✅ **Pass:** `Installed 101 object(s)`, then `Filled in the team on 16 old match event(s).` and `Recalculated the table numbers for 18 team(s).`
❌ **Fail:** a `UnicodeDecodeError` means the backup file is still UTF-16. Tell Claude.

> Your local database is a separate file (`db.sqlite3`). Nothing you do here touches the live site.

## D. Open the site

```bash
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in your browser.

✅ **Pass:** the home page shows Latest Results, Upcoming Fixtures, League Snapshot and Player Leaders.
❌ **Fail:** a yellow Django error page. Screenshot it for Claude.

Stop the server with **Ctrl + C**.

## E. Done

Carry on with the other guides in [`docs/testing/`](README.md) while the server is running.
