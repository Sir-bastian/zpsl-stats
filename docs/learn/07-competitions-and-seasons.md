# 07 · Competitions and seasons

> **Test guide:** [08 Competitions and seasons](../testing/08-competitions-and-seasons.md)
> **Code:** [`stats/models/competition.py`](../../stats/models/competition.py) · [`season.py`](../../stats/models/season.py) · [`season_team.py`](../../stats/models/season_team.py) · [`point_deduction.py`](../../stats/models/point_deduction.py) · [`stats/services/seasons.py`](../../stats/services/seasons.py)

## Why we needed this

Until now the site had **one unnamed season**. Every match ever entered counted towards one table, and a tick box on each club (`is_in_premier_league`) said whether it was "in the league".

That worked for a few weeks of 2026, but it breaks the moment 2027 starts:
- **Two seasons would mix.** Dynamos' 2026 wins would still count in the 2027 table.
- **History would be forgotten.** Bulawayo Chiefs went down after 2026. Untick their box, and the 2026 table would forget they were ever in it.
- **Cups would pollute the league.** A Chibuku Cup match between Dynamos and CAPS would count as league points.

The site's whole job is to be **a record you can trust, for every season**. So this chapter adds the structure that makes that possible.

## Four new ideas

Think of a school:
- The **school** is always the same. That's a **competition**, like the Premier Soccer League.
- Each **school year** is new. That's a **season**, like "PSL 2027".
- Each year has its own **class list**. That's the list of **clubs in the season**.
- Sometimes a pupil gets **detention**. That's a **point deduction**.

```
Competition ("Premier Soccer League", a league)
 └── Season ("PSL 2026", "PSL 2027", …)
      ├── Clubs in the season (SeasonTeam): Dynamos, CAPS United, Highlanders, …
      ├── Matches
      └── Point deductions

Competition ("Chibuku Cup", a cup)
 └── Season ("Chibuku Cup 2027", …)
```

### 1. Competition

