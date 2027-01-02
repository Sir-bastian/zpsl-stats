# Glossary

Every technical word used in the learning chapters, in plain English. Listed A to Z.

### 500 error
The code you get when the website crashes while building a page. The visitor sees "Server Error" instead of the page. We test pages so this doesn't happen.

### Automated test
A small program that checks one piece of the code works. For example: "if Dynamos beat CAPS 2–1, Dynamos get 3 points". It runs in seconds, as often as we like. See [chapter 06](06-automated-tests-and-ci.md).

### Branch
A separate copy of the code where one feature is built without disturbing the main copy (`main`), like a practice pitch next to the stadium.

### CI
Short for **Continuous Integration**: GitHub automatically runs the tests and checks on every push. You get a green tick (all good) or a red cross (something broke).

### Commit
One saved snapshot of the code, with a message describing what changed.

### Context processor
A function that gives *every* page some data automatically. Ours gives every page the chosen season, the season menu and the list of clubs in that season.

### CSS
The language that controls how a page *looks*: colours, sizes, spacing. Our CSS files are in `stats/static/stats/css/`.

### Data migration
A [migration](#migration) that changes the *data* rather than the table layout. For example, filling in the new `team` field on old match events.

### Database constraint
A rule the database itself enforces, whatever the code does. For example: "a club can only be listed once in a season" or "only one current season per competition". If anything tries to break the rule, the database refuses to save.

### Dataclass
A simple Python box for related values, with a name for each one. A `TableRow` is a dataclass holding one club's played, won, drawn, lost, goals and points.

### Debug mode
A setting that makes Django show detailed error pages. Great on your computer, dangerous on the live site (it reveals the inside of the code). Always off in production.

### Denormalised data
Storing a calculated answer so it doesn't have to be recalculated every time. For example, saving each club's points on the Team row. It can be faster, but it must be kept up to date, and it can go stale. Phase 0 stored the table like this; since seasons arrived, the table is calculated live instead (see [chapter 03](03-how-the-league-table-is-calculated.md)).

### Deploy
Putting a new version of the code onto the server so people can use it.

### Environment variable
A named setting that lives *outside* the code, on the computer running it. Examples: `SECRET_KEY`, `DATABASE_URL`. This keeps secrets out of files that go on GitHub.

### Factory
In tests: a helper that quickly creates test data, such as `make_team("Dynamos")`.

### Foreign key
A link from one record to another. For example, a Player has a foreign key to their Team, and a MatchEvent has one to its Match.

### gitignore
The `.gitignore` file: a list of files git must never upload, such as secrets, databases and editor settings.

### gitleaks
A program that scans code and git history for secrets (passwords, keys, tokens). It runs before every commit and on every push.

### HTTPS
The secure, encrypted version of web addresses (the padlock in the browser). Production forces every visitor onto HTTPS.

### Lazy
Not doing work until it's actually needed. The season menu is "lazy": the database is only asked for the list of seasons if the page really shows the menu (the admin pages never do).

### Management command
A command you run with `python manage.py <name>`. We added `recalculate_standings` and `ensure_superuser`.

### Draft
A match that is saved but not published. Fans can't see it and no table counts it.

### Match event
One thing that happened in a match: a goal, card, own goal, assist or substitution. See [chapter 04](04-how-match-scores-and-events-work.md).

### Migration
A numbered file in `stats/migrations/` that describes one change to the database layout (for example, "add a `team` column to match events"). Django applies them in order, so every copy of the database ends up the same shape.

### Model
A Python class describing one kind of record stored in the database: Team, Player, Match, MatchEvent. Each lives in its own file in `stats/models/`.

### Package
A folder of Python files that works like one module. `stats/models/` is a package: you can still write `from stats.models import Team`.

### Partial
A small reusable piece of a template, such as the club-badge snippet, included in many pages.

### Pre-commit hook
A check that runs automatically on your computer when you type `git commit`. If it finds a problem (such as a password), the commit is stopped.

### Pull request
A request on GitHub to merge a branch into `main`. It shows every change so it can be reviewed and tested first.

### Query
One question to the database, such as "give me all finished matches". Fewer queries means a faster page.

### Query budget
The maximum number of queries a page is allowed. Tests fail if a page goes over it.

### Query string
The part of a web address after the `?`, such as `?season=psl-2026`. It passes extra choices to the page. Because it's part of the address, a shared link opens exactly the same view for everyone.

### Secret key
Django's `SECRET_KEY`: a long random value used to sign login cookies. Anyone who knows it could fake an admin login, so it must stay secret.

### Service
A plain Python function that does football maths, such as the league table or top scorers. All services live in `stats/services/`.

### Signal
Django's "when this happens, also do that". We no longer use any: the table is calculated live, and scores are typed in.

### Slug
A short, web-address-friendly name: lowercase, with dashes instead of spaces. "PSL 2026" becomes `psl-2026`.

### Static files
Files that are sent to the browser as they are, such as CSS and club badges. In production they're collected into one folder (`collectstatic`) and given fingerprinted names like `base.1166e8212524.css`, so browsers always get the newest version.

### Template
An HTML layout with blanks (`{{ team.name }}`) that Django fills in to make a page.

### Trust level
How sure we are of a score: unverified, single source, multiple sources or official. The site works it out from the match's sources. See [chapter 08](08-match-records.md).

### Transaction
A group of database changes that succeed or fail **together**. If a change fails halfway, nothing is changed, so the data is never left half-updated.

### URL
A web address, like `/standings/`. `urls.py` decides which view handles each one.

### Validation
Checking data *before* saving it, and showing a clear message if it's wrong. For example, "This team is not playing in this match."

### View
A Python function that handles one page: it gathers data and chooses a template. Views live in `stats/views/`.
