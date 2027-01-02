# ZPSL Stats Hub development guide

This is the one plan for the site: what it does, why, and how it gets built before matchday 1 on 26 February 2027. The back end comes first: how data is gathered, checked, stored and counted. Page design starts on 4 February.

> **Two copies:** this Markdown file is the master copy. [`DEVELOPMENT_GUIDE.pdf`](DEVELOPMENT_GUIDE.pdf) is generated from it with `python scripts/build_pdf.py docs/DEVELOPMENT_GUIDE.md` and is rebuilt every time this file changes.

## Who it is for, and what comes first

Fans on phones come first, many on cheap Android devices and costly data. Journalists, analysts, clubs and sponsors come second. Within 30 seconds of opening the site, a fan should see the biggest match, the latest matchweek and the table.

When we have to choose, this is the order:

1. Correct numbers
2. Full 2026 data
3. Player stats pages
4. Player bio pages
5. Public API, which lets other sites and analysts use the data
6. Visual polish
7. Live scores

The site is independent and says so on every page. It is not linked to the PSL, ZIFA, any sponsor or any club, and it must never look like an official channel.

## What the site does, and why

ZPSL Stats Hub is the place to check a fact about Zimbabwean league football and trust the answer. Everything in this guide serves four jobs:

1. **Record** every match: result, scorers, cards, lineups, officials.
2. **Prove** it: each match shows its source and how well it is confirmed.
3. **Count** it: tables and player numbers come only from recorded matches, never typed in by hand.
4. **Remember** it: old seasons stay correct after transfers, promotion and relegation.

When something is unknown, the site says so. A wrong number costs more trust than a missing one.

## Where we are

The foundation and the match records are built. A result can be saved with its typed score, source and matchweek, even when no scorer is known. Entering a whole matchday quickly comes next.

### Built and working

- Leagues, cups and seasons as separate records, with a season switcher
- Clubs in each season, with promotion, relegation and point deductions
- A league table calculated fresh from results, by points, goal difference, then goals scored
- Typed full-time and half-time scores, matchweeks, every match status, drafts, and sources with a trust level
- Goals, assists, cards and substitutions on a match, each remembering the player’s club that day and checked against the score
- Login security, secret scanning, a staging site and 127 automated tests, run on both SQLite and PostgreSQL

### Planned in the repo, not built

- Venues, referees, lineups, player registrations by season
- Head-to-head, clean sheets for the keeper who played, cup rounds and shootouts
- Fast matchday entry screen, spreadsheet import, missing-data list, volunteer approval

### Gaps found while planning

Step 1 closes the three gaps marked 1. The rest are closed in the step shown.

| Gap | What can go wrong | Fix | Step |
| --- | --- | --- | --- |
| The same match can be saved twice | Both clubs get the points twice | One home and away pairing per league season | 1 |
| A match dated in the future can be finished | A typing slip changes the table | Block it | 1 |
| No record of old values after an edit | Nobody can see what a score was before | Keep a history of every change | 2 |
| No rule for running an import twice | Duplicate matches or lost edits | Preview first, then update instead of adding again | 2 |
| A transferred player becomes a second player | Career goals split in two | One player, many registrations, plus a merge tool | 3 |
| A player can score for a club they never joined | Wrong scorer lists | Check against registrations | 4 |
| One player can get three yellow cards in a match | Wrong card counts | Second yellow means red, then no more events | 4 |
| Tests run on a different database type from the live site | A fault shows up only after release | Run tests on PostgreSQL too | 1 |
| Backups are made by hand, and nothing reports a crash | Lost data, or a broken site on matchday | Daily backup, a restore test and an alert | 7 |

## How data moves through the site

| Step | What happens |
| --- | --- |
| 1. Collect | League posts, clubs and news reports |
| 2. Enter | On a phone screen, or from a spreadsheet |
| 3. Check | Rules stop mistakes before anything is saved |
| 4. Publish | The source and trust level are shown |
| 5. Calculate | Tables and leaders are worked out fresh each time |
| 6. Show | Fan pages read the numbers and never change them |

Every gap found at step 3 goes on the missing-data list until someone fills it in. Nothing reaches fans without passing the checks.

A score can go live without its scorers. The gap goes on the missing-data list and shows on the match page until it is filled.

## What we store

Every fact is stored once, and everything else is worked out from it.

