# Deploying a change to the database safely

Some branches change the **shape** of the database, not just the code. You can spot them because they add files in `stats/migrations/`. When Render deploys one, `build.sh` runs `python manage.py migrate`, which converts the **live** data to the new shape.

Migrations are tested on a copy of your data before they reach you, and again on staging. Even so, the live data is the one thing we can't recreate, so **always take a backup first**. It takes two minutes.

> **Match records (migrations 0021–0023):** if the same match was entered twice, the deploy stops with a list and the old version keeps running. Delete the extra match in the admin and deploy again.

> **Example:** `feature/competitions-seasons` adds migrations 0018–0020. They create the competitions and PSL 2026, move all clubs and matches into it, and remove the old `is_in_premier_league` tick box and stored table numbers.

## 1. Test it on staging first

1. In Render, point the **staging** service at the feature branch and deploy it.
2. Watch the deploy log. ✅ **Pass:** lines like `Applying stats.0018_competitions_and_seasons... OK` for every new migration, then the deploy finishes.
3. Work through the feature's test guide on the staging address.

The staging database (your Neon `staging` branch) is converted in this step. That's expected: it's a copy.

## 2. Take a backup of the live database (right before merging)

1. Open the **Neon** console and choose your project.
2. Go to **Branches → Create branch**.
3. Name: `backup-before-<feature>-<date>`, for example `backup-before-seasons-2027-01-03`. Parent: your **main** (production) branch. Choose **current point in time**.
4. Create it. ✅ **Pass:** the new branch appears in the list. It's an instant, independent copy of the live data as it is right now.

Neon's free plan only keeps a short restore history, which is why we make a named branch instead of relying on it.

## 3. Merge and deploy

1. On GitHub, merge the feature's pull request into `main`.
2. Render deploys production automatically. Watch its deploy log for the same `Applying … OK` lines.
3. Do a quick live check: home page, standings, one team page, one match page, and log into the admin.

## 4. If something goes wrong

**The deploy fails before it finishes.** Render keeps the previous version running, so fans see no change. Send Claude the end of the deploy log.

**The deploy finishes, but the live data looks wrong.**
1. Don't enter or edit any data.
2. In Render, roll back to the previous deploy (**Events → the last good deploy → Rollback**). This brings back the old code.
3. The old code needs the old shape of the database. In Render, set the production `DATABASE_URL` to the connection string of your **backup branch**. Then save, and Render restarts.
4. Tell Claude what you saw. Once it's fixed, we redo the steps above. Later, the backup branch can be promoted to be the main branch in Neon, or the fixed migration can be run again on main.

## 5. Tidy up

Once the live site has run happily for a few days, you can delete old backup branches in Neon. The free plan only allows a limited number of branches. Keep at least the most recent one.
