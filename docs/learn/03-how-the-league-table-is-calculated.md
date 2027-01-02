# 03 · How the league table is calculated

> **Test guide:** [03 League table](../testing/03-league-table.md)
> **Code:** [`stats/services/standings.py`](../../stats/services/standings.py)

## The rules in plain English

For every **finished** match a club played **in the chosen season**:
- **Win** = 3 points, **draw** = 1 point, **loss** = 0 points. (The 3 and the 1 are settings on each season. See [chapter 07](07-competitions-and-seasons.md).)
- **Goals for (GF)** = goals the club scored. **Goals against (GA)** = goals it conceded.
- **Goal difference (GD)** = GF − GA.
- **Point deductions** by the league are subtracted from the points.

Scheduled and live matches don't count yet. Matches from other seasons, and cup matches, never count.

### Worked example

Dynamos play three finished matches in PSL 2026:

| Match | Score | Result for Dynamos | Points |
|---|---|---|---|
| Dynamos vs CAPS United | 2–1 | Win | 3 |
| Highlanders vs Dynamos | 1–1 | Draw | 1 |
| CAPS United vs Dynamos | 3–0 | Loss | 0 |

So Dynamos have: **P 3, W 1, D 1, L 1, GF 3, GA 5, GD −2, Pts 4**.

If the league then deducted 2 points, the table would show **Pts 2\***, with the reason in a note under the table.

That exact example is an automated test (`test_counts_home_and_away_results` in `stats/tests/test_standings.py`). If anyone ever breaks the maths, the test fails.

## How the code does it: `build_league_table(season)`

This one function is **the only place the table is calculated**. The home page, the standings page and the team page all call it, so they can never disagree.

It asks the database **three questions** (three [queries](glossary.md#query)), however many clubs there are:

1. **"Which clubs are in this season?"** Each club starts on a fresh row of zeros.
2. **"Any point deductions this season?"** Each one is added to its club's row, so the reason can be shown later.
3. **"Give me every result this season that counts, oldest first, with the scores."** That means finished matches, matches the league awarded, and abandoned matches whose score stands. Drafts are left out ([chapter 08](08-match-records.md)).

Then it does the counting in Python. For each match, the home club gets the result one way round and the away club the other:

```python
def result_letter(scored, conceded):
    if scored > conceded: return "W"
    if scored < conceded: return "L"
    return "D"
```

Each club's line is a `TableRow`, a small [dataclass](glossary.md#dataclass) holding played, wins, draws, losses, goals, points deducted, points, position and form.

Finally: points = wins × points for a win + draws × points for a draw − deductions.

### Sorting the table

`sort_table()` puts the rows in order:

1. Points (most first)
2. Goal difference
3. Goals scored
4. Name A–Z, ignoring capital letters, so fully tied clubs always appear in the same order

Then it numbers the positions 1, 2, 3…

Head-to-head, and choosing the tiebreaker order per season, arrive in step 5 of the [Development Guide](../DEVELOPMENT_GUIDE.md).

## Why the table is no longer stored

**Before (Phase 0):** the numbers were **stored** on each club (`points`, `played`…). That's called [denormalised data](glossary.md#denormalised-data). To keep them right, [signals](glossary.md#signal) refreshed them whenever a match changed, and there was a "recalculate" button as a safety net.

**The problem with seasons:** one set of numbers per club can only describe *one* season. Storing a copy for every club in every season, and keeping them all fresh, would add a lot of code that can go wrong.

**Now:** the table is worked out **live** every time a page needs it. For a full PSL season (18 clubs, 306 matches) that's three small database questions and a quick count, which is fast. And:
- it can **never go stale**, because nothing is stored to forget about;
- it's correct for **every** season, including ones from years ago;
- the "recalculate" button and the table signals are gone, because there's nothing left to recalculate.

### The bugs this design makes impossible

Phase 0 fixed three ways the stored table could go wrong:
1. A finished match changed back to *Scheduled* kept counting.
2. Correcting the wrong team left the result with the old team.
3. Every save recalculated everything twice.

With a live table, none of these can happen. The tests for 1 and 2 are still there (`TableFollowsMatchChangesTests`), so we'd know at once if anyone ever brought back a stored table that went stale.

## Form: the last five results

While counting the matches oldest first, each row keeps its **last five** results, like `["W", "D", "L", "L", "W"]`: **oldest on the left, newest on the right**. Because it happens in the same pass, form costs **no extra database questions**. (The very first version of the site asked about 105 questions for one standings page.)

## Your club's place in the table: the "window"

The team page shows a slice of 7 rows around the club. `table_window()` handles the edges:
- **10th place:** rows 7 to 13, with the club in the middle.
- **1st place:** rows 1 to 7.
- **18th place:** rows 12 to 18.
- **A club not in that season:** no rows, and a message saying "… did not take part in PSL 2026."

## Words to know from this chapter

[Query](glossary.md#query) · [Dataclass](glossary.md#dataclass) · [Denormalised data](glossary.md#denormalised-data) · [Signal](glossary.md#signal) · [Service](glossary.md#service)
