# 03 · How the league table is calculated

> **Test guide:** [03 League table](../testing/03-league-table.md)
> **Code:** [`stats/services/standings.py`](../../stats/services/standings.py) · [`stats/signals.py`](../../stats/signals.py)

## The rules in plain English

For every **finished** match a club played:
- **Win** = 3 points, **draw** = 1 point, **loss** = 0 points.
- **Goals for (GF)** = goals the club scored. **Goals against (GA)** = goals it conceded.
- **Goal difference (GD)** = GF − GA.

Scheduled and live matches don't count yet.

### Worked example

Dynamos play three finished matches:

| Match | Score | Result for Dynamos | Points |
|---|---|---|---|
| Dynamos vs CAPS United | 2–1 | Win | 3 |
| Highlanders vs Dynamos | 1–1 | Draw | 1 |
| CAPS United vs Dynamos | 3–0 | Loss | 0 |

So Dynamos have: **P 3, W 1, D 1, L 1, GF 3, GA 5, GD −2, Pts 4**.

That exact example is an automated test (`test_counts_home_and_away_results` in `stats/tests/test_standings.py`). If anyone ever breaks the maths, the test fails.

## How the code does it

### Step 1: count one club's record

`calculate_team_record(team_id)` asks the database **one question**: "give me the home team and the score of every finished match this club played in". Then it walks through the answers. For each match it asks "were we home or away?", adds the goals the right way round, and counts W/D/L.

The counting uses a small helper:

```python
def result_letter(scored, conceded):
    if scored > conceded: return "W"
    if scored < conceded: return "L"
    return "D"
```

### Step 2: store the numbers on the Team row

Counting every match every time someone opens the table would be slow. So the numbers are **stored** on each Team (`points`, `played`, `wins`…). The table page just reads them. `recalculate_team_standings()` refreshes those stored numbers.

### Step 3: sort the table

`get_league_table()` is the **only** place the table order is defined:

1. Points (most first)
2. Goal difference
3. Goals scored
4. Name A–Z (so fully tied clubs always appear in the same order)

Head-to-head and per-season tiebreakers arrive in Phase 1, once you've confirmed the official order.

**Bug fixed:** the home page used to sort the table its own way, in Python, by points and GD only, *and* included teams not in the Premier League. Now the home page, standings page and team page all use `get_league_table()`, so they can never disagree.

## Keeping the stored numbers correct: signals

Stored numbers have one danger: **going stale**. That means the numbers stay old after a match changes. A **signal** is Django's way of saying "whenever *this* happens, also do *that*". In `stats/signals.py`:

| When this happens… | …we refresh the table rows of |
|---|---|
| A match is saved (any status) | Both clubs in the match, **plus** any clubs that were in it *before* the edit |
| A match is deleted | Both clubs |
| A goal (or any event) is added, changed or deleted | The match score is recounted, then both clubs |

**Bugs fixed:**
1. **Un-finishing a match.** If a match was marked *Finished* by mistake and changed back to *Scheduled*, the table kept counting it, because the old code only refreshed when the status *was* Finished. Now every save refreshes.
2. **Correcting the wrong team.** If you picked Highlanders by mistake and changed it to CAPS, Highlanders kept the result. Now the code remembers which clubs were in the match *before* the edit (`remember_previous_teams`) and refreshes them too.
3. **Doing the work twice.** There were two separate "match saved" signals (one hidden in `services.py`), so every save recalculated everything twice. Now there's one.

**Safety net:** the admin action "Recalculate the selected teams' table numbers" and the command `python manage.py recalculate_standings` recount everything from scratch. `build.sh` runs the command on every deploy.

## Form: the last five results

`attach_recent_form()` gives each club a list like `["W", "D", "L", "L", "W"]`, **oldest on the left, newest on the right**.

**Bug fixed (speed):** the old code worked out form separately for each club and loaded both teams for every match one at a time. That added up to about **105 database questions** for one standings page. The new code asks **once** for all finished matches, newest first, and hands each club its first five. A test checks it uses exactly one query.

## Your club's place in the table: the "window"

The team page shows a slice of 7 rows around the club. `table_window()` handles the edges:
- **10th place:** rows 7 to 13, with the club in the middle.
- **1st place:** rows 1 to 7.
- **18th place:** rows 12 to 18.
- **A club not in the league:** no rows, and a message saying so.

## Words to know from this chapter

[Signal](glossary.md#signal) · [Query](glossary.md#query) · [Denormalised data](glossary.md#denormalised-data) · [Transaction](glossary.md#transaction) · [Management command](glossary.md#management-command)
