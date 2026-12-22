# Test 08 · Competitions and seasons

> **Explains how it works:** [learn 07](../learn/07-competitions-and-seasons.md)
> **Before you start:** the local site is running with your backup data ([test 01](01-run-the-project-on-your-computer.md)), and you're logged in at <http://127.0.0.1:8000/admin/>. On staging, use the staging address instead of `127.0.0.1:8000`.
> **Time:** about 30 minutes.

## A. The old data moved into PSL 2026

1. In the admin, open **Competitions**.
   ✅ **Pass:** three rows: *Premier Soccer League* (League), *Chibuku Cup* (Cup), *Munhumutapa Cup* (Cup).
2. Open **Seasons**.
   ✅ **Pass:** one season, **PSL 2026**, with "Is current" ticked and a start date of **6 March 2026** (the first match).
3. Open **PSL 2026**.
   ✅ **Pass:** "Clubs in this season" lists all **18** clubs. "League rules" shows 3 points for a win and 1 for a draw.
4. Open **Matches** and use the **Season** filter on the right.
   ✅ **Pass:** choosing PSL 2026 shows all **54** matches.
5. Open <http://127.0.0.1:8000/standings/>.
   ✅ **Pass:** the heading says **"Premier Soccer League 2026 Table"**, and the numbers are the same as before (see [test 03](03-league-table.md), part A).

## B. The season menu

1. Look under the top menu bar on any page.
   ✅ **Pass:** a **Season** dropdown showing "PSL 2026".
2. On a phone-sized window ([test 05](05-public-pages.md) explains how), check it again.
   ✅ **Pass:** the dropdown is visible and usable.

## C. Set up a practice season: PSL 2027

This rehearses what you'll do for real before kickoff.

1. **Seasons → Add season.** Competition: *Premier Soccer League*. Name: `2027`. Leave **Slug** empty. Start date: `26/02/2027`. Leave **Is current** unticked. Save and continue editing.
   ✅ **Pass:** the slug fills itself in as **`psl-2027`**.
2. In **Clubs in this season**, click **Add another club** and type a few letters to find a club. Add four clubs: Dynamos FC, Highlanders F.C., Caps United F.C. and Simba Bhora F.C. Set Simba Bhora's **Entry** to *Promoted into this season*. Save.
3. Open the season menu on the site and choose **PSL 2027**.
   ✅ **Pass:** the address ends with `?season=psl-2027`. The table lists exactly those four clubs on zero points. The Clubs menu lists only those four.
4. Click **Standings**, then **Home**, then a club in the Clubs menu.
   ✅ **Pass:** you stay in PSL 2027 the whole time (the address keeps `?season=psl-2027`).
5. Choose **PSL 2026** again.
   ✅ **Pass:** all 18 clubs and all the 2026 results are back. Nothing was lost.

## D. A match must use clubs from its season

1. **Matches → Add match.**
   ✅ **Pass:** **Season** is already set to PSL 2026 (the current season).
2. Change Season to **PSL 2027**. Pick Dynamos FC at home and **Bulawayo Chiefs** away (not in your 2027 list). Fill in a date, time and venue, and set status *Scheduled*. Save.
   ✅ **Pass:** a red message under Away team: *"Bulawayo Chiefs is not taking part in PSL 2027. Add the club to the season first."* Nothing is saved.
3. Change the away team to **Highlanders F.C.** and save.
   ✅ **Pass:** saved. Choose PSL 2027 on the site and the fixture appears under Upcoming Fixtures.

## E. Only one current season

1. Open **PSL 2027**, tick **Is current**, and save.
   ✅ **Pass:** a red message saying PSL 2026 is already the current season. Untick it there first.
2. Open PSL 2026, untick **Is current**, save. Then tick it on PSL 2027 and save.
3. Open <http://127.0.0.1:8000/> **without** `?season=` in the address.
   ✅ **Pass:** the site now opens on **PSL 2027**.
4. **Put it back:** untick PSL 2027 and tick PSL 2026 again.

## F. Point deductions

1. Open **PSL 2026**. In **Point deductions**, add: Team *Dynamos FC*, Points `3`, Reason `Practice deduction`, Date any day in 2026. Save.
2. Open the standings page (PSL 2026).
   ✅ **Pass:** Dynamos have **3 fewer points**, with a red **\*** next to them, and may have dropped places. Under the table: *"\* Points deducted: Dynamos FC: 3 points deducted on … Practice deduction"*.
   ✅ The home page's mini table and the Dynamos team page show the same lower points with a \*.
3. Try adding a deduction of `0` points.
   ✅ **Pass:** refused ("Ensure this value is greater than or equal to 1").
4. **Delete the practice deduction** (tick **Delete** on its row and save).
   ✅ **Pass:** Dynamos' points are back to normal.

## G. A cup has no league table

1. **Seasons → Add season.** Competition: *Chibuku Cup*. Name: `2027`. Start date any day. Save.
2. Choose **Chibuku 2027** in the season menu, then open Standings.
   ✅ **Pass:** *"Chibuku 2027 is a cup, so it has no league table."* The home page doesn't show a league table for it either.

## H. A club that wasn't in a season

1. Choose **PSL 2027** and type the address of **Bulawayo Chiefs'** team page with `?season=psl-2027` at the end (or open it from the 2026 menu, then change the season).
   ✅ **Pass:** the League Position card says *"Bulawayo Chiefs did not take part in PSL 2027."* No crash.

## I. A misspelt season in the address

Open <http://127.0.0.1:8000/standings/?season=psl-1999>.
✅ **Pass:** the page loads normally and shows the default season. There's no error page.

## J. Clean up

Delete the practice seasons **PSL 2027** and **Chibuku 2027** (first delete the practice match from part D, because a season with matches is protected from deletion).
✅ **Pass:** only PSL 2026 is left, and it's the current season.

---

**What a failure looks like:** a yellow Django error page, numbers that change when they shouldn't, or a season showing another season's matches. Screenshot it, note the address in the browser bar, and send it to Claude ([how to report a problem](README.md#how-to-report-a-problem)).
