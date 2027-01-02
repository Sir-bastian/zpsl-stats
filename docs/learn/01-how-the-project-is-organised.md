# 01 · How the project is organised

> **Test guide:** [01 Run the project on your computer](../testing/01-run-the-project-on-your-computer.md)

## The big idea: one job per file

Think of a football club. The coach doesn't also wash the kits, sell tickets and mark the pitch. Each person has **one job**, so when something goes wrong you know exactly who to talk to.

Our code works the same way. Before this change, some files did many jobs at once. For example, `models.py` stored the data *and* did the league table maths *and* worked out top scorers. Now each file has one clear job.

**Why this matters:**
- **Easier to find things.** Wrong league table? Open `stats/services/standings.py`. Nowhere else.
- **Easier to fix things safely.** A change in one file can't accidentally break an unrelated one.
- **Easier to grow.** In Phase 1 we add seasons, lineups and referees. Each gets its own file instead of making one giant file even bigger.
- **Easier to test.** Small pieces with one job are easy to check one at a time.

## The map

```
zpsl-stats/
├── manage.py                  ← the "remote control" for Django commands
├── build.sh                   ← the steps Render follows to build the live site
├── requirements.txt           ← packages the live site needs
├── requirements-dev.txt       ← extra tools for your computer only (tests, PDF, secret scan)
├── .env.example               ← a list of settings you can put in your own private .env
├── .gitignore                 ← files git must never upload (secrets, databases…)
├── .gitleaks.toml             ← rules for the secret scanner
├── .pre-commit-config.yaml    ← checks that run before every commit
├── .github/workflows/ci.yml   ← checks GitHub runs on every push
│
├── zpsl/                      ← project-wide setup
│   ├── urls.py                ← the front door: sends /admin/ to the admin, everything else to stats
│   ├── wsgi.py                ← how the web server (gunicorn) starts the site
│   └── settings/              ← settings, split by "where is the site running?"
│       ├── base.py            ← shared by every copy of the site
│       ├── development.py     ← your computer
│       ├── production.py      ← Render (live site and staging)
│       └── env.py             ← helpers to read environment variables
│
├── stats/                     ← the app: everything about football data
│   ├── models/                ← WHAT we store (one file per table)
│   │   ├── competition.py  season.py  season_team.py  point_deduction.py
│   │   ├── team.py  player.py  match.py  match_event.py  match_source.py
│   ├── services/              ← the BRAIN: all football logic
│   │   ├── seasons.py         ← which season a page shows (the season switcher)
│   │   ├── standings.py       ← league table, form, table position
│   │   ├── scoring.py         ← checks goals against the typed score, events per side
│   │   ├── sources.py         ← how far a score can be trusted
│   │   └── leaderboards.py    ← top scorers, assists, clean sheets, squad goals
│   ├── views/                 ← the PAGES: gather data, pick a template
│   │   ├── home.py  standings.py  matches.py  teams.py
│   ├── admin/                 ← the ADMIN PANEL screens (one file per model)
│   ├── templates/stats/       ← the HTML layouts of the pages
│   │   └── partials/          ← small reusable pieces (club badge, event line…)
│   ├── templatetags/          ← little helpers templates can use (badge address…)
│   ├── context_processors.py  ← data every page gets (season menu, clubs menu)
│   ├── management/commands/   ← our own `manage.py` commands
│   ├── migrations/            ← step-by-step history of database changes
│   ├── static/stats/          ← CSS files and club badges
│   └── tests/                 ← automated tests (the robot's checklist)
│
├── scripts/                   ← helper scripts (build the PDF, install gitleaks)
└── docs/                      ← all documentation
    ├── DEVELOPMENT_GUIDE.md/.pdf   ← how we work and the plan
    ├── learn/                 ← these chapters
    ├── testing/               ← your test guides
    └── operations/            ← how to run the live site (passwords, Render)
```

## How a page request travels through the code

Let's follow a fan who opens **`/standings/`** on their phone:

1. **`zpsl/urls.py`** sees the address isn't `/admin/` and passes it to `stats/urls.py`.
2. **`stats/urls.py`** matches `standings/` and calls the `standings` function in `stats/views/standings.py`.
3. **The view** asks the brain for data:
   - `selected_season(request)` in `stats/services/seasons.py` works out which season to show (from `?season=…` in the address, or the current season);
   - `build_league_table(season)` in `stats/services/standings.py` gives that season's clubs in table order, each with its last five results.
4. **The view** hands that data to the template `stats/templates/stats/standings.html`.
5. **The template** turns the data into HTML (the table you see), using `base.html` for the menu and footer and `partials/team_logo.html` for each badge.
6. Django sends the finished page back to the phone.

Notice how **the view never does maths** and **the template never asks the database anything**. Each piece sticks to its one job.

## Models, services, views: the three most important layers

| Layer | Football comparison | Example |
|---|---|---|
| **Models** (`stats/models/`) | The club's records office: what's written down | "Match 12: Dynamos vs CAPS, 15 March, Finished" |
| **Services** (`stats/services/`) | The analyst: works things out from the records | "So Dynamos have 7 points and a goal difference of +2" |
| **Views** (`stats/views/`) | The match-day programme editor: picks what to show on each page | "The table page needs all clubs in order with their form" |

### Example: why the table maths moved out of the model

**Before:** the `Team` model had a method called `get_stats()` that looped over matches. Every time the standings page showed a team's form, it ran that loop again, with separate database questions for each match. The page needed about **105 database questions** for 18 clubs.

**After:** `stats/services/standings.py` has `build_league_table(season)`, which asks the database **three** questions (the season's clubs, its point deductions and its finished matches) and works out every club's numbers and form in one go. A test makes sure it stays at three, however many clubs there are.

## Words to know from this chapter

[Model](glossary.md#model) · [Service](glossary.md#service) · [View](glossary.md#view) · [Template](glossary.md#template) · [URL](glossary.md#url) · [Package](glossary.md#package) · [Migration](glossary.md#migration) · [Query](glossary.md#query)