| Record | What it holds | Main rule | Today |
| --- | --- | --- | --- |
| Competition and season | PSL 2026, PSL 2027, each cup | A match belongs to exactly one season | Built |
| Club in a season | Promotion, relegation, deductions | Old seasons never change | Built |
| Match | Matchweek, kickoff, clubs, status, half-time and full-time score | The typed score is the truth | Built |
| Source | Link, what it covers, trust level, who entered it, when | Every new published result has at least one | Built |
| Venue and officials | Ground, referee, assistants | Blank shows as not yet confirmed | Venue is plain text |
| Player | Name, other spellings, birth date, position, nationality | One person, one record. Only a name and club are needed | Splits on transfer |
| Registration | Player, club, shirt number, from and to dates | One club at a time | Missing |
| Lineup | Starters, substitutes, the club that day | Eleven starters when complete | Missing |
| Event | Goal, card, substitution, minute, assist | Never more goals than the score | Built in part |
| Change history | Old value, new value, who, when, why | Cannot be edited or deleted | Missing |
| Cup round | Group or round, legs, extra time, shootout | Shootout goals are not goals | Missing |
| Club details | Badge, home ground, coaches by date, social pages, private contact | Contacts are never public | Built in part, no coaches or contacts |
| Fan entry | Match, fact, who sent it, at the ground or not, when | Never changes a match without approval | Missing |
| Quick tip | Match, fact, when, with no sender | Kept apart from fan entries and never counted | Missing |

## The processes

### Where the facts come from

**Why:** no single place posts everything, so the score and the details arrive separately.

| Fact | Source today | How the site treats it |
| --- | --- | --- |
| Half-time and full-time score | The PSL’s Facebook page | Official, so it can go live straight away |
| Scorers, cards, lineups | Posts by clubs, football pages and journalists | Typed only when the admin is sure, then shown at once. Otherwise only the score goes up |
| Nothing posted | Some clubs never post | Stays on the missing-data list and shows as not yet confirmed |
| Squads, player and club details | Club posts, posted starting elevens, online searches, and clubs asked directly | The club’s own answer wins over anything found online |

- One match can hold several sources, and each says what it covers: score, scorers or lineups.
- The half-time score checks the goals. At 1–0 by half-time, two first-half goals cannot be right.
- Facebook cannot be read automatically, so a person types the facts and pastes the link.

### Record a matchday

**Why:** fans want the score within minutes, and most matches finish together.

1. Open the matchweek on your phone. All its fixtures are already there.
2. Type each half-time and full-time score from the PSL’s page, set the status, paste the link and publish.
3. The site checks the entry. A mistake is explained on screen and nothing is saved.
4. The table updates by itself. Missing scorers and lineups go on the missing-data list.

### Fill in the details later

**Why:** scorers and lineups often appear hours or days after the score.

1. Pick a match from the missing-data list.
2. Add lineups first, so scorers and cards are chosen from the players who were there.
3. Add goals, assists, cards and substitutions. They can fall short of the score but never pass it.
4. The gap closes when every goal has a scorer and both lineups are in.

### Correct a mistake

**Why:** a result may change days later through a wrong post or a league ruling.

1. Edit the match and give a reason and a source.
2. The old value is kept in the change history, and the match page shows a short note such as “Corrected from 2–1” with the date.
3. If goals recorded no longer fit the new score, the site asks you to fix them first.
4. Every table and player number follows the correction.

### Handle matches that do not finish normally

| Status | In the table? | What happens |
| --- | --- | --- |
| Postponed | No | Keeps its matchweek and gets a new date |
| Abandoned | Only if the league says the score stands | Waits for the ruling |
| Cancelled | No | Stays in the records with a reason |
| Awarded | Yes, with the league’s score | Goals from the original match leave player totals, and so do their assists. Both stay in the history with the ruling |

### Build the player and club list

**Why:** some clubs post full squads, others only a starting eleven on matchday. The list has to grow from both.

1. Load a full squad from a spreadsheet when a club posts one or sends one.
2. Otherwise, add players from a posted starting eleven. Only a name and a club are needed.
3. Before adding anyone, the site shows players with a similar name. “T. Chikowore” and “Tafara Chikowore” should not become two people.
4. Birth date, position, nationality and shirt number are filled in when found. Until then the page says not yet confirmed.
5. Details sent by the club replace details found online, and the source is recorded.

