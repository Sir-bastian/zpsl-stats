# ZPSL Stats Hub

An independent home for Zimbabwe Premier Soccer League statistics: fixtures, results, league tables, match events and player stats, for this season and every season before it.

> **Unofficial.** ZPSL Stats Hub is not affiliated with, endorsed by or connected to the Premier Soccer League, ZIFA, Castle Lager or any club. Club names and badges are used for informational purposes only.

## The problem

ZPSL results and player stats are scattered across club Facebook pages, newspapers and unofficial sites. Fans, journalists and analysts have no single, reliable source of truth, and very little of the league's history is recorded anywhere.

## What it does today

- **Seasons and competitions**: every season of the league (and, soon, the Chibuku Cup and Munhumutapa Cup) is kept separately, with a **season switcher** that changes the whole site.
- **League table** for any season: points, goal difference, last-five form and point deductions (with the reason), always calculated from the results.
- **Results and fixtures**, each with a **match page** showing goals, own goals and cards.
- **Club pages**: next match, recent results, table position and squad.
- **Player leaders**: top scorers, assists and clean sheets.
- **Admin panel** for entering matches and events.

## Where it's going

The site is being built towards the **2027 season kickoff (26–28 February 2027)**:
- cup rounds, matchweeks, venues and referees;
- official scores with optional detailed events;
- lineups, referees and player pages;
- volunteer data entry with admin approval.

See the full plan in the [Development Guide](docs/DEVELOPMENT_GUIDE.md) ([PDF](docs/DEVELOPMENT_GUIDE.pdf)).

## Built with

Django 6 (Python) · PostgreSQL on Neon · Bootstrap 5 · Render (hosting) · GitHub Actions (CI)

## Quick start (your own computer)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
./scripts/install_gitleaks.sh && pre-commit install    # secret scanning before every commit
python manage.py migrate
python manage.py test stats                              # run the automated tests
python manage.py runserver                               # open http://127.0.0.1:8000/
```

Full step-by-step instructions are in [docs/testing/01-run-the-project-on-your-computer.md](docs/testing/01-run-the-project-on-your-computer.md).

## Documentation

| Folder | What's inside |
|---|---|
| [`docs/DEVELOPMENT_GUIDE.md`](docs/DEVELOPMENT_GUIDE.md) | How we work, the phase plan, future features, decisions |
| [`docs/learn/`](docs/learn/) | Plain-language chapters explaining how the code works |
| [`docs/testing/`](docs/testing/) | Step-by-step test guides for each feature |
| [`docs/operations/`](docs/operations/) | Running the live site: passwords, Render setup, GitHub security |

## Security

Secrets (keys, passwords, database addresses) are never stored in the code. They come from environment variables. Every commit and push is scanned for secrets. See [docs/learn/02-settings-and-keeping-secrets-safe.md](docs/learn/02-settings-and-keeping-secrets-safe.md).

## How it's built

This project is built with a "human architect + AI builder" approach: the owner decides what to build and tests every feature, and Claude writes the code with plain-language explanations in `docs/learn/`.
