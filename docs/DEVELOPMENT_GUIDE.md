# ZPSL Stats Hub: Development Guide

> **Who this is for:** you, the architect and tester of ZPSL Stats Hub.
> **What it's for:** understanding how we'll build this project together, step by step, from today (21 December 2026) to the 2027 kickoff (26–28 February 2027) and beyond.
> **Last updated:** 21 December 2026 (plan approved; Phase 0 code work done on branch `chore/code-structure`).
> **Two copies:** this Markdown file is the master copy. [`DEVELOPMENT_GUIDE.pdf`](DEVELOPMENT_GUIDE.pdf) is generated from it with `python scripts/build_pdf.py docs/DEVELOPMENT_GUIDE.md` and is rebuilt every time this file changes.

This guide is about *how we work* and *what we'll build when*.
- How the code works is explained in the learning chapters in [`docs/learn/`](learn/).
- How to test each feature is in the test guides in [`docs/testing/`](testing/).
- Different purpose, different file.

---

## Contents

1. [The big picture](#1-the-big-picture)
2. [Who does what](#2-who-does-what)
3. [Words you'll see a lot](#3-words-youll-see-a-lot)
4. [The three copies of the site](#4-the-three-copies-of-the-site)
5. [The life of a feature, step by step](#5-the-life-of-a-feature-step-by-step)
6. [Branches and commits](#6-branches-and-commits)
7. ["Done" means done: the checklist](#7-done-means-done-the-checklist)
8. [The launch plan, phase by phase](#8-the-launch-plan-phase-by-phase)
9. [Your own track](#9-your-own-track-things-only-you-can-do)
10. [How a matchday will work after launch](#10-how-a-matchday-will-work-after-launch)
11. [Data quality rules](#11-data-quality-rules)
12. [Testing: the robot's job and your job](#12-testing-the-robots-job-and-your-job)
13. [Risks and what we do about them](#13-risks-and-what-we-do-about-them)
14. [How to bring a new idea](#14-how-to-bring-a-new-idea)
15. [Future features roadmap](#15-future-features-roadmap)
16. [Ideas inbox (room for what we haven't thought of yet)](#16-ideas-inbox)
17. [Decisions log](#17-decisions-log)

---

## 1. The big picture

**What we're building:** the most trusted place on the internet for Zimbabwean league football facts: fixtures, results, who scored and when, cards, lineups, referees, tables and player stats. That covers this season and every past season, so the history is always there to look up.

**Who it's for, in order:**
1. **Fans** checking on their phones. Football is for fans; without them there is no money and no impact.
2. Everyone else: journalists, analysts, clubs, sponsors and developers.

**The 30-second test:** a fan opens the site and immediately sees the hottest result or fixture of the last (or next) matchday, the latest matchweek and the league table. If they have to hunt for it, we've failed.

**Why people will trust us:**
- **Correct numbers** come first, always.
- **Every match shows its source** (for example, the Facebook post the result came from) and **how well verified it is**.
- **Missing data is shown honestly.** It says "Scorers not yet confirmed" instead of being hidden or made up.

**What we are not:** we are **not** the official league website. The site will clearly say it is an independent, unofficial stats site, not linked to the PSL, ZIFA, Castle Lager or any club. Team badges and names are used for information only.

**The deadline:** the 2027 season starts on the **weekend of 26–28 February 2027**. From matchday 1, the site must record every matchday reliably.

**What matters most, when we have to choose:**

| Rank | Priority |
|---|---|
| 1 | Correct numbers |
| 2 | Full 2026 season data |
| 3 | Player stats pages |
| 4 | Player bio pages |
| 5 | Public API (data for developers, journalists and analysts) |
| 6 | Visual polish |
| 7 | Live scores |

---

## 2. Who does what

| You (architect & tester) | Claude (builder) |
|---|---|
| Decide what the site should do (business rules, priorities, look and feel) | Write all the code |
| Answer questions about how Zim football really works | Ask instead of guessing on football rules |
| Test every feature on the test site using the test guide | Write automated tests so the computer checks the code too |
| Approve or reject each feature before it goes live | Write a learning chapter and a test guide for every feature |
| Enter data, research sources, recruit volunteers, buy the domain | Keep this guide and `CLAUDE.md` up to date |

**You have the final say.** If Claude thinks a decision is risky, Claude will tell you plainly and explain why, but you decide.

**Time:** you're putting in 5+ hours a day until kickoff. That's what makes this plan possible.

---

## 3. Words you'll see a lot

A short list. The full list, with more examples, is in [`docs/learn/glossary.md`](learn/glossary.md).

| Word | Plain English |
|---|---|
| **Repository (repo)** | The project folder, plus the full history of every change ever made to it. |
| **Git** | The tool that keeps that history. It works like a "save game" system for code: you can always go back to an earlier save. |
| **Commit** | One "save" with a note describing what changed. Example: *"Add matchweek field to matches."* |
| **Branch** | A separate copy of the code where we build one feature without disturbing the main copy, like a practice pitch next to the main stadium. |
| **`main`** | The main branch. Whatever is on `main` is what the live website runs. |
| **Pull request (PR)** | A request to move a finished branch into `main`. It shows exactly what changed so it can be checked first. |
| **Merge** | Actually moving the branch's changes into `main`. |
| **CI (Continuous Integration)** | A robot on GitHub that runs all the automated tests every time code is pushed. If a test fails, we know before anything goes live. |
| **Deploy** | Putting a version of the code onto a server so people can use it. |
| **Staging** | A private copy of the website used only for testing. See section 4. |
| **Production** | The real, live website that fans use. |
| **Migration** | A step-by-step instruction that changes the shape of the database, for example "add a *matchweek* column to matches". |
| **Environment variable** | A setting kept outside the code, such as a password. It means secrets never end up on GitHub. |

---

## 4. The three copies of the site

We run three copies of the site, each with its own job:

| Copy | Where it lives | Its database | What it's for | Cost |
|---|---|---|---|---|
| **Local** | Your computer (WSL) | A small test database | Building and quick checks | Free |
| **Staging** | Render free tier | Neon *staging* branch (a separate copy of the data) | **You test new features here before fans see them** | Free |
| **Production** | Render always-on plan, your `.co.zw` domain | Neon main database | The real site for fans | ~$7/month |

**Why the staging copy matters:** it's like a training match before the cup final. If something breaks on staging, nobody but us sees it, and the real data is never touched.

**Why production costs $7:** Render's free plan "falls asleep" after about 15 minutes with no visitors. The next visitor then waits 30–60 seconds for the page, and a fan checking a score at full time will give up. The paid plan never sleeps.

**Total budget:** about $10–15 a month, including the domain (about $2 a year for `.co.zw`).

---

## 5. The life of a feature, step by step

Every feature, big or small, follows the same path. Let's follow a real example: **"Add match statuses (postponed, abandoned, cancelled, awarded)."**

```
 1. Plan        You and Claude agree what the feature does
 2. Branch      Claude creates  feature/match-statuses
 3. Build       Code + automated tests + learning chapter + test guide
 4. Check       Claude runs the tests locally
 5. Push & PR   The branch goes to GitHub; a pull request is opened
 6. CI          The robot runs every test (it must be green)
 7. Staging     The branch is put on the test site
 8. You test    You follow docs/testing/<feature>.md on staging
 9. Decide      You approve, or report what's wrong (back to step 3)
10. Merge       The pull request is merged into main
11. Go live     Production updates automatically from main
12. Live check  A quick look at the real site to confirm it worked
```

**Step by step, in plain words:**

1. **Plan.** We agree exactly what "done" looks like. For example: *"An admin can mark a match as postponed. Postponed matches don't count in the table. They show 'POSTPONED' on the fixtures page and keep their original matchweek."* If a football rule is unclear (such as "what score does a walkover give?"), Claude asks you.
2. **Branch.** Claude makes a new branch so `main` stays safe.
3. **Build.** Claude writes four things together:
   - the code itself;
   - **automated tests**, small programs that check the code works, such as "a postponed match doesn't add to *Played*";
   - a **learning chapter** in `docs/learn/` explaining what was built, why and how, in plain language;
   - a **test guide** in `docs/testing/` telling you exactly what to click and what you should see.
4. **Check.** Claude runs all the tests. Nothing moves forward with a failing test.
5. **Push & pull request.** The branch goes up to GitHub with a clear description.
6. **CI.** GitHub's robot runs all the tests again on a clean machine. Green ✅ means continue; red ❌ means fix first.
7. **Staging.** The new version goes onto the test site.
8. **You test.** You open the test guide and follow it. You're looking for anything wrong, confusing, slow or ugly, not just "does it work". You're the first real user.
9. **Decide.** You say "approved" or describe the problem. Problems go back to step 3.
10. **Merge.** Once you approve, the pull request is merged into `main`.
11. **Go live.** Render sees the change on `main` and updates the real site.
12. **Live check.** One quick look at the real site to confirm all is well.

**The golden rule:** nothing reaches fans without passing your test on staging first. No more editing the live site directly from GitHub's web editor.

---

## 6. Branches and commits

**Branch names** say what kind of work it is:

| Prefix | Used for | Example |
|---|---|---|
| `feature/` | Something new | `feature/season-switcher` |
| `fix/` | Repairing a bug | `fix/match-page-crash` |
| `docs/` | Documentation only | `docs/project-plan` |
| `chore/` | Housekeeping (settings, tools) | `chore/utf8-requirements` |

**Commit messages** describe what changed and why, in a short sentence:

- ✅ *"Fix clean sheet count being multiplied by a double join"*
- ✅ *"Add POSTPONED and ABANDONED match statuses"*
- ❌ *"Update admin.py"* (says nothing, and makes history hard to read later)

**Secrets never go into the repo:** passwords, the Django secret key, database addresses. They live in environment variables on Render and in a private `.env` file on your computer. A `.env.example` file lists *which* settings are needed, without the real values.

**A robot checks every commit for secrets.** Before each commit, the *pre-commit hook* runs gitleaks. If it finds a password or key, the commit is stopped and you're told where. GitHub runs the same scan on every push. Never skip it (`git commit --no-verify`). If it stops you, remove the secret instead. Explained in [learn chapter 02](learn/02-settings-and-keeping-secrets-safe.md).

---

## 7. "Done" means done: the checklist

A feature counts as **done** only when every box is ticked:

- [ ] It does exactly what we agreed in the plan step.
- [ ] Automated tests cover it, including the tricky edge cases.
- [ ] All tests pass, locally and in CI.
- [ ] No migration is missing (`makemigrations --check` passes).
- [ ] Pages stay fast: no unnecessary database queries.
- [ ] It works on a phone screen.
- [ ] There's no fake or placeholder data on public pages.
- [ ] A **learning chapter** in `docs/learn/` is written or updated.
- [ ] A **test guide** in `docs/testing/` is written or updated.
- [ ] New technical words are added to the **glossary**.
- [ ] **You** tested it on staging and approved it.
- [ ] It's merged and checked on the live site.

---

## 8. The launch plan, phase by phase

```
Dec 21 ──── Dec 24   Phase 0  Foundation & safety
Dec 22 ──── Jan 09   Phase 1  Data model rebuild (started early; grew with full cup support)
Jan 07 ──── Jan 20   Phase 2  Data entry tools
Jan 21 ──── Feb 06   Phase 3  Fan pages
Feb 07 ──── Feb 18   Phase 4  Volunteers & launch prep
Feb 19 ──── Feb 25   🔒 FREEZE: test & fix only
Feb 26 ──── Feb 28   ⚽ KICKOFF: matchday 1
```

The order matters. The things that *must* work on matchday 1 (correct data and fast result entry) come first. If time runs short, what slips is a nice-to-have page, not your ability to record the season.

### Phase 0: Foundation & safety (21–24 Dec)

**Goal:** make the site safe and give us a solid base to build on.

- [x] **Change the admin password** (the old one was visible in public GitHub history) and generate a new secret key. *Your task: follow [operations/reset-admin-password.md](operations/reset-admin-password.md) and [operations/render-production-setup.md](operations/render-production-setup.md).*
- [x] Move secret settings out of the code into environment variables; turn off debug mode on the live site.
- [x] Production refuses to start without its real database, so it can never silently use a throwaway one.
- [x] Turn on Django's security settings (HTTPS only, secure cookies).
- [x] Convert `requirements.txt` and the backup file to UTF-8 (they're currently UTF-16, which breaks tools).
- [x] Remove or rewrite `createsuperuser.py` so it reads from environment variables.
- [x] Set up automated tests and CI on GitHub.
- [x] Set up the staging site and Neon staging database. *Your task: [operations/render-production-setup.md, step 5](operations/render-production-setup.md).*
- [x] Put the Render build settings into the repo, so deploys can be repeated by anyone.
- [x] Fix the two crash bugs (match page with a deleted player; adding a team in the admin).
- [x] Create the `docs/learn/`, `docs/learn/glossary.md` and `docs/testing/` skeletons, and rewrite the README.
- [x] *Added on 21 Dec:* split the code into one-job-per-file packages, fix **all** known bugs from the review (each with a test), add secret scanning (pre-commit hook + CI), harden `.gitignore`, and write `docs/operations/`.
- [x] *Your task:* turn on GitHub push protection ([operations/github-push-protection.md](operations/github-push-protection.md)).

**Done when:** the live site is secure, tests run automatically on every push, and staging works.

✔ **Phase 0 finished on 22 Dec 2026** (merged as pull request #1).

### Phase 1: Data model rebuild (22 Dec – 9 Jan)

**Goal:** reshape the database so it can hold everything a real matchday produces, across many seasons and competitions, without the numbers ever going wrong.

Phase 1 is built in **five branches**, each tested by you on staging before the next is merged:

| # | Branch | Contents | Status |
|---|---|---|---|
| 1 | `feature/competitions-seasons` | Competitions, seasons, clubs per season, deductions, the season switcher | Built: **test it on staging** ([test 08](testing/08-competitions-and-seasons.md)) |
| 2 | `feature/match-rebuild` | Matchweeks, cup stages and ties, venues, referees, statuses, the official score, source and verification | Next |
| 3 | `feature/player-registrations` | Which club each player was registered with, per season | |
| 4 | `feature/lineups-events` | Lineups, full events, the assist on the goal, score checks, completeness | |
| 5 | `feature/standings-engine` | Configurable tiebreakers (head-to-head), awarded results, clean sheets from lineups | |

- [x] **Competitions:** leagues and cups. Every season belongs to one competition, so cup matches never reach the league table. The PSL, Chibuku Cup and Munhumutapa Cup are set up.
- [x] **Seasons:** every match, table and stat belongs to a season, and a **season switcher** changes the whole site.
- [x] **Teams per season,** including promotion, relegation and **point deductions** (with reason and date).
- [ ] **Full cup support:** stages (groups, named rounds), one- or two-legged ties, extra time and penalty shootouts. Every format rule is a setting, because the cup formats are still being researched.
- [ ] **Matchweeks** (rounds), **venues** and **referees and match officials**.
- [ ] **Matches** get:
  - an official score typed by the admin;
  - all statuses (scheduled, live, finished, postponed, abandoned, cancelled, awarded);
  - one kickoff date and time;
  - a source link and a verification level;
  - who entered the result, and whether it is draft or published.
- [ ] **Player registrations:** which club a player belonged to, and when.
- [ ] **Lineups:** starters, substitutes and shirt numbers.
- [ ] **Full events:**
  - goals (with an optional assist and the minute, including added time like 90+3);
  - own goals;
  - penalties scored or missed;
  - yellow, second-yellow and red cards;
  - substitutions.
  - Each event stores **the club the player played for in that match**.
- [ ] **Score check:** events can be fewer than the score (flagged as incomplete) but never more.
- [ ] **New standings engine** with configurable tiebreakers, deductions and awarded results, covered by thorough tests.
- [x] Move the existing 54 matches into the 2026 season. (*Unverified* labels arrive with the verification field in branch 2.)

**Done when:** the table is provably correct in every edge case we can think of, with tests to prove it.

### Phase 2: Data entry tools (7–20 Jan)

**Goal:** make recording a matchday fast enough to publish results within minutes of full time.

- [ ] **Matchweek entry screen:** every fixture of the matchweek on one screen; type the scores, set the status, save, and it's live. Works on your phone.
- [ ] **Event and lineup entry** for a match, quick to use and checked against the score.
- [ ] **Missing-data list:** every match with gaps ("2 scorers unknown, no lineups, no referee") in one place, so you can work through it.
- [ ] **CSV import:** load matches from a spreadsheet, with every row checked and errors reported line by line. This is how most of the 2026 data will come in.
- [ ] Load the **2027 teams and the full published fixture list**.

**Done when:** you can enter a full matchweek in minutes on staging.

### Phase 3: Fan pages (21 Jan – 6 Feb)

**Goal:** the public site fans will actually use.

- [ ] **Decide the frontend technology first.** We agreed to think about this properly when we get here. The current plan is Django pages plus HTMX for launch, with Next.js later.
- [ ] **Season switcher:** pick a season and the whole site changes to it.
- [ ] **Matchday home page:** the hottest match, the latest or next matchweek, and the table.
- [ ] **Results and fixtures by matchweek.**
- [ ] **Match page:** score, events, lineups, referee, source and how complete the data is.
- [ ] **Team page** and **standings page.**
- [ ] **Stat leaders:** goals, assists, clean sheets and cards.
- [ ] **Player stats pages** and **player bio pages.**
- [ ] Remove all fake and placeholder content (the fake live-scores bar, dead links, the newsletter box that does nothing).
- [ ] Add the "unofficial / informational purposes only" notice in the footer.
- [ ] Fast on mobile data: small pages, few heavy images.

**Done when:** a fan can find any result, table or player in a few taps on a phone.

### Phase 4: Volunteers & launch prep (7–18 Feb)

**Goal:** let trusted helpers fill the data gaps, and get the site launch-ready.

- [ ] **Volunteer accounts** with roles (admin or volunteer).
- [ ] Volunteers pick tasks from the **missing-data list** and submit data, which goes into an **approval queue**. Nothing they submit goes public until you approve it.
- [ ] Friendly 404 ("page not found") and 500 ("something broke") pages.
- [ ] Basic search-engine setup (page titles and descriptions, a sitemap) so fans find us on Google.
- [ ] Connect the `.co.zw` domain; optionally add Cloudflare.

**Done when:** a volunteer can submit data and you can approve it.

### 🔒 Freeze (19–25 Feb)

No new features, only testing and fixing.

- [ ] **Matchday rehearsal on staging:** pretend it's matchday 1 and enter a full matchweek against the clock.
- [ ] Fix everything the rehearsal finds.
- [ ] Confirm database backups work by actually restoring one.

### ⚽ Kickoff (26–28 Feb)

Record matchday 1 live. 🎉

**Allowed to slip past launch if time runs out:** the transfer history screens (although the data is recorded correctly from Phase 1) and coaches and technical staff.

---

## 9. Your own track (things only you can do)

These run alongside the build:

| Task | By when | Notes |
|---|---|---|
| Change the admin password on the live site | **Phase 0 (now)** | Claude will walk you through it |
| Research the official **tiebreaker order** | Before Phase 1 ends (9 Jan) | The code makes it a setting, so your answer just fills it in |
| Research the **Chibuku Cup** and **Munhumutapa Cup** formats | When you can (before recording a cup) | Teams, groups or straight knockout, one or two legs, extra time, penalties. All settings, so nothing waits on it |
| Enter **2026 season data** | At least half by February, all of it eventually | Mostly through spreadsheets and the CSV import (Phase 2) |
| Choose usable **sports data sites** for 2026 scraping | Phase 2 | Claude researches the options and their terms of use; you decide |
| Recruit **volunteers** | Before Phase 4 | They'll need accounts in Phase 4 |
| Buy the **`.co.zw` domain** | Before Phase 4 | About $2 from a local registrar |
| Upgrade production to the **$7/month Render plan** | Before kickoff | So the site never sleeps |
| **Test** every feature on staging | Continuously | Using the guides in `docs/testing/` |

---

## 10. How a matchday will work after launch

This is the target routine that Phases 2 and 4 make possible. We'll refine it during the freeze rehearsal.

**Before the matchday**
- Fixtures are already loaded (the 2027 schedule is published). Check for any postponements and mark them.

**At full time** (all matches usually end around the same time)
1. Open the **matchweek entry screen** on your phone.
2. As each final score is posted (PSL Facebook page, club pages), type it in, set it to *Finished*, paste the source link and save. **It's live immediately.**
3. The table, home page and team pages update by themselves.

**That evening and the following days**
4. Open the **missing-data list.**
5. Add scorers, minutes, cards, lineups and referees as clubs and journalists post them.
6. Volunteers submit what they find; you approve it from the **approval queue**.
7. As sources confirm a result, raise its verification level.

**If something goes wrong** (a wrong score, an abandoned match, a walkover ruling days later)
- Edit the match, change its status or score, and note the source. The table recalculates correctly by itself. That's exactly what the Phase 1 tests guarantee.

---

## 11. Data quality rules

These rules are what make the site a source of truth.

1. **The official score wins.** The admin types it. Events (scorers etc.) add detail to it but never override it.
2. **Events can be missing, but never contradict the score.** Fewer known scorers than goals is fine and shows as incomplete. More goals than the score is blocked until it's fixed.
3. **Every match has a source and a verification level:**

   | Level | Meaning |
   |---|---|
   | Unverified | Entered but not yet checked (for example, imported from a scraped site) |
   | Single source | One trusted source, such as one Facebook post |
   | Multiple sources | Two or more sources agree |
   | Official | Confirmed by the league or the club |

4. **Gaps are shown, never hidden.** Public pages say "Scorers not yet confirmed" and never leave a blank space or a guess.
5. **History never changes by accident.** Each goal and lineup entry remembers the club the player played for *in that match*, so a transfer can't rewrite old results.
6. **Nothing fake on public pages.** No placeholder scores, no dummy names.

---

## 12. Testing: the robot's job and your job

There are two kinds of testing, and we need both.

**Automated tests (the robot).** These are small programs Claude writes that check the code. For example: *"If Dynamos beat CAPS 2–1, Dynamos get 3 points and CAPS get 0."* They run on every push through CI. They're very good at checking the maths and rules, over and over, without getting tired. The standings engine will have many of them, covering:
- ties on points;
- head-to-head;
- point deductions;
- walkovers;
- abandoned matches;
- a match changed from *Finished* back to *Postponed*.

**Your tests (the human).** You follow the test guide for each feature on staging. You catch what robots can't:
- confusing screens;
- something that's slow on your phone;
- a football rule we got wrong;
- something that just looks off.

**How to report a problem:** tell Claude three things.
1. What you did ("I marked Highlanders vs Bosso 90 as postponed").
2. What you expected ("It should disappear from the table").
3. What actually happened ("Highlanders still show 1 more game played").

A screenshot helps.

---

## 13. Risks and what we do about them

| Risk | What could happen | What we do |
|---|---|---|
| **Running out of time** | Not everything is ready by 26 Feb | Strict phase order: core data and result entry first. Pages can slip; recording the season can't. The freeze week is our buffer |
| **Scope creep** (new ideas mid-build) | The plan never finishes | New ideas go into the [Ideas inbox](#16-ideas-inbox) and get scheduled later, unless you decide one is more important than something already planned |
| **No reliable 2026 data source** | 2026 stays incomplete | Mix manual entry and scraping; the CSV import makes manual entry fast; label everything with its verification level |
| **Wrong numbers on the live site** | Fans lose trust | Thorough automated tests on the standings, staging tests before every release, and source links on every match |
| **Security problems** | Someone gets into the admin | Change the leaked password (Phase 0), keep secrets in environment variables, use HTTPS only, give volunteers limited roles |
| **Neon free-tier limits** | The database runs out of room or power | Check the limits once a full season of events and lineups is loaded; the budget leaves room to upgrade |
| **Matchday traffic spike** | The site slows down after a big derby | Lean pages, caching, optional Cloudflare in front |
| **Legal concerns** | Problems over league or club branding | A clear "unofficial, informational purposes only" notice; never imitate official channels |

---

## 14. How to bring a new idea

You'll think of new features as we build. That's good. Here's how to handle them without derailing the deadline:

1. **Write it down** in the [Ideas inbox](#16-ideas-inbox) using the template there, or just tell Claude, who will add it.
2. **We place it:**
   - *Before launch:* only if it beats something already planned on the priority list. Something else then moves out.
   - *During the 2027 season:* most good ideas land here.
   - *Later:* big projects that need the basics working first.
3. **When its turn comes,** it follows the normal [life of a feature](#5-the-life-of-a-feature-step-by-step).

---

## 15. Future features roadmap

Everything here comes **after** the core launch scope. The groups show rough timing; you decide the actual order when we get there.

### A. During the 2027 season (after launch)
- **Transfer history screens:** a player's clubs over time, with goals and appearances split per club, shown with a **split crest** (two club badges joined).
- **Coaches and technical staff:** who managed which team, and their record.
- **Disciplinary tracker:** card counts per player, and suspensions when card limits are reached (needs the league's suspension rules).
- **Head-to-head pages:** every meeting between two clubs, for settling arguments.
- **Referee pages:** matches officiated, and cards and penalties given.
- **Venue pages:** results at each stadium, and home advantage.

### B. Bigger projects (after the basics are solid)
- **Frontend move** (most likely to Next.js), to be decided when we reach it.
- **Public API:** structured data for developers, journalists and analysts, with documentation and possibly access keys. It needs more research first.
- **Seasons before 2026:** filling in the history, season by season, each with its verification level.
- **Fan crowdsourcing:** registered fans submit results and events; submissions are compared against each other and against trusted sources, and admins approve what matches. The idea needs more design work first.

### C. Analysis & insights
- Compare **team defence** across matches (goals conceded, clean sheets).
- **Per-90 stats:** goals, assists and cards per 90 minutes played (needs lineup and substitution minutes, which Phase 1 records).
- **Form guides:** trends over the last 5 or 10 matches, and home versus away.
- **Discipline analysis:** yellow and red cards by team, player and referee.
- **Records and milestones:** biggest wins, longest unbeaten runs, all-time top scorers.
- **Player comparison:** two players side by side.

### D. Reach & growth (ideas to consider)
- **Shareable result images** for WhatsApp, Facebook and X, which fans already share heavily.
- **Embeddable widgets** (a mini table or results box) that blogs and news sites can place on their pages, each linking back to us.
- **Offline-friendly / installable app (PWA):** the site can be "installed" on a phone and loads fast on poor connections.
- **Notifications** for a fan's chosen team's results.
- **Shona and Ndebele translations.**
- **Other competitions:** Division One leagues (where promoted teams come from) and the women's league. (The Chibuku Cup and Munhumutapa Cup are already part of Phase 1.)
- **Sponsor placements** done tastefully, once there's an audience.
- **Live scores:** only if reliable live information ever becomes available (it isn't today, so this is last on the list).

---

## 16. Ideas inbox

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

---

## 17. Decisions log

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
| 2026-12-21 | Tiebreakers: points, goal difference, head-to-head, goals scored (order being confirmed) and configurable per season | The research isn't finished yet |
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
