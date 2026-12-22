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
python manage.py recalculate_standings                # fill missing event teams + recount table
pre-commit run --all-files                            # secret scan + file checks
python scripts/build_pdf.py docs/DEVELOPMENT_GUIDE.md # rebuild the guide PDF
# production check (throwaway values):
DJANGO_SETTINGS_MODULE=zpsl.settings.production SECRET_KEY=$(python -c "import secrets;print(secrets.token_urlsafe(64))") DATABASE_URL=sqlite:///tmp.sqlite3 python manage.py check --deploy
```

## 7. Domain rules (the source of truth for business logic)

### Seasons and teams
- The site holds **many seasons**: past ones (2026 first, then earlier years), the current one and future ones. A **season switcher** changes all site data to the chosen season, and every page and query is season-scoped.
- Which teams are in which season is recorded per season, including **promotion and relegation** and **point deductions** (with a reason and date). Don't use a global `is_in_premier_league` flag.
- Design so other competitions (cups, Division One, women's league) can be added later without rework. Raise the "Competition model now or later?" question with the user during Phase 1.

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
- **One standings engine** (a pure function in the services layer) produces the table everywhere: home page, standings page, team page and API. It must apply deductions and awarded results, and have thorough tests.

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

- **Layout:** `stats/models/` (one file per model), `stats/services/` (all football logic: `standings.py`, `scoring.py`, `leaderboards.py`), `stats/views/` (one file per page area), `stats/admin/` (one file per model), `stats/templates/stats/partials/` (reusable template pieces), `stats/templatetags/stats_extras.py`, `stats/management/commands/`, `stats/tests/` (with `factories.py`). New code follows the same pattern: a new model, service or view gets its own file.
- **Business logic lives in `stats/services/`** as plain, testable functions. Views gather data; templates only display it. Signals (`stats/signals.py`) are thin and call services. Use `Match.objects.finished()/scheduled()/involving()/with_teams()` instead of raw filters.
- Use model `TextChoices` constants (`Match.Status.FINISHED`), never raw strings like `'FINISHED'`. (The Match field is still named `match_status`; Phase 1 may rename it.)
- Signal handlers must skip `raw=True` (fixture loading). After `loaddata`, run `recalculate_standings`.
- Badges go through the `logo_url` filter (`partials/team_logo.html`), which never crashes on a missing file. Never build static paths by string concatenation in templates.
- Wrap multi-step writes (such as recomputing after a result) in a database transaction (`transaction.atomic`).
- **Watch query counts:** use `select_related`/`prefetch_related`, annotate in the database, and never run queries inside template loops. Pages must stay fast on mobile data, so keep them light.
- Validation belongs in model `clean()` or forms, not only in the admin (for example: a team can't play itself, players must belong to one of the two match teams, minutes must be in range).
- Every bug fix comes with a test that would have caught it. The standings engine and the score checks need edge-case tests (ties, head-to-head, deductions, walkovers, abandoned matches).
- No placeholder or fake data in public templates (the fake live-scores bar is removed). Unknown data shows an honest "not yet confirmed".
- Run `python manage.py test` and `makemigrations --check` before saying work is done.

## 10. Current state (as of 21 Dec 2026, after the Phase 0 restructure on `chore/code-structure`)

**Done (on branch `chore/code-structure`, pushed, NOT yet merged to `main`; the live site still runs the old code):**
- Code split into packages (settings, models, services, views, admin, partials); 58 automated tests; GitHub Actions CI (tests, migration check, `check --deploy`, gitleaks history scan).
- Secrets come from env vars; production refuses a missing or weak `SECRET_KEY` or a missing `DATABASE_URL`; HTTPS, secure cookies and HSTS are on; WhiteNoise uses a hashed manifest.
- `createsuperuser.py` replaced by `manage.py ensure_superuser` (env vars); `.gitignore` hardened; `zpsl_backup.json` and `.vscode/` untracked (the backup is now UTF-8 locally); `requirements.txt` is UTF-8.
- Bugs fixed (each with a test):
  - stale standings on status or team change;
  - duplicate receivers;
  - clean-sheet double join;
  - transfers rewriting history (`MatchEvent.team` added, migrations 0016/0017);
  - match page 500 on a null player;
  - admin add-team 500;
  - no validation (team vs itself: `clean()` plus a DB constraint; event team; minutes 1–130);
  - table order unified (points, GD, GF, name);
  - query counts (home 25→7, standings 105→3);
  - all template bugs (base.css path, icons, invisible headings, blank times, team grid, social URLs, fake ticker, dead links);
  - a missing badge file crashing pages in production.

**Waiting on the user before merging:**
- Reset the admin password ([docs/operations/reset-admin-password.md](docs/operations/reset-admin-password.md)).
- Set `SECRET_KEY`, `ALLOWED_HOSTS` and the build command `./build.sh` on Render ([docs/operations/render-production-setup.md](docs/operations/render-production-setup.md)).
- Enable GitHub push protection.
- Set up staging.

**Still open from Phase 0:** staging service (user, on Render).

**Known data issues:** in the backup, the `logo` values for Hardrock (`hardrock-fc_ixxnmIA.png`) and CAPS United (`CAPS_United_logo.png`) don't match the files; they show a placeholder until fixed in the admin.

**Still by design until Phase 1:** the score is counted from goal events (a FINISHED match with no events shows 0-0); the `is_in_premier_league` flag stands in for seasons; assists are a separate `ASSIST` event type; clean sheets go to every keeper at the club.

## 11. Open questions (ask the user when they become relevant)

- Exact tiebreaker order (the user is researching it).
- A Competition model now or later (Phase 1).
- Volunteer roles and approval rules: who can edit what, and whether published data can be corrected (Phase 4).
- Final frontend stack (start of Phase 3).
- Which sports data sites are usable for 2026 scraping (Claude researches, the user decides).
- Site name and domain (`.co.zw`) before launch.