**Asking clubs directly:** the club itself is the best source. One short sheet goes to each club for its squad, coaches, home ground, badge and social pages. Contact numbers never appear on the site.

Birth dates are personal details, so clubs are told that the site will show them. A player can ask for theirs to be hidden.

### Move a player to a new club

**Why:** a transfer must never move old goals to the new club.

1. End the old registration on a date and start the new one.
2. Matches, lineups and goals already recorded keep the old club.
3. Player totals show both clubs separately and together.

### Import many matches at once

**Why:** 2026 has 306 matches and only 54 are in. The 2027 season adds another 306 fixtures.

1. Fill in one spreadsheet layout for fixtures and results, and later others for lineups and events.
2. Run a preview, which lists what is new, what would change and every row with an error.
3. Confirm to save all of it. If one row fails, nothing is saved.
4. Imported matches start as unverified until someone checks them.

For 2026, every score comes first, then the scorers. Once all 306 scores are in, our table is compared with the published final table. Any difference points to a wrong score or a wrong calculation.

### Run a cup

**Why:** a cup match needs a winner on the day, and the two cups do not work the same way. This is how they ran in 2026:

| Cup | Rounds | If the match is level |
| --- | --- | --- |
| Chibuku Super Cup | [Bottom four play a preliminary round](https://soccer24.co.zw/2026/08/03/psl-confirms-fixtures-venues-and-date-for-chibuku-super-cup-preliminary-round), then last 16, quarter-finals, semi-finals, final | [A semi-final went straight to penalties](https://www.newzimbabwe.com/hardrock-fc-through-to-chibuku-super-cup-final/) |
| Munhumutapa Challenge Cup | [18 PSL clubs and 14 qualifiers](https://www.soccer24.co.zw/2026/04/21/zifa-unveils-format-and-dates-for-munhumutapa-challenge-cup/) in the last 32, then knockout to the final | [A quarter-final went straight to penalties](https://soccer24.co.zw/2026/10/03/hunters-knock-caps-united-out-of-munhumutapa-challenge-cup), but [the final had extra time](https://soccer24.co.zw/scottland-fc-crowned-inaugural-munhumutapa-challenge-cup-winners-after-beating-fc-platinum) |

- Every 2026 round found was one match, not two legs.
- Extra time and penalties are set for each round, because the final can differ from the rounds before it.
- Clubs from outside the PSL can play in a cup without joining the league.
- These rules come from match reports, not a cup rulebook, so they are settings that can change each year.

### Let volunteers and fans send in details

**Why:** someone at the ground often knows what no page posted. A few trusted fans start on matchday 1 with a simple form, and everyone else joins about a month later. The match records are built for it from step 1.

1. A person picks a match and sends what they know: score, scorer, minute, card or lineup. They can say they were at the ground.
2. The entry is kept apart from the real match record. Fans on the site cannot see it, and it cannot touch the table.
3. The site groups matching entries fact by fact. Two people who name the same scorer a minute or two apart count as agreeing.
4. The admin sees each fact with its count, such as “34 of 41 say Chikowore, around 78 minutes”, and approves, edits or rejects it.
5. An approved fact goes through the same checks as one the admin types, and keeps a link to the entries behind it.

| Who sends it | How it goes live |
| --- | --- |
| Admin | At once |
| Volunteer | The admin approves it, or 2 or 3 volunteers agree |
| Fan | Only after the admin approves it, however many agree |

Agreement is strong evidence, not proof, because fans can copy one wrong post or send the same thing many times. So each person counts once per fact, people send their entry before seeing what others said, and nothing overwrites a fact the admin typed.

**Two ways in, kept in two separate places:**

|  | Signed-in entry | Quick tip |
| --- | --- | --- |
| Who | A fan signed in with Google, or later Facebook | Anyone, with no sign-in |
| Where it is kept | Fan entries | Quick tips |
| Counts towards agreement? | Yes, once per person per fact | No, because one person can send many |
| What it is for | Evidence for approving a fact | A starting point when nothing else is known |

The admin sees both side by side, such as “34 of 41 signed-in fans say Chikowore” and “12 quick tips also say Chikowore”. A quick tip can lead the admin to look for a source, but it never goes live by itself. Limits on how fast tips can arrive keep out spam.

Names, emails and accounts are never shown on the site. Test fans use a private link each, so sign-in is not needed until everyone joins.

## How the numbers are worked out

No total is ever typed in. Each one has one calculation that every page uses.

- **Table:** published results that count, plus awarded results, minus deductions. Clubs level on points are split by goal difference, then goals scored, then the results between them, then a play-off. The order can be changed for each season.
- **Goals:** goals and penalties scored. Own goals, shootout penalties and goals from an overturned result are never added to a player’s total.
- **Assists:** stored on the goal itself, so an assist cannot exist without one.
- **Appearances and minutes:** from lineups and substitutions.
- **Clean sheets:** for the keeper who played, and only when the lineup is known. Today every keeper at the club gets one.
- **Cards:** yellow, second yellow and straight red, counted separately.
- **Completeness:** each season shows how many results, scorers and lineups it has, so fans know how far to trust a total.

The order for clubs level on points comes from Order 22 of the [PSL rulebook](http://fuz.co.zw/statutes/0-1522155406PSL%20Rules%20and%20Regulations%20Final.pdf). That copy is the 2015 edition, and no newer one has been found. Earlier versions of this guide put results between the clubs ahead of goals scored, which was wrong.

## Build steps to kickoff

| Step | Planned dates, 2027 | State |
| --- | --- | --- |
| 1. Match records | 5 to 9 January | Built early, waiting for testing on staging |
| 2. Entry and import | 10 to 14 January | Next |
| 3. Players and transfers | 15 to 18 January | |
| 4. Lineups and events | 19 to 25 January | Venues, referees and added time come here too |
| 5. Table and player numbers | 26 to 29 January | |
| 6. Cups | 30 January to 3 February | |
| 7. Design, pages, launch | 4 to 18 February | |
| 8. Freeze and rehearsal | 19 to 25 February | No new features |
| Kickoff | 26 February | |

Entry and import move up to step 2, ahead of players and lineups. Gathering the 252 missing 2026 results takes the longest, so it should start in mid-January while the rest is built.

Each step is one or more branches with tests, a learning chapter and a test guide. You test it on staging before it goes live. A step is done when:

1. **Match records:** a 2–1 win with no scorers shows as 2–1 and gives three points. Duplicates and future results are refused. The 54 old matches keep their scores.
2. **Entry and import:** you can enter a full matchweek on your phone, and import the 2027 fixtures twice without a duplicate. Every edit shows in the history.
3. **Players and transfers:** a player moves club mid-season and the old goals stay put.
4. **Lineups and events:** a full match can be entered, and events that break the score or the lineup are refused.
5. **Table and player numbers:** our 2026 table matches the real final table once all results are in. Until then, tests cover ties, deductions and awarded results.
6. **Cups:** a made-up knockout with two legs and a shootout gives the right winner, and the league table does not move.
7. **Design, pages, launch:** pages follow your design. A test fan can send a scorer from a phone, and it stays hidden until you approve it. The domain, always-on hosting, daily backup, crash alert and error pages are in place.
8. **Freeze and rehearsal:** one practice matchday against the clock, and one backup restored.

If we fall behind, cups move to after kickoff first. Steps 1, 2 and the freeze are never cut.

## How we work

The architect, who is also the tester, decides every football rule and every design choice. Claude writes all the code, tests and guides, and asks instead of guessing.

Every feature takes the same path:

1. Agree what it does and what counts as done.
2. Build it on its own branch, with automated tests, a learning chapter and a test guide. The branch name says what it is: `feature/`, `update/`, `fix/`, `chore/` or `docs/`, then a short name, such as `feature/match-records`.
3. Run every automated check on GitHub. A red result stops everything.
4. Put it on staging, the private copy of the site.
5. The architect tests it on a phone with the test guide, then approves it or reports a problem.
6. Back up the live database, release, and check the live site.

Nobody edits the live site or its database directly. Passwords and keys never go into the code. New ideas go into an ideas list and are placed before or after launch, so they cannot quietly push back kickoff.

### Where it runs

| Copy | Purpose | Cost |
| --- | --- | --- |
| Local | Building on the computer | Free |
| Staging | Testing with a copy of the data | Free |
| Live | The site fans use, always on | About $7 a month |

The whole budget is $10 to $15 a month, including a `.co.zw` domain. The launch version uses Django pages. The choice of page technology is looked at again when design starts, and the calculations stay separate so the pages can change later.

## Data quality rules

1. The typed score wins. Events add detail and never override it.
2. Every published match has a source and a trust level: unverified, single source, multiple sources or official.
3. Gaps are shown, never hidden or guessed.
4. History does not change by accident. Goals and lineups remember the club from that day.
5. Nothing invented ever appears on a public page.
6. The 54 matches already entered stay marked unverified until checked.

## Risks

| Risk | What we do |
| --- | --- |
| Time runs out | Recording matches comes before pages, and cups move first |
| 2026 results are hard to find | Import early, mark trust levels, show how complete the season is |
| A wrong number goes live | Checks before saving, tests, and a change history |
| Fans send false entries | Nothing from a fan goes live without the admin |
| One person enters everything | Fast entry screen first, a few test fans from matchday 1, volunteers after kickoff |
| A derby brings a crowd of visitors | Small pages, saved copies of busy pages, and Cloudflare if needed |
| The database is lost or broken | Daily backups, and one restore practised before kickoff |
| Complaints about badges or names | Clear unofficial notice, and no official styling |
| Clubs reply late or not at all | Build squads from posts and starting elevens meanwhile |

## After kickoff

These are planned but do not hold up launch.

- **First:** fan entries for everyone about a month after kickoff, and volunteer accounts
- **During 2027:** transfer history pages, coaches, card and suspension tracker, head-to-head pages, referee and venue pages
- **Larger projects:** public API, seasons before 2026, possible move to Next.js
- **Analysis:** stats per 90 minutes, form guides, home and away tables, records, player comparison
- **Reach:** result images for WhatsApp, tables other sites can embed, an installable app, team alerts, Shona and Ndebele
- **More football:** Division One and the women’s league
- **Last:** live scores, if a reliable live source ever exists

## Ideas inbox

**Room for everything we haven't thought of yet.** Add new ideas here with the template below. Nothing in this list is promised or scheduled until it's moved into the roadmap or the plan.

**Template:**

```markdown
### Idea: <short name>
- **Added:** <date> by <who>
- **What:** <what it does, in a sentence or two>
- **Who it helps:** fans / journalists / admins / volunteers / ...
- **Why it matters:** <the problem it solves>
- **Needs first:** <anything that must exist before it, e.g. "lineups">
- **Rough size:** small (a day) / medium (a few days) / large (a week or more)
- **Placed:** inbox / during 2027 season / later
```

### Ideas

*(Empty for now. Add the first one!)*

## Decisions log

Decisions we've made, so we never have to argue them twice. Add a row whenever a decision is made or changed.

| Date | Decision | Why |
|---|---|---|
| 2026-12-21 | Fans on phones are the primary user | Football is for fans; everyone else comes second |
| 2026-12-21 | Launch target: kickoff weekend 26–28 Feb 2027; freeze from 19 Feb | The site must record the 2027 season from matchday 1 |
| 2026-12-21 | Priority order: correct numbers > 2026 data > player stats > player bios > API > polish > live scores | Trust comes first |
| 2026-12-21 | The site holds many seasons, with a season switcher; promotion, relegation and deductions are recorded per season | It's a historical archive as well as a live record |
| 2026-12-21 | The admin types the official score; events are optional to enter but never allowed to contradict it | Scorers are often unknown; the score must still be right |
| 2026-12-21 | Full match events (referees, scorers and minutes, cards, lineups) are the core data | They're the backbone of a football data site |
| 2026-12-21 | An assist is a field on the goal event | An assist can't exist without its goal |
| 2026-12-21 | Lineups are recorded, so clean sheets go to the keeper who played | The correct numbers need it |
| 2026-12-21 | Each event and lineup entry stores the club at the time | Transfers must not rewrite history |
| 2026-12-21 | Tiebreakers: points, goal difference, goals scored, head-to-head, play-off; configurable per season (corrected 2027-01-02) | Order 22 of the 2015 PSL rulebook |
| 2026-12-21 | Live scores ticker removed | Live coverage isn't realistically available |
| 2026-12-21 | Results go live as soon as the admin saves them; volunteer submissions need approval | Speed for the admin, quality control for helpers |
| 2026-12-21 | 2026 data: manual entry plus light scraping through a CSV import; at least half by February | No single reliable source exists; Facebook can't be scraped |
| 2026-12-21 | Hosting: Render ($7/mo production, free staging), Neon Postgres, a `.co.zw` domain; budget ~$10–15/month | Always-on for fans, within budget |
| 2026-12-21 | One branch per feature; staging test and your approval before anything goes live | No more editing production directly |
| 2026-12-21 | Claude writes all code; you are architect and tester; every change ships with a learning chapter and a separate test guide | It's a learning project as well as a product |
| 2026-12-21 | Frontend for launch: Django pages plus HTMX, to be revisited at the start of Phase 3 | Protects the deadline; Next.js stays an option |
| 2026-12-21 | The existing 54 matches move into the 2026 season as *unverified* | Keep the work, label it honestly |
| 2026-12-21 | The site is clearly unofficial; badges and branding are for informational purposes only | Legal safety and honesty |
| 2026-12-21 | The Development Guide exists as Markdown (master) plus a generated PDF | Easy to edit, easy to read or print |
| 2026-12-21 | Restructure the code and fix all known bugs now, in Phase 0 | A clean, tested base before the Phase 1 rebuild |
| 2026-12-21 | Secrets are scanned before every commit (gitleaks hook) and on every push (CI); GitHub push protection too | Passwords must never be pushed as plain text again |
| 2026-12-21 | Old leaked password and secret key are changed, not erased from git history | Rewriting public history doesn't remove copies; changing makes them useless |
| 2026-12-21 | `zpsl_backup.json` is no longer tracked by git | Database dumps can hold private data |
| 2026-12-21 | Match events store the club the player played for in that match (`team`) | A transfer must never change an old result |
| 2026-12-22 | Phase 1 starts early, on 22 Dec, in five branches | Use the time well; small branches are easier to test |
| 2026-12-22 | A Competition model now: a competition has many seasons, and each season belongs to exactly one competition | Cheap now, expensive once 2027 data exists; keeps cups out of the league table |
| 2026-12-22 | Full cup support in Phase 1 (stages, ties, extra time, shootouts), not just the container | "Get it right the first time", so after launch we improve instead of rebuilding |
| 2026-12-22 | Tracked cups: Chibuku Cup and Munhumutapa Cup; their formats are settings, filled in after research | The formats aren't known yet |
| 2026-12-22 | The league table is calculated live per season, never stored | Can't go stale; correct for every season; only three database questions |
| 2026-12-22 | The chosen season goes in the web address (`?season=psl-2026`), not a cookie | Shared links show the same season to everyone; works with caching later |
| 2026-12-22 | Back up the live database (a Neon branch) before merging any branch with migrations | The live data is the one thing we can't recreate |
| 2027-01-01 | Back end first; design last, led by the architect | The numbers must be sound before the pages |
| 2027-01-01 | The admin enters everything for now; if a scorer is unsure, only the score goes up | A missing name is better than a wrong one |
| 2027-01-01 | Volunteer entries need approval, or 2 or 3 that agree; fan entries always need approval | Agreement is evidence, not proof |
| 2027-01-01 | When a result is overturned, its goals and assists leave player totals | One score everywhere; the original stays in the records |
| 2027-01-01 | A corrected result shows a short note with the old score | Being open about a fix builds trust |
| 2027-01-01 | 2026 is filled in with all scores first, then scorers | A complete table can be checked against the published one |
| 2027-01-02 | Trusted fans send entries from kickoff; everyone else joins about a month later | Finds problems while the numbers are small |
| 2027-01-02 | Fans sign in with Google or Facebook, or send a quick tip without signing in; the two are stored apart | Signed-in entries can be counted, tips cannot |
| 2027-01-02 | The trust level is worked out from the sources, never typed | It can never disagree with the sources listed |
| 2027-01-02 | Date and time stay as two fields, and venues and referees move to step 4 | Less to change on live data; nothing in steps 1 to 3 needs them |

## Rules still needed

In the order the build needs them. They are asked one at a time.

| Question | Needed for |
| --- | --- |
| How many volunteers must agree before a fact goes live without the admin: 2 or 3? | After kickoff. It will be a setting |
| Has the PSL changed its order for clubs level on points since the 2015 rulebook? The guide assumes not. | Step 5 |
| Does the Chibuku final have extra time? The 2026 final ended 4–0, so it gives no clue. | Step 6 |
| What should the site look and feel like? | Step 7, or sooner if you have sketches |
