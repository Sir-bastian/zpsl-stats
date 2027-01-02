# 06 · Automated tests and CI

> **Test guide:** [07 CI on GitHub](../testing/07-ci-on-github.md)
> **Code:** [`stats/tests/`](../../stats/tests/) · [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)

## What an automated test is

An automated test is a tiny program that sets up a situation, does something, and checks the result. It's like a referee's checklist that runs in seconds:

```python
def test_finished_match_needs_a_score(self):
    self.assertRefused(self.match(match_status=Status.FINISHED), "__all__", "Type the full-time score")
```

If someone later breaks this rule, this test fails and tells us exactly what's wrong, **before** fans ever see it.

## The tests we have (127 at the time of writing)

| File | What it checks |
|---|---|
| `test_standings.py` | Points and goal-difference maths; points settings per season; table order; seasons and cups kept apart; point deductions; the table following matches that change status, change teams or get deleted; form; the table window |
| `test_seasons.py` | Season rules (dates, one current season, no duplicates); clubs must be in the match's season; deduction rules; which season a page shows; the move of the old data into PSL 2026 |
| `test_match_records.py` | Typed scores, every match status, duplicates, drafts, sources, the admin form, and the move of the old matches |
| `test_scoring.py` | Goals checked against the typed score; who gets each goal; transfers don't rewrite history; validation messages; a team can't play itself |
| `test_leaderboards.py` | Top scorers, assists, clean sheets (no more ×3!) and squad goal counts, each counted for one season |
| `test_pages.py` | Every page loads; no fake content; the unofficial notice; badges; the match page doesn't crash; the season switcher (choosing a season, links keeping it, unknown seasons, cups, deduction notes, an empty site); **query budgets** (pages stay fast) |
| `test_admin.py` | Admin pages load; adding a team works (it used to crash); adding a goal with an unknown scorer |
| `test_setup.py` | Production refuses to start without a secret key or database; the admin account command |
| `factories.py` | Not tests: helpers that quickly create clubs, players, matches and goals for the tests |

**Every bug fixed in this change has a test** that would have caught it. If the bug ever comes back, the test goes red.

### Query budgets: a test for speed

`QueryBudgetTests` counts how many database questions each page asks. The standings page must use **6 or fewer** (it used 105 before). Every page pays a small fixed cost for seasons (choosing the season, the season menu, the clubs menu), but the number never grows with the number of clubs. If someone adds code that asks one question per club, the test fails. That keeps the site fast on mobile data.

## Running the tests on your computer

```bash
source .venv/bin/activate
python manage.py test stats
```

You'll see a dot for each passing test and **`OK`** at the end. A failure prints `FAIL:` with the test's name and what went wrong.

## CI: the robot on GitHub

**CI (Continuous Integration)** means GitHub runs the checks for us on **every push** and every pull request, on a clean computer. That way it never matters whether someone forgot to run the tests locally. The recipe is `.github/workflows/ci.yml`, with two jobs:

**Job 1: Tests and Django checks**
1. Install the packages.
2. `manage.py check`: Django's own health check.
3. `makemigrations --check`: no database change was forgotten.
4. `manage.py test stats`: all automated tests, **twice**. Once on SQLite, the small database on your computer, and once on PostgreSQL, the kind the live site uses. The two behave slightly differently, so a fault could hide in one of them.
5. Load the **production settings** with a throwaway key and run Django's deployment checklist (`check --deploy`) plus `collectstatic`. This catches security mistakes and broken static files before Render does.

**Job 2: Secret scan**
- gitleaks scans the **whole history** for passwords, keys and tokens, using our rules in `.gitleaks.toml`.

On GitHub, each commit and pull request gets a **green tick ✅** (all passed) or a **red cross ❌** (something failed; click it to see what). **Rule: nothing is merged with a red cross.**

## Words to know from this chapter

[Automated test](glossary.md#automated-test) · [CI](glossary.md#ci) · [Factory](glossary.md#factory) · [Query budget](glossary.md#query-budget) · [Pull request](glossary.md#pull-request)
