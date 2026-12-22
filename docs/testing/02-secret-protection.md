# Test 02 · Secret protection

> **Explains how it works:** [learn 02](../learn/02-settings-and-keeping-secrets-safe.md)
> **Before you start:** finish [test 01, section A](01-run-the-project-on-your-computer.md).

## A. A commit containing a password is blocked

1. Create a throwaway file with a fake password:
   ```bash
   echo 'User.objects.create_superuser("x", "x@example.com", "FakePass123")' > leak_test.py  # gitleaks:allow
   git add leak_test.py
   git commit -m "this should be blocked"
   ```
   The `# gitleaks:allow` note tells the scanner that this line *in the guide* is a deliberate fake example. It's a shell comment, so it is **not** written into `leak_test.py`, and that file still gets caught. Only ever use this note on fake examples in documentation.
2. ✅ **Pass:** you see `gitleaks (secret scan of staged changes)....Failed`, then `RuleID: hardcoded-password-in-call`, and **no commit is made** (`git log -1` still shows the previous commit).
   ❌ **Fail:** the commit goes through. **Undo it at once** with `git reset --soft HEAD~1` and tell Claude.
3. Clean up:
   ```bash
   git rm --cached leak_test.py && rm leak_test.py
   ```

## B. Private files are ignored by git

```bash
echo "SECRET_KEY=test" > .env
touch db.sqlite3
git status
```

✅ **Pass:** neither `.env` nor `db.sqlite3` (nor `zpsl_backup.json`) appears in the list.
❌ **Fail:** any of them is listed as a new file.

Clean up: `rm .env` (keep `db.sqlite3` if you did test 01).

## C. Production refuses to start without its secrets

```bash
DJANGO_SETTINGS_MODULE=zpsl.settings.production python manage.py check
```

✅ **Pass:** the error ends with `The SECRET_KEY environment variable is not set. Production refuses to start without it…`
❌ **Fail:** `System check identified no issues`. That would mean production starts without a key.

## D. The whole history scans clean

```bash
gitleaks git --no-banner --redact .
```

✅ **Pass:** `no leaks found`. The three old leaks are listed in `.gitleaksignore` because they're being changed, not hidden.
