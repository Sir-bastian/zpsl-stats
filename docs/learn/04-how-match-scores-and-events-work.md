# 04 · How match scores and events work

> **Test guide:** [04 Match scores and events](../testing/04-match-scores-and-events.md)
> **Code:** [`stats/services/scoring.py`](../../stats/services/scoring.py) · [`stats/models/match_event.py`](../../stats/models/match_event.py)

The admin types the official score ([chapter 08](08-match-records.md)). **Events add detail and never change the score.** They are checked against it.

## What a match event is

A **match event** is one thing that happened in a match: a goal, penalty, own goal, yellow card, red card, assist or substitution. Each event records:
- **match:** which match;
- **event type:** goal, card, and so on;
- **minute:** 1 to 130 (anything else is rejected);
- **player:** who did it (optional, because sometimes we don't know);
- **team:** the club the player played for **in this match** (new).

## Who gets the goal?

`scoring_side()` decides which side each goal belongs to:

| Event type | Counts for |
|---|---|
| Goal | The event's team |
| Penalty | The event's team |
| Own goal | The **other** team |
| Cards, assists, substitutions | Nobody (they don't change the score) |

## Checking the goals against the score

`goal_problems()` compares the goals with the typed score. Say Dynamos beat CAPS United **2–1**:

| Goals recorded | Allowed? |
|---|---|
| None | Yes. The page says "0 of 3 scorers known" |
| One for Dynamos | Yes. "1 of 3 scorers known" |
| Two for CAPS United | **No.** The score gives them only 1, so one of the two is wrong |

If the half-time score is known, goals up to minute 45 must fit it too. At 1–0 by half-time, Dynamos can't have two goals before minute 45.

**Why not count the score from the goals?** The site used to. A 2–1 win saved without scorers then became a 0–0 draw, and Dynamos lost two points in our table. Scorers are often unknown, but the score almost never is, so the score has to come first.

## Why each event now stores its own team

**Old way:** the score was worked out from **`player.team`**, the club the player is at *now*.

**The problem:** imagine a Dynamos striker scores against CAPS in March, then transfers to CAPS in July. If anyone later edits *any* event in that March match, the code looks at the striker's club, sees "CAPS", and the March goal **flips to CAPS**. History gets rewritten.

**New way:** each event stores `team`, the club the player represented **in that match**. It's filled in automatically from the player when the event is first saved, and it never changes after that. Old results stay exactly as they were. A test called `test_transfer_does_not_move_old_goals` proves it.

**Existing events:** a one-off data migration (`0017_fill_event_teams.py`) filled in `team` for every event already in the database, using each player's current club. That's correct today because no recorded player has transferred yet.

**Loading an old backup file:** a backup made before this change has no `team` on its events. After `loaddata`, run `python manage.py recalculate_standings`: it fills in the missing teams (the same way). The table itself needs no recount, because it is calculated live ([chapter 03](03-how-the-league-table-is-calculated.md)).

## Goals with an unknown scorer

ZPSL scorers are often never posted. You can now record a goal **without a player**: leave the player empty and choose the team. It is checked against the score like any other goal. On the match page it shows as *Unknown player*.

**Bug fixed:** before, an event with no player crashed the whole match page (a "500 error"), because the page tried to read the missing player's club.

## Checks that stop bad data (validation)

**Validation** means checking data *before* saving it, and showing a clear message if it's wrong. These checks live on the models, so they apply everywhere (the admin today, volunteer screens later):

| Check | Message you'd see |
|---|---|
| Event with no player **and** no team | "Choose the player, or at least the team, for this event." |
| Team isn't one of the two teams in the match | "This team is not playing in this match." |
| Player's **current** club isn't in this match, and no team chosen | "X currently plays for Y, who are not in this match. Choose the team they played for in this match." |
| Minute below 1 or above 130 | Django's standard "must be between" message |
| A team playing itself | "A team can't play against itself." The database itself also refuses it. |

**Why the third check works this way:** when you enter old 2026 matches, a player may have moved clubs since. The message tells you to pick the club they played for *then*. Once you choose it, the event saves.

## How the match page splits events into two columns

`events_by_side()` puts each event in the home or away column:
- Normal events go on their **team's** side.
- **Own goals go on the side that benefited** (the scoreboard side) and show **"(OG)"**. That's how most football sites display them.

A finished match with no events says **"Match events not yet confirmed."** That's honest, not blank.

## Words to know from this chapter

[Match event](glossary.md#match-event) · [Validation](glossary.md#validation) · [Data migration](glossary.md#data-migration) · [500 error](glossary.md#500-error) · [Foreign key](glossary.md#foreign-key)
