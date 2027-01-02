# Test guides

Step-by-step checks for **you, the tester**. Each guide says exactly what to do, what you should see, and what a failure looks like. The matching explanation of *how* each feature works is in [`docs/learn/`](../learn/).

| # | Guide | Checks | Explained in |
|---|---|---|---|
| 01 | [Run the project on your computer](01-run-the-project-on-your-computer.md) | Setup, test suite, local site | [learn 01](../learn/01-how-the-project-is-organised.md) |
| 02 | [Secret protection](02-secret-protection.md) | The commit block, `.gitignore`, production refusing weak settings | [learn 02](../learn/02-settings-and-keeping-secrets-safe.md) |
| 03 | [League table](03-league-table.md) | Points, order, form, the table following every edit | [learn 03](../learn/03-how-the-league-table-is-calculated.md) |
| 04 | [Match scores and events](04-match-scores-and-events.md) | Goals checked against the score, own goals, unknown scorers | [learn 04](../learn/04-how-match-scores-and-events-work.md) |
| 05 | [Public pages](05-public-pages.md) | Every page on a phone and a desktop | [learn 05](../learn/05-how-pages-are-built.md) |
| 06 | [Admin panel](06-admin-panel.md) | Adding teams, matches and events | [learn 05](../learn/05-how-pages-are-built.md) |
| 07 | [CI on GitHub](07-ci-on-github.md) | The green tick / red cross on GitHub | [learn 06](../learn/06-automated-tests-and-ci.md) |
| 08 | [Competitions and seasons](08-competitions-and-seasons.md) | The 2026 data move, the season menu, setting up 2027, deductions, cups | [learn 07](../learn/07-competitions-and-seasons.md) |
| 09 | [Match records](09-match-records.md) | Typed scores, statuses, sources, drafts, duplicates, the old matches | [learn 08](../learn/08-match-records.md) |

## How to report a problem

Tell Claude three things (a screenshot helps):
1. **What you did**, for example "I changed Dynamos vs CAPS from Finished to Scheduled".
2. **What you expected**, for example "Dynamos' Played should go down by 1".
3. **What happened**, for example "It stayed at 3".
