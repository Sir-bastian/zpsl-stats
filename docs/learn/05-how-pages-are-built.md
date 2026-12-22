# 05 · How pages are built

> **Test guides:** [05 Public pages](../testing/05-public-pages.md) · [06 Admin panel](../testing/06-admin-panel.md)

## Views: short and simple

Each view (in `stats/views/`) does three things only:
1. Ask the services (or simple model filters) for data.
2. Put it in a "context", a labelled bag of data.
3. Hand the bag to a template.

```python
# stats/views/standings.py
def standings(request):
    season = selected_season(request)
    table = build_league_table(season) if season and season.is_league else []
    context = {"season": season, "table": table, "deductions": deductions_in_table(table)}
    return render(request, "stats/standings.html", context)
```

**Every page starts by asking "which season?"** (`selected_season(request)`), then only asks for that season's data. See [chapter 07](07-competitions-and-seasons.md) for how the season switcher works.

**Ready-made match filters.** Instead of typing `filter(match_status='FINISHED')` everywhere (easy to misspell), matches have ready-made filters in `stats/models/match.py`:

```python
Match.objects.in_season(season)   # only matches in one season
Match.objects.finished()          # only finished matches
Match.objects.scheduled()         # only scheduled matches
Match.objects.involving(team)     # home OR away
Match.objects.with_teams()        # load both clubs in the same database trip
```

## Templates: layouts with blanks to fill in

A template is HTML with blanks like `{{ team.name }}` that Django fills in.

- **`base.html`** is the frame of every page: menu, footer and stylesheets. Other templates say `{% extends "stats/base.html" %}` and fill in the `content` block.
- **`partials/`** holds small reusable pieces, a bit like a set piece a team rehearses once and uses every match:

| Partial | What it draws | Used on |
|---|---|---|
| `team_logo.html` | A club badge, or a grey shield if there's no badge | Every page |
| `leader_table.html` | A goals, assists or clean-sheets table | Home page |
| `match_event.html` + `event_icon.html` | One event line, such as "⚽ Ralph Kawondera 34'" | Match page |

Before, the badge code was copied into five templates, each slightly different. Now there's one, so a fix happens in one place.

## Club badges: the `logo_url` helper

Badges are image files in `stats/static/stats/images/team_logos/`. Each team stores the file name in its `logo` field. The helper in `stats/templatetags/stats_extras.py`:
1. accepts either `dynamos_fc.jpg` or `team_logos/dynamos_fc.jpg` (both formats exist in your data);
2. **checks the file really exists.** If not, it shows the grey shield and writes a warning in the logs;
3. builds the correct web address.

**Why step 2 matters (a bug found while testing):** in production mode, asking for the address of a missing file doesn't just show a broken image. It **crashes the whole page**. Your backup data has two badge names that don't match the files (`hardrock-fc_ixxnmIA.png` and `CAPS_United_logo.png`), which would have taken down the home page. Now a wrong name just shows a shield.

## The menus: a context processor

`stats/context_processors.py` gives every page three things automatically:
- **the season menu** (every season, main league first, newest first);
- **the clubs menu**: the clubs taking part in the chosen season, each linking to its team page. Add a club to a season in the admin and it appears in the menu automatically;
- **`season_query`**, the `?season=…` that links add so the chosen season stays chosen.

They're all [lazy](glossary.md#lazy): the database is only asked if the page actually shows them. The clubs list is loaded once even though the menu appears twice (desktop and phone).

(The clubs menu once listed two hardcoded names whose links went nowhere. That was fixed in Phase 0.)

## What was removed, and why

The site's value is **trust**, so nothing fake stays on a public page:

| Removed | Why |
|---|---|
| "LIVE SCORES" bar with made-up scores (DYN 1–0 CAP 75') | Fake data on a "source of truth" site. Live scores aren't realistic for now |
| Search button, "My Team", "Login / Sign Up" | They did nothing |
| Newsletter box, sponsor images (`src="#"`), social icons linking to `#` | Broken or non-working |
| "Head-to-Head", "Player Stats", "All Teams" links to `#` | Pages that don't exist yet |

**Added:** an **"independent, unofficial"** notice in the footer, saying we aren't connected to the PSL, ZIFA, Castle Lager or any club, and that badges are used for information only.

## Other page fixes

- **`base.css` now loads on every page.** It was linked with a relative path (`./stats/css/base.css`) that broke on any page below the home page. Now it uses `{% static %}`.
- **Icons now appear.** Bootstrap Icons were used everywhere but never loaded.
- **Results page headings are readable.** They were near-white text on a near-white background.
- **Home page fixture times show.** The template was formatting the *date* as a time, so it was always blank.
- **The team page layout works.** The table and squad cards are now inside the right-hand column instead of floating loose in the grid.
- **X (Twitter) and Instagram links work.** They were missing a `/`, so `twitter.com@club` became `x.com/club`, and an `@` at the start is stripped.
- **Results on the home page are clickable** and open the match page.
- **Leaderboards only list players with at least one** goal, assist or clean sheet, and the **Assists tab is real** (it said "coming soon" while the data already existed).
- **Clean sheets are counted correctly.** The old query multiplied home and away clean sheets together. Your data showed **6 instead of 2**.

## Words to know from this chapter

[Template](glossary.md#template) · [Partial](glossary.md#partial) · [Context processor](glossary.md#context-processor) · [Static files](glossary.md#static-files) · [CSS](glossary.md#css)
