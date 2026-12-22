# CLAUDE.md: ZPSL Stats Hub

These are instructions for Claude when working in this repo. Read this file in full before starting any task.
The human-facing version of the plan is [docs/DEVELOPMENT_GUIDE.md](docs/DEVELOPMENT_GUIDE.md). Keep the two files consistent: if one changes, update the other. **Whenever `docs/DEVELOPMENT_GUIDE.md` changes, rebuild its PDF** with `python scripts/build_pdf.py docs/DEVELOPMENT_GUIDE.md` and commit both.

## 1. What this is

**ZPSL Stats Hub** is an independent website and archive for the Zimbabwe Premier Soccer League. It records fixtures, results, full match events, lineups, tables and player stats, for the current season and every past season, so fans have one trustworthy place to check the facts (and settle arguments).

- **Primary user: fans on their phones**, many on cheap Android devices and expensive mobile data. Everyone else (journalists, analysts, clubs, sponsors) comes second.
- **The first 30 seconds:** the home page immediately shows the hottest result or fixture from the latest or next matchday, the latest matchweek, and the table.
- **The product's value is trust:** correct numbers, a stated source and verification label on every match, and honest marking of data that is still missing.
- **Unofficial:** the site must say clearly that it is an independent stats site, *not affiliated with the PSL, ZIFA, Castle Lager or any club*. Team badges and names are used for informational purposes only. Never style pages to look like official league or club channels.

## 2. Hard deadline and priorities

- **The 2027 season kicks off on the weekend of 26–28 February 2027.** From matchday 1 the site must reliably record every matchday and matchweek.
- **Feature freeze: 19 February 2027.** After that, only testing, fixes and a rehearsed matchday on staging.
- **Priority order when trading off:** correct numbers > full 2026 data > player stats pages > player bio pages > public API > visual polish > live scores.
- Before starting any work, check whether it fits the current phase (section 8). If it doesn't, say so and add it to the ideas list in the Development Guide instead of building it.

## 3. Roles and working agreement

- **Claude writes all the code.** The user is the **architect** (makes product and design decisions) and the **tester** (checks features on staging using the test guides).
- The user is learning. Explain the reasoning behind technical choices, be direct about problems, and **ask instead of assuming on any business rule**. When clarifying with the user, ask one question at a time.
- The user puts in 5+ hours a day until kickoff.

## 4. Learning docs and test guides (mandatory on every change)

Every code change must ship with its documentation in the same branch. A feature is not done without it.

- **`docs/learn/`**: explanation chapters, numbered in build order (`01-...md`, `02-...md`). Each covers **what** the code does, **why** it's written that way, and **how** it works.
  - Write in plain English a grade 7 student could follow. Explain every technical word the first time it appears, and use concrete ZPSL examples (for instance: "Dynamos and Highlanders are both on 40 points…").
  - Update an existing chapter when changing code it describes. Don't let chapters go stale.
- **`docs/learn/glossary.md`**: every technical term in basic English. Link terms from chapters to their glossary entry.
- **`docs/testing/`**: one **separate** test guide per feature, giving exact steps for the user to click or run, the expected result, and what a failure looks like. Chapters and test guides link to each other.
- **`docs/operations/`**: how to run the live site (password reset, Render setup, GitHub security). Update it when deployment or settings change.
- **User rule: different scope and purpose means different files.** Don't mix explanation, testing, planning and reference material in one file.

## 5. Git and deployment workflow

- **One branch per feature**, named `feature/<short-name>`, `fix/<short-name>` or `docs/<short-name>`. Never commit directly to `main`.
- Flow: branch → code + automated tests + learning chapter + test guide → push → CI passes → deploy to **staging** → user tests with the test guide → user approves → merge to `main` → production deploys → quick live check.
- **Never edit production directly** (no GitHub web-editor commits to `main`, no hand edits to the production database).
- Commit or push only when the user asks. Keep commits focused, with descriptive messages ("Update admin.py" is not acceptable).
- **Never commit secrets:** passwords, `SECRET_KEY`, database URLs, `.env`. Configuration comes from environment variables, and `.env.example` documents them.
- **Secret scanning:** a pre-commit hook (gitleaks, rules in `.gitleaks.toml`) blocks commits containing secrets, and CI scans the full history. Never bypass it with `--no-verify`. If a real secret is ever committed, change it first, then add its fingerprint to `.gitleaksignore`.
- Save text files as **UTF-8 with LF line endings**.

**Environments:**

