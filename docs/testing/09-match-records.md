# Test 09 · Match records

> **Explains how it works:** [learn 08](../learn/08-match-records.md)
> **Before you start:** the branch is deployed to **staging** and you're logged in to its admin. Follow [Deploying a change to the database safely](../operations/deploying-database-changes.md), section 1.
> **Time:** about 30 minutes.

## A. The old matches came across

1. Read the staging deploy log.
   ✅ **Pass:** `Applying stats.0021… OK`, `0022… OK` and `0023… OK`.
   ❌ **Fail:** "These matches are entered more than once", with a list. Delete the extra ones in the staging admin, then deploy again. The live admin needs the same clean-up before the merge.
2. Compare the staging table with the live site's table.
   ✅ **Pass:** every club has the same numbers.
3. Open an old result on the site.
   ✅ **Pass:** the same score as before, and **Score: Unverified** underneath.
4. In the admin, open **Matches → Needs checking → 0-0 with no source or events**.
   Check each one: was it really 0–0? If not, type the right score and add its source.

## B. A win with no scorers (the big fix)

1. **Matches → Add match.** Pick two clubs that haven't met at this home side this season, matchweek `5`, and any past date. Status **Finished**, score **2–1**, half-time **1–0**.
2. Save **without** a source.
   ✅ **Pass:** refused: "Add the source of this score, or untick Published to save it as a draft."
3. Add a source: name `PSL Facebook page`, tick **Official** and **Score**. Save.
   ✅ **Pass:** the home club gains **3 points** in the table. The match page shows 2 - 1, Half-time 1 - 0, Matchweek 5, *0 of 3 scorers known* and **Official**.

## C. Mistakes are refused

Try each one on a new match. Nothing should be saved.

| Try this | ✅ Expected message |
|---|---|
| The same two clubs again, same home side | "This match is already recorded…" |
| Tomorrow's date, status Finished | "This match hasn't kicked off yet…" |
| Status Finished, no score | "Type the full-time score for both clubs." |
| Only the home score | "Type the full-time score for both clubs, or leave both empty." |
| Full-time 1–0, half-time 2–0 | "The half-time score can't be higher…" |
| Status Cancelled, no reason | "Write the reason or ruling…" |

## D. A draft stays hidden

1. Open the match from part B, untick **Published** and save.
   ✅ **Pass:** the 3 points are gone, and its page says *Not Found*.
2. Tick it again and save. ✅ **Pass:** everything is back.

## E. Postponed

1. Change a scheduled match to **Postponed**, with the reason `Waterlogged pitch`.
   ✅ **Pass:** Results & Fixtures lists it under **Postponed and cancelled** with the reason. The table doesn't change.

## F. Overturned by the league

1. On the match from part B, add one goal with a **player**. Save. Note that player's total under Player Leaders.
2. Change the status to **Awarded by the league**, the score to **0–3**, score on pitch to **2–1**, and the reason to `Practice ruling`. Save.
   ✅ **Pass:** the away club now has the 3 points. The match page shows 0 - 3 and the ruling, without the goal. The player's total went down by 1.

## G. Clean up

Delete the practice matches.
