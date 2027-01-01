# Test 03 · League table

> **Explains how it works:** [learn 03](../learn/03-how-the-league-table-is-calculated.md)
> **Before you start:** the local site is running with your backup data ([test 01](01-run-the-project-on-your-computer.md)), and you're logged in at <http://127.0.0.1:8000/admin/>.

## A. The table matches the old site

Open <http://127.0.0.1:8000/standings/>.

✅ **Pass:** the numbers are the same as before this change. With the backup data the top three are:

| # | Club | P | W | D | L | GD | Pts | Form |
|---|---|---|---|---|---|---|---|---|
| 1 | Dynamos FC | 3 | 2 | 1 | 0 | +2 | 7 | D W W |
| 2 | Highlanders F.C. | 5 | 0 | 5 | 0 | 0 | 5 | D D D D D |
| 3 | Hardrock FC | 2 | 1 | 1 | 0 | +3 | 4 | D W |

Clubs tied on *everything* (points, GD and goals scored) are listed A to Z, ignoring capital letters. For example, **Agama F.C** comes before **Caps United F.C.**

## B. Home page and standings page agree

Open the home page. ✅ **Pass:** the five clubs in "PSL 2026 Snapshot" are the top five of the full table, in the same order, with the same points.

## C. Un-finishing a match updates the table (bug fix)

1. Note Dynamos' **P** and **Pts** on the standings page.
2. In the admin, open one of Dynamos' finished matches and change **Match status** to *Scheduled*. Save.
3. Reload the standings page. ✅ **Pass:** Dynamos' P went down by 1 and their points changed to match.
4. Change it back to *Finished* and save. ✅ **Pass:** the numbers return to what they were.

## D. Correcting the wrong team updates the old team (bug fix)

1. Pick a finished match. Note the away team's **P** (say it's Herentals with P 2).
2. Change the away team to a club that isn't playing that day. Save.
3. ✅ **Pass:** Herentals' P goes down by 1, and the new club's P goes up by 1.
4. Change it back.

## E. Adding a goal changes the table straight away

1. Pick a finished match that ended in a draw. Note both clubs' points.
2. In the admin, add a goal for the home team on that match (leave the player empty, pick the team). Save.
3. Reload the standings page. ✅ **Pass:** the home team gained 2 points (draw → win) and the away team lost 1 (draw → loss). There is no "recalculate" button any more, and none is needed: the table is calculated fresh every time.
4. Delete the goal you added. ✅ **Pass:** the numbers go back.

## F. Form guide

✅ **Pass:** each club shows at most 5 coloured boxes: green **W**, grey **D**, red **L**. The **newest** result is on the **right**.

## G. Point deductions and seasons

Point deductions, and each season having its own table, are tested in [test 08](08-competitions-and-seasons.md) (parts C and F).
