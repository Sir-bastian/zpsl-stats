# Test 04 · Match scores and events

> **Explains how it works:** [learn 04](../learn/04-how-match-scores-and-events-work.md)
> **Before you start:** the local site is running with your backup data, and you're logged in to the admin.

In the admin, open a **finished match**. For these tests give it the score **2–1** and a source, and remove any events. Keep its public page open in another tab.

## A. A normal goal

1. In the events table, add: **Goal**, minute **20**, a **player from the home team**, **Team** empty. Save.
2. ✅ **Pass:** the score is still 2–1. The match page shows the scorer and *1 of 3 scorers known*. Reopen the match: **Team** is filled in with the player's club.

## B. An own goal counts for the other side

1. Add: **Own Goal**, minute **55**, a player from the **away** team. Save.
2. ✅ **Pass:** on the match page it is in the **home** column with **(OG)**.

## C. A goal with an unknown scorer

1. Add: **Goal**, minute **70**, **no player**, Team = the away team. Save.
2. ✅ **Pass:** the match page shows *Unknown player*, and the known scorers stay at 2 of 3.

## D. Validation messages

| Try this | ✅ Expected message |
|---|---|
| Event with **no player and no team** | "Choose the player, or at least the team, for this event." |
| A player from a club **not in this match**, team left empty | "… currently plays for …, who are not in this match. Choose the team they played for in this match." |
| Minute **0** or **150** | A message saying the value must be between 1 and 130 |
| In a match, set **Away team = Home team** | "A team can't play against itself." |

❌ **Fail:** the event saves anyway, or you get a yellow Django error page.

## E. One goal too many

1. Add another **Goal** for the home team. Save.
2. ✅ **Pass:** refused, with "… have 3 goal(s) recorded, but the score gives them 2. Correct the score, or the goals."

## F. Clean up

Delete the test events you added, or reload your backup into a fresh local database ([test 01, section C](01-run-the-project-on-your-computer.md)).
