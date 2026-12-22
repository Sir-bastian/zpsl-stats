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

✅ **Pass:** lots of dots, then `Ran 96 tests` (or more) and **`OK`**.
❌ **Fail:** `FAILED (failures=…)`. Copy the lines starting at `FAIL:` and send them to Claude.

## C. Load your backup data into a local database

```bash
python manage.py migrate                           # build the empty local database
python manage.py loaddata zpsl_backup.json         # load teams, players, matches
python manage.py recalculate_standings             # repair old events (if any)
python manage.py createsuperuser                   # make a LOCAL admin login (just for testing)
```

✅ **Pass:** `Installed 123 object(s)`, then `Filled in the team on 0 old match event(s).`
❌ **Fail:** a `UnicodeDecodeError` means the backup file is still UTF-16. `Team has no field named 'is_in_premier_league'` means you loaded the **old-format** backup (`zpsl_backup_old_format.json`), which only works with the old code. Use `zpsl_backup.json`. Tell Claude if either happens.

> **Already have a local database from before?** You don't need to load anything again. Just run `python manage.py migrate`: it moves your existing data into PSL 2026 (see [learn 07](../learn/07-competitions-and-seasons.md)).

> Your local database is a separate file (`db.sqlite3`). Nothing you do here touches the live site.

## D. Open the site

```bash
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in your browser.

✅ **Pass:** the home page shows a **Season** menu (PSL 2026), Latest Results, Upcoming Fixtures, PSL 2026 Snapshot and Player Leaders.
❌ **Fail:** a yellow Django error page. Screenshot it for Claude.

Stop the server with **Ctrl + C**.

## E. Done

Carry on with the other guides in [`docs/testing/`](README.md) while the server is running.