| Environment | Where | Database | Purpose |
|---|---|---|---|
| Local | User's WSL machine | SQLite or a Neon dev branch | Development |
| Staging | Render free tier (sleeps when idle, which is fine) | Neon **staging** branch | User testing before release |
| Production | Render $7/mo always-on plan, `.co.zw` domain, optional Cloudflare free plan | Neon main | Live site |

Budget is about $10–15 a month in total. Don't propose paid services beyond that without asking.

## 6. Tech stack and commands

- **Backend:** Django 6.0.2, Python. One app (`stats`) for now; split it only when there's a clear reason.
- **Database:** PostgreSQL on Neon (production), through `dj-database-url`. Production **refuses to start** without `DATABASE_URL` or a strong `SECRET_KEY`; never fall back to SQLite there.
- **Settings:** `zpsl/settings/{base,development,production}.py`. `manage.py` defaults to development (reads `.env`); `wsgi.py`/`asgi.py` default to production. Render builds with `build.sh`.
- **Frontend at launch:** server-rendered Django templates, Bootstrap 5, and HTMX for partial page updates (season switcher, tabs). The user will **revisit the frontend stack when Phase 3 begins**; Next.js is the leading candidate for after launch. Keep stats logic out of views and templates so any frontend can reuse it.
- **Serving:** Gunicorn and WhiteNoise on Render.

```bash
python3 -m venv .venv && source .venv/bin/activate   # .venv is gitignored
pip install -r requirements-dev.txt                   # app + dev tools (pre-commit, PDF build)
./scripts/install_gitleaks.sh && pre-commit install   # secret-scan hook
python manage.py migrate
python manage.py runserver
python manage.py test stats                           # run the automated tests
python manage.py makemigrations --check --dry-run     # make sure no migration is missing
python manage.py recalculate_standings                # fill missing event teams after loading an old backup
pre-commit run --all-files                            # secret scan + file checks
python scripts/build_pdf.py docs/DEVELOPMENT_GUIDE.md # rebuild the guide PDF
# production check (throwaway values):
DJANGO_SETTINGS_MODULE=zpsl.settings.production SECRET_KEY=$(python -c "import secrets;print(secrets.token_urlsafe(64))") DATABASE_URL=sqlite:///tmp.sqlite3 python manage.py check --deploy
```

## 7. Domain rules (the source of truth for business logic)

### Seasons and teams
- The site holds **many seasons**: past ones (2026 first, then earlier years), the current one and future ones. A **season switcher** changes all site data to the chosen season, and every page and query is season-scoped.
- Which teams are in which season is recorded per season, including **promotion and relegation** and **point deductions** (with a reason and date). Don't use a global `is_in_premier_league` flag.
- **Competitions (decided 22 Dec 2026):** a `Competition` (league or cup) has many seasons; every season belongs to exactly one competition ("PSL 2027" and "Chibuku Cup 2027" are separate seasons), so cup matches can never reach a league table. Tracked now: the Premier Soccer League, the **Chibuku Cup** and the **Munhumutapa Cup**. Division One and the women's league can be added later as data.
- **Full cup support is built in Phase 1** (user: "get it right the first time"): stages (groups, named rounds), one- or two-legged ties, extra time and penalty shootouts stored separately from the 90-minute score, and per-season/per-stage rules (extra time, penalties, away goals). The cup formats are **unknown and being researched by the user**, so every format rule must be a setting, never hardcoded. Shootout goals never count as goals; extra-time goals do. Player stats split by competition.
- The site opens on the current season of the main competition (lowest `display_order`). Each competition has at most one current season (DB constraint).

### Matches
- Each match belongs to a season and a **matchweek (round)**, and has one **kickoff** date-time (Africa/Harare), a venue and referees.
- Statuses: `SCHEDULED`, `LIVE`, `FINISHED`, `POSTPONED`, `ABANDONED`, `CANCELLED`, `AWARDED` (walkover or awarded result). A postponed match keeps its original matchweek when rescheduled. Record things as they happen in real life.
- **The official score is entered directly by an admin and is authoritative.** Events are optional extra detail.
- **Checking events against the score:** fewer recorded goals than the score is allowed, and the match is flagged incomplete ("2 of 3 scorers known"). More recorded goals than the score, or goals credited to the wrong side, is a validation error and must be fixed before saving.
- Each match stores a **source** (for example the Facebook post URL), a **verification level** (`unverified`, `single source`, `multiple sources`, `official`), who entered it, and whether it is draft or published.
- **Results go public the moment the admin publishes them.** The goal is a result live within minutes of full time. All matches in a matchday usually kick off at the same time, so entry must be quick for a whole matchweek at once.

