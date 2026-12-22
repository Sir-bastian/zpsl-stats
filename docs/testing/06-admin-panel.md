# Test 06 · Admin panel

> **Explains how it works:** [learn 05](../learn/05-how-pages-are-built.md) and [learn 04](../learn/04-how-match-scores-and-events-work.md)
> **Before you start:** the local site is running, and you're logged in at <http://127.0.0.1:8000/admin/>.

## A. Adding a team works (bug fix: it used to crash)

1. **Teams → Add team.** Fill in Name, City, **Founded year**, Homeground. Leave the rest empty. Save.
2. ✅ **Pass:** a green "was added successfully" message. Before this change, this page crashed.
3. ✅ The form also has an **Online** section (website, X and Instagram handles) and a **Seasons this club took part in** table. There are no table numbers on a club any more: the table is calculated live ([learn 03](../learn/03-how-the-league-table-is-calculated.md)).

## B. Lists are easier to use

- ✅ **Teams** list: columns for city and home ground; a **season** filter on the right.
- ✅ **Players** list: filter by position or team; search by name.
- ✅ **Matches** list: a **Season** column; filter by season or status; date links across the top; search by club name.
- ✅ **Competitions**, **Seasons** and **Point deductions** appear in the menu ([test 08](08-competitions-and-seasons.md) checks them).
- ✅ **Match events** list: every event, with its team, searchable by player or club.

## C. The events table on a match only offers the two teams

1. Open any match and look at the **Team** dropdown in the events table.
2. ✅ **Pass:** it lists only the home and away teams.

## D. Player search box

1. In a match's events table, click the **Player** box and type part of a name.
2. ✅ **Pass:** matching players appear, shown as "Name (Club)".

## E. Remove your test team

Delete the team you added in A (only possible while it has no players or matches).
