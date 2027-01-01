# Operations guides

How to run and look after the **live site**. These are step-by-step instructions for real systems (Render, Neon, GitHub), so follow them carefully.

| Guide | When you need it |
|---|---|
| [Deploying a change to the database safely](deploying-database-changes.md) | **Every time** a branch adds files in `stats/migrations/`: test on staging, back up the live database, then merge |
| [Reset the admin password](reset-admin-password.md) | You forgot the password, or it may have leaked |
| [Render production setup](render-production-setup.md) | Setting up production or staging on Render, moving hosts, and the upgrade before kickoff |
| [GitHub push protection](github-push-protection.md) | One-time: let GitHub block pushes that contain secrets (done) |
