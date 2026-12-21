# Test 04 · Match scores and events

> **Explains how it works:** [learn 04](../learn/04-how-match-scores-and-events-work.md)
> **Before you start:** the local site is running with your backup data, and you're logged in to the admin.

Use a **finished match** for these tests. In the admin go to **Matches**, filter by *Finished*, and open one. Keep the match page (`/match/<number>/`) open in another tab.

## A. A normal goal

1. In the events table at the bottom, add: Event type **Goal**, Minute **20**, pick a **player from the home team**, leave **Team** empty. Save.
2. ✅ **Pass:** the home score goes up by 1. Reopen the event: **Team** is filled in automatically with the player's club.

## B. An own goal counts for the other side

1. Add: **Own Goal**, minute **55**, a player from the **away** team. Save.
2. ✅ **Pass:** the **home** score goes up by 1. On the public match page the own goal is in the **home** column with **(OG)**.

## C. A goal with an unknown scorer

1. Add: **Goal**, minute **70**, **no player**, Team = the away team. Save.
2. ✅ **Pass:** the away score goes up by 1. The match page shows *Unknown player*. No crash.

## D. Validation messages

| Try this | ✅ Expected message |
|---|---|
| Event with **no player and no team** | "Choose the player, or at least the team, for this event." |
| A player from a club **not in this match**, team left empty | "… currently plays for …, who are not in this match. Choose the team they played for in this match." |
| Minute **0** or **150** | A message saying the value must be between 1 and 130 |
| In a match, set **Away team = Home team** | "A team can't play against itself." |

❌ **Fail:** the event saves anyway, or you get a yellow Django error page.

## E. Deleting a goal lowers the score

1. Tick **Delete** on the goal you added in A. Save.
2. ✅ **Pass:** the home score goes down by 1, and the table updates.

## F. Clean up

Delete the test events you added, or reload your backup into a fresh local database ([test 01, section C](01-run-the-project-on-your-computer.md)).
