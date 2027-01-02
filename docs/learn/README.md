# Learning chapters

These chapters explain the code of ZPSL Stats Hub in plain English: **what** each part does, **why** it's built that way, and **how** it works. Read them in order. Each one builds on the one before.

Tricky words are explained in the [glossary](glossary.md). Each chapter has a matching **test guide** in [`docs/testing/`](../testing/) that tells you how to check the feature yourself.

| # | Chapter | What you'll understand | Test guide |
|---|---|---|---|
| 01 | [How the project is organised](01-how-the-project-is-organised.md) | The folders and files, and which one to open for which job | [01 Run the project](../testing/01-run-the-project-on-your-computer.md) |
| 02 | [Settings and keeping secrets safe](02-settings-and-keeping-secrets-safe.md) | Environment variables, `.env`, `.gitignore` and the secret scanner | [02 Secret protection](../testing/02-secret-protection.md) |
| 03 | [How the league table is calculated](03-how-the-league-table-is-calculated.md) | Points, goal difference, deductions, form, and why the table is calculated live | [03 League table](../testing/03-league-table.md) |
| 04 | [How match scores and events work](04-how-match-scores-and-events-work.md) | Goals checked against the score, own goals, unknown scorers, transfers, and validation | [04 Scores and events](../testing/04-match-scores-and-events.md) |
| 05 | [How pages are built](05-how-pages-are-built.md) | Views, templates, partials and badges | [05 Public pages](../testing/05-public-pages.md), [06 Admin panel](../testing/06-admin-panel.md) |
| 06 | [Automated tests and CI](06-automated-tests-and-ci.md) | The robot that checks the code on every push | [07 CI on GitHub](../testing/07-ci-on-github.md) |
| 07 | [Competitions and seasons](07-competitions-and-seasons.md) | Leagues and cups, seasons, promotion and relegation, point deductions, the season switcher | [08 Competitions and seasons](../testing/08-competitions-and-seasons.md) |
| 08 | [Match records](08-match-records.md) | Typed scores, statuses, sources and trust, drafts, duplicates | [09 Match records](../testing/09-match-records.md) |
