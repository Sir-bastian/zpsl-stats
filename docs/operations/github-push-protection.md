# GitHub push protection

The pre-commit hook blocks secrets on **your** computer, and CI flags them after a push. GitHub's **push protection** adds a third net: GitHub itself **refuses a push** that contains a recognised secret (such as an API token), before it lands in the repository. It's free for public repositories.

## Turn it on (one time, about 1 minute)

1. Open the repository on GitHub → **Settings**.
2. In the left menu: **Security** → **Advanced Security** (on some accounts it's called *Code security and analysis*).
3. Find **Secret Protection** (or *Secret scanning*) and click **Enable**.
4. Under it, find **Push protection** and click **Enable**.

✅ **Done when:** both show as *Enabled*.

## What the three nets catch

| Net | Where | Catches |
|---|---|---|
| Pre-commit hook (gitleaks) | Your computer, before each commit | Our custom rules (Django keys, typed passwords, database URLs) plus common tokens |
| CI secret scan (gitleaks) | GitHub, after each push | The same rules, across the whole history |
| Push protection | GitHub, during the push | Well-known token formats from providers (GitHub, AWS, Google, Stripe…) |

GitHub's push protection does **not** know Django's secret key or plain passwords. That's why our own gitleaks rules matter.
