# Test 05 · Public pages

> **Explains how it works:** [learn 05](../learn/05-how-pages-are-built.md)
> **Before you start:** the local site is running with your backup data.
> **Do it twice:** once on a desktop-sized window, and once in phone view. In Chrome, press **F12** then **Ctrl+Shift+M** and pick a phone such as "Galaxy S8".

## A. Every page: shared parts

On each page below, check:
- ✅ There is **no "LIVE SCORES" bar** at the top.
- ✅ The **Clubs** menu (desktop) or the **☰ menu** (phone) lists real clubs, and each one opens that club's page.
- ✅ **Icons show** (calendar, clock, pin). Before this change they were invisible.
- ✅ The footer has the **"independent, unofficial statistics website…"** notice, and there's no newsletter box, sponsor images or dead social icons.

## B. Home page `/`

- ✅ **Latest Results** cards are clickable and open the match page.
- ✅ **Upcoming Fixtures** show a **time** (e.g. 15:00), not a blank.
- ✅ **League Snapshot** and **Player Leaders** sit in the right-hand column on desktop, and below the fixtures on a phone.
- ✅ The **Goals**, **Assists** and **Clean sheets** tabs each show a table or an honest "No … recorded yet."
- ✅ Hardrock FC and CAPS United show a **grey shield** instead of a broken image. Their badge file names in the data don't match the files; see the note at the end.

## C. Standings `/standings/`

- ✅ On a phone, the club column stays put while you scroll the numbers sideways.
- ✅ Form boxes are small coloured squares with W/D/L.

## D. Results & Fixtures `/results-and-fixtures/`

- ✅ The headings **"Recent Results"** and **"Upcoming Fixtures"** are clearly readable (they used to be invisible).
- ✅ Every row opens its match page.

## E. A match page `/match/<number>/`

- ✅ A **finished** match shows the score and "Full Time". Events appear in two columns, or the message "Match events not yet confirmed."
- ✅ A **scheduled** match shows "vs" instead of a 0 - 0 score.
- ✅ "Back to Results & Fixtures" works.

## F. A team page `/team/<number>/`

- ✅ On desktop: Next Match and Recent Results on the left; League Position and Current Squad on the right. Nothing overlaps.
- ✅ League Position shows the club highlighted in green, with about 3 clubs above and 3 below.
- ✅ Squad lists keepers first, each with a goal count.
- ✅ If a club has an X/Instagram handle saved, the icon opens the right profile (e.g. `https://x.com/<handle>`).

## G. A page that doesn't exist

Open <http://127.0.0.1:8000/match/999999/>. ✅ **Pass:** "Not Found", not a crash.

---

**Data note:** in your backup, two teams' `logo` values don't match the badge files: `hardrock-fc_ixxnmIA.png` (the file is `hardrock-fc.png`) and `CAPS_United_logo.png` (the file is `CAPS_United_(logo).png`). Check these two teams on the live site; if they're wrong there too, fix the `logo` field in the admin.