### Match events and lineups
- **Full match events are the core data:** referee and officials, lineups (starters, substitutes, shirt numbers), goals with minute and added time, own goals, penalties scored or missed, yellow, second-yellow and red cards, and substitutions. Offsides etc. come much later.
- **Entering events is optional; the data itself is not.** A match can be saved without events, but every gap goes onto the **missing-data list** that the user and later volunteers work through. Never hide gaps silently; show completeness publicly.
- **An assist is a nullable field on the goal event**, never a separate event. Own goals have no assist.
- **Every lineup entry and event stores the club the player represented in that match.** Never work out historical facts from `player.team` (the player's *current* club), or transfers will rewrite history.
- Clean sheets go to the goalkeeper(s) who actually played, based on lineups and substitutions, not to every keeper on the squad.

### Players and transfers
- Players move clubs mid-season. Their stats must show splits per club (the UI idea is a split crest). Record player registrations per club and season from Phase 1; the transfer history screens may slip past launch.

### League table
- Order: **points, then goal difference, head-to-head, goals scored.** The exact order is still being researched by the user, so make it **configurable per season** and never hardcode it in several places.
- **One standings engine** (`build_league_table(season)` in `stats/services/standings.py`, calculated live and never stored) produces the table everywhere: home page, standings page, team page and API. It must apply deductions and awarded results, and have thorough tests.

## 8. Launch plan (approved 21 Dec 2026)

| Phase | Dates | Scope |
|---|---|---|
| 0. Foundation & safety | 21–24 Dec | Change the admin password and secret key; settings from env vars; fix the UTF-16 files; tests and CI (GitHub Actions); staging site; docs skeletons; README; fix the crash bugs |
| 1. Data model rebuild | 26 Dec – 6 Jan | Season, season teams with deductions, matchweek, venue, referee, new Match fields and statuses, player registrations, lineups, full events. Migrate the existing 54 matches into 2026 as *unverified*. Standings engine with tiebreakers and tests |
| 2. Data entry tools | 7–20 Jan | Phone-friendly matchweek score entry; event and lineup entry; missing-data list; CSV import command (with row-by-row validation); load the 2027 teams and fixtures (already published) |
| 3. Fan pages | 21 Jan – 6 Feb | (Revisit the frontend stack first.) Season switcher, matchday home, results and fixtures by matchweek, match, team and standings pages, stat leaders, player stats and bio pages. Remove all placeholder content |
| 4. Volunteers & launch prep | 7–18 Feb | Volunteer accounts and roles; submissions go to an admin approval queue fed by the missing-data list; 404/500 pages; basic SEO; domain; Cloudflare |
| Freeze | 19–25 Feb | No new features. Rehearse a matchday, fix bugs, check backups |
| Kickoff | 26–28 Feb | Record matchday 1 |

- **Can slip past launch:** transfer history screens, coaches and technical staff.
- **Later:** seasons before 2026, public API, frontend migration (likely Next.js), open fan crowdsourcing, analysis and per-90 pages, live scores.
- **2026 data:** manual entry plus light scraping, all through the CSV import. Target: at least half entered by February, then keep going until the season is complete. Research a site's terms of use before scraping it. **Facebook cannot be scraped** (it needs a login and the terms forbid it).

## 9. Code rules

- **Layout:** `stats/models/` (one file per model), `stats/services/` (all football logic: `seasons.py`, `standings.py`, `scoring.py`, `leaderboards.py`), `stats/views/` (one file per page area), `stats/admin/` (one file per model), `stats/templates/stats/partials/` (reusable template pieces), `stats/templatetags/stats_extras.py`, `stats/management/commands/`, `stats/tests/` (with `factories.py`). New code follows the same pattern: a new model, service or view gets its own file.
- **Business logic lives in `stats/services/`** as plain, testable functions. Views gather data; templates only display it. Signals (`stats/signals.py`) are thin and call services. Use `Match.objects.in_season()/finished()/scheduled()/involving()/with_teams()` instead of raw filters.
- **Every public view is season-scoped:** get the season with `selected_season(request)` (or `use_season(request, obj.season)` on a detail page), pass it to services, and append `{{ season_query }}` to internal links so the chosen season stays chosen. Services that count things take a `season` argument.
- Use model `TextChoices` constants (`Match.Status.FINISHED`), never raw strings like `'FINISHED'`. (The Match field is still named `match_status`; Phase 1 may rename it.)
- Signal handlers must skip `raw=True` (fixture loading). After `loaddata`, run `recalculate_standings`. A backup file only loads into the code version it was made with (`zpsl_backup_old_format.json` needs pre-season code; the local `zpsl_backup.json` is the new format).
- **Migrations that change live data:** add the schema as nullable, fill it in a separate data migration (which does nothing on an empty database), then tighten it in a third. Test against a copy of the backup data, and point the user to [docs/operations/deploying-database-changes.md](docs/operations/deploying-database-changes.md) (Neon backup branch before merging).
- Badges go through the `logo_url` filter (`partials/team_logo.html`), which never crashes on a missing file. Never build static paths by string concatenation in templates.
- Wrap multi-step writes (such as recomputing after a result) in a database transaction (`transaction.atomic`).
- **Watch query counts:** use `select_related`/`prefetch_related`, annotate in the database, and never run queries inside template loops. Pages must stay fast on mobile data, so keep them light.
- Validation belongs in model `clean()` or forms, not only in the admin (for example: a team can't play itself, players must belong to one of the two match teams, minutes must be in range).
- Every bug fix comes with a test that would have caught it. The standings engine and the score checks need edge-case tests (ties, head-to-head, deductions, walkovers, abandoned matches).
- No placeholder or fake data in public templates (the fake live-scores bar is removed). Unknown data shows an honest "not yet confirmed".
- Run `python manage.py test` and `makemigrations --check` before saying work is done.

## 10. Current state (as of 22 Dec 2026)

**Phase 0 is merged** into `main` (pull request #1, 22 Dec 2026) and live on Render. The user has reset the admin password, set the Render variables and build command, enabled push protection and set up **staging** (a free Render service on a Neon `staging` branch).

Phase 0 delivered: code split into packages; GitHub Actions CI (tests, migration check, `check --deploy`, gitleaks history scan); secrets from env vars with production refusing weak settings; `ensure_superuser`; a hardened `.gitignore`; and a list of bug fixes, each with a test (stale standings, duplicate receivers, clean-sheet double join, transfers rewriting history via `MatchEvent.team`, null-player 500, admin add-team 500, validation, one table order, query counts, template bugs, missing badge crash).

**Phase 1 started early (22 Dec).** Five branches, each tested on staging before the next merges:
1. `feature/competitions-seasons` (**built, waiting for the user to test it on staging**): `Competition`, `Season` (points per win/draw, one current season per competition), `SeasonTeam` (entry and outcome labels for promotion and relegation), `PointDeduction`; `Match.season` (required); migrations 0018–0020 move the existing 18 clubs and 54 matches into PSL 2026 and create the two cups; `is_in_premier_league` and the stored table numbers on `Team` are removed; the table is calculated live per season with deductions and notes; a season switcher (`?season=<slug>`); season-scoped leaderboards, menus and pages. 96 tests. Verified on a copy of the backup: identical numbers for every club.
2. `feature/match-rebuild`: matchweeks, cup stages and ties (legs, extra time, shootouts), venues, referees, the new statuses, the official score, source, verification and draft/published.
3. `feature/player-registrations`.
4. `feature/lineups-events`: lineups, full events, the assist on the goal, score checks, completeness.
5. `feature/standings-engine`: configurable tiebreakers (head-to-head), awarded results, clean sheets from lineups.

**Known limitations until later Phase 1 branches:** the score is counted from goal events (a FINISHED match with no events shows 0-0); assists are a separate `ASSIST` event type; clean sheets go to every keeper at the club; a team page's squad is the club's *current* players, even for an old season; a cup season shows no table or rounds yet.

**Local data:** `zpsl_backup.json` (gitignored) is in the new format and loads with `loaddata`; `zpsl_backup_old_format.json` is the original. In the local backup the Hardrock and CAPS United `logo` values don't match the files (placeholders locally); the live site's badges are correct.

## 11. Open questions (ask the user when they become relevant)

- Exact tiebreaker order (the user is researching it).
- The Chibuku Cup and Munhumutapa Cup formats (number of teams, groups or straight knockout, legs, extra time, penalties): the user is researching; they are settings, filled in when known.
- Business rules for the match-rebuild branch (ask before building it, one at a time).
- Volunteer roles and approval rules: who can edit what, and whether published data can be corrected (Phase 4).
- Final frontend stack (start of Phase 3).
- Which sports data sites are usable for 2026 scraping (Claude researches, the user decides).
- Site name and domain (`.co.zw`) before launch.