A [model](glossary.md#model) with a name ("Premier Soccer League"), a short name ("PSL"), a [slug](glossary.md#slug) ("psl") and a **kind**: *league* or *cup*.

Three competitions already exist: the **Premier Soccer League** (a league), and the **Chibuku Cup** and **Munhumutapa Cup** (cups). The cups have no seasons yet. Their formats are still being researched, and the cup-only features (rounds, extra time, penalty shootouts) arrive in the next Phase 1 branch.

### 2. Season

One edition of a competition, such as "PSL 2027". It has:
- a **start date**, and an end date once it's over;
- **"is current"**: the season fans see first;
- **league rules that can change between seasons**: points for a win (3) and points for a draw (1). If the league ever changed the rules, you'd change a setting, not the code.

**Every season belongs to exactly one competition.** "PSL 2027" and "Chibuku Cup 2027" are two different seasons, even though both are in 2027. That's what keeps cup matches out of the league table: a match belongs to one season, so it can never be in both.

### 3. Clubs in a season (`SeasonTeam`)

A simple list: "these clubs take part in this season". This is how **promotion and relegation** are recorded, without changing anything on the club itself:

| | PSL 2026 | PSL 2027 |
|---|---|---|
| Dynamos | ✔ | ✔ |
| Bulawayo Chiefs | ✔ (outcome: *Relegated*) | not in the list |
| A promoted club | not in the list | ✔ (entry: *Promoted*) |

Open the 2026 table and Bulawayo Chiefs are there, exactly as they finished. Open 2027 and they're gone. **Nothing is ever deleted or overwritten, so history stays true.**

Each row can also say **how the club got in** (promoted, admitted…) and **how its season ended** (champions, relegated, withdrew, expelled). These labels are for fans to read. They don't change any numbers.

### 4. Point deductions

Points the league takes off a club, for example "3 points for fielding an ineligible player". Each deduction stores the season, the club, the number of points, the **reason**, the **date** and, optionally, a link to where it was announced.

**Example:** Dynamos have won 10 games and drawn 3, so they've earned 33 points. The league deducts 3. The table shows **30\***, and under the table:

> \* Dynamos: 3 points deducted on 12 May 2027. Fielded an ineligible player.

Fans can see *why* the numbers don't add up, which is exactly the kind of honesty the site promises.

## The "current" season, and the season the site opens on

A fan who just types the address should see **this** season, not 2019. So:
- each competition can have **one** current season (the [database](glossary.md#database-constraint) refuses a second one);
- the site opens on **the current season of the main league** (the competition with the lowest "display order", which is the PSL).

When 2027 is ready, you tick "is current" on PSL 2027 (and untick it on PSL 2026). The whole site moves to 2027 at once.

## The season switcher

At the top of every page there's a **Season** menu. Pick "PSL 2026" and the address changes to:

```
https://…/standings/?season=psl-2026
```

The part after `?` is a [query string](glossary.md#query-string). It tells the page which season to show. Every page reads it with `selected_season(request)` in `stats/services/seasons.py`:
1. If the address has `?season=psl-2026` and that season exists, use it.
2. Otherwise (no season, or a misspelt one), quietly use the default season. A typo never gives an error page.

### Why the season goes in the address, not a cookie

A cookie is a note the website leaves in your browser ("this fan chose 2026"). It sounds handy, but:
- **Shared links would lie.** You send a friend a link to the 2026 table on WhatsApp. With a cookie, your friend's phone has no note, so they'd see 2027 instead. With the season in the address, everyone sees exactly what you saw.
- **Caching would break.** Later, Cloudflare will keep copies of pages to make them faster. A page that changes depending on a hidden cookie is hard to copy safely. A page that depends only on its address is easy.

### Keeping the season as you click around

If you're looking at 2026 and click "Standings", you should stay in 2026. So every link on the page adds the same `?season=…` (templates write `{% url 'standings' %}{{ season_query }}`). On the default season, `season_query` is empty, so normal links stay short and clean.

**A match page shows its own season.** Open a 2026 match from anywhere and the menu switches to 2026, because that's the season the match belongs to (`use_season(request, match.season)`).

## Everything is now "per season"

| Page | Shows, for the chosen season |
|---|---|
| Home | Latest results, next fixtures, the mini table (leagues only), player leaders |
| Standings | The full table, with notes for any deductions. A cup shows "this is a cup, so it has no league table" |
| Results & fixtures | That season's matches |
| Team page | The club's results and table position that season. If the club wasn't in that season, the page says so |
| Clubs menu | Only the clubs taking part in that season |

**One honest limitation for now:** the squad on a team page is the club's *current* players, even when you look at an old season. Which players were at which club in which season arrives with **player registrations**, in a later Phase 1 branch.

## Moving the old data across

Your existing data (18 clubs, 54 matches, all from March and April 2026) had to move into the new structure **without losing anything**. That's done by three [migrations](glossary.md#migration), in order:

1. **`0018`: build the new rooms.** Create the new tables, and give every match an empty "season" box (allowed to be empty for now).
2. **`0019`: move the furniture.** A [data migration](glossary.md#data-migration) creates the three competitions and "PSL 2026" (current, starting on the date of the first match). It adds every league club and every club that played a match to PSL 2026, then puts all 54 matches into PSL 2026.
3. **`0020`: lock the doors.** Now that every match has a season, the season box becomes **required**. The old tick box and the old stored table numbers are removed.

Why three steps instead of one? You can't make "season" required while 54 matches still have no season: the database would refuse. It's like moving house. You build the new rooms, move the furniture in, and only then hand back the keys to the old house.

**A brand-new, empty database** (like the one the automated tests use) has no clubs or matches, so step 2 creates nothing there. You set up competitions and seasons in the admin instead.

**I checked the move against your real data:** after migrating a copy of your backup, every club's played, won, drawn, lost, goals, points and form are **identical** to before.

### Your backup file

A backup file is a snapshot of the data *in the shape the code had at the time*. The old `zpsl_backup.json` still had the tick box, so it can't be loaded into the new code. On your computer:
- **`zpsl_backup.json`** is a fresh copy in the new shape (with PSL 2026 inside), so test guide 01 still works.
- **`zpsl_backup_old_format.json`** is the original, kept just in case. It only loads with the old code.

Both stay out of git. The live site isn't affected: its database is converted in place by the three migrations when Render deploys.

## Rules that stop wrong data being saved

| Rule | Where it's checked |
|---|---|
| A season can't end before it starts | `Season.clean()` |
| Only one current season per competition | `Season.clean()` (friendly message) and the database |
| A season name can't be used twice in one competition | The database |
| A club can only be listed once in a season | The database |
| Both clubs in a match must be taking part in its season ("Relegated FC is not taking part in PSL 2027. Add the club to the season first.") | `Match.clean()` |
| A deduction must be for a club in that season, and at least 1 point | `PointDeduction.clean()` and the field itself |

Checks in `clean()` give friendly messages in the admin. Database [constraints](glossary.md#database-constraint) are the last line of defence: even buggy code can't sneak bad data past them.

## Words to know from this chapter

[Slug](glossary.md#slug) · [Query string](glossary.md#query-string) · [Database constraint](glossary.md#database-constraint) · [Data migration](glossary.md#data-migration) · [Migration](glossary.md#migration) · [Lazy](glossary.md#lazy) · [Foreign key](glossary.md#foreign-key)
