# 08 · Match records

> **Test guide:** [09 Match records](../testing/09-match-records.md)
> **Code:** [`stats/models/match.py`](../../stats/models/match.py) · [`stats/models/match_source.py`](../../stats/models/match_source.py) · [`stats/services/sources.py`](../../stats/services/sources.py)

A match record is everything the site knows about one match: who, when, the score, and how we know.

## The score is typed, and it is the truth

The admin types the full-time score, and the half-time score if it's known. The table uses the typed score, even when nobody knows who scored.

**An empty score is not 0–0.** A match next Saturday has no score yet, so its boxes stay empty. A 0–0 draw has two zeros typed in. Before, both looked the same in the database.

## Matchweek

The **matchweek** is the league round, such as 5. If Dynamos v Highlanders from matchweek 5 is postponed to July, it still belongs to matchweek 5.

## What each status does

| Status | Score | In the table? | Goals count for players? |
|---|---|---|---|
| Scheduled | None | No | No |
| Live | If known | No | No |
| Finished | Required | Yes | Yes |
| Postponed | None | No | No |
| Cancelled | None, and a reason is required | No | No |
| Abandoned | If known | Only if **Score stands** is ticked | Same |
| Awarded | The league's score, and the ruling is required | Yes | No |

**Awarded, by example:** Dynamos beat CAPS United 1–0, then the league finds an ineligible player and awards CAPS a 3–0 win. Choose *Awarded*, type 0–3, and write the ruling. CAPS get the three points. The Dynamos goal leaves the top-scorer list, and fans see the ruling on the match page. The goal and the old 1–0 (typed in "score on pitch") stay in our records, in case the ruling changes again.

These rules live in two filters in `match.py`: `counts_in_table()` and `played_to_a_result()`. Every page uses them, so the table and the top scorers can't follow different rules.

## Sources, and how far to trust a score

A **source** says where a fact came from: a name, a link, and what it covers (score, scorers or lineups). The PSL page usually gives only the score, and a club's post may name the scorers, so one match can have several.

The site works out the [trust level](glossary.md#trust-level) from the sources that cover the **score**:

| Sources for the score | Fans see |
|---|---|
| None | Unverified |
| One | Single source |
| Two or more | Multiple sources |
| Any marked official (the league itself) | Official |

**Why not let the admin choose the level?** Someone could pick "Official" and forget the link. Working it out means the label always matches the list.

A **new** published result must have a source, and so must a changed score. Matches entered before sources existed can still be edited, and they show as Unverified.

## Drafts

Untick **Published** and the match becomes a [draft](glossary.md#draft). Fans can't open it, and no table or player number counts it.

## Mistakes the site refuses

| Mistake | Where it's checked |
|---|---|
| The same home and away clubs twice in one season | `Match` and the database |
| A finished match without a score | `Match` and the database |
| A match that hasn't kicked off marked finished, live or abandoned | `Match.clean()` |
| Only one club's score typed | `Match.clean()` |
| A half-time score higher than full time | `Match.clean()` |
| A postponed match with a score | `Match.clean()` |
| More goals recorded than the score | The admin forms, using `goal_problems()` |

An abandoned or cancelled match may be played again, so those two don't count as duplicates.

## Moving the old matches across

Three [migrations](glossary.md#migration) do it, like the season move in [chapter 07](07-competitions-and-seasons.md):

1. **`0021`** adds the new boxes, all optional.
2. **`0022`** keeps every finished score exactly as it was. Fixtures get an empty score instead of a meaningless 0–0. If a match was entered twice, it **stops and lists the doubles**, and nothing changes.
3. **`0023`** switches on the two database rules.

**One thing only you can check:** under the old system, a finished match with no goals entered was stored as 0–0, whatever really happened. The site can't tell those from real 0–0 draws. In the admin, **Matches → Needs checking → 0-0 with no source or events** lists them.

## Words to know from this chapter

[Draft](glossary.md#draft) · [Trust level](glossary.md#trust-level) · [Database constraint](glossary.md#database-constraint) · [Migration](glossary.md#migration) · [Validation](glossary.md#validation)
