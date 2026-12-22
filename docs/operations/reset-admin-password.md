# Reset the admin password

**Why now:** the original admin password was written into `createsuperuser.py` and is still readable in the public git history (commit `6ae1587`). Setting a new password makes the old one useless. You don't need to know the old password to do this.

**How:** Render's free plan has no shell, so you run Django's password command **on your own computer**, pointed at the live database on Neon for just that one command.

> ⚠️ For the next few minutes your terminal talks to the **live** database. Run only the commands below, and **never** run `migrate` or `loaddata` while connected.

## 1. Check where the live database is

1. Log in to **Render** → your web service → **Environment**.
2. Look at `DATABASE_URL`. If the address contains `neon.tech`, the database is on Neon. Carry on.
   (If it's something else, such as a Render database, use that connection string in step 2 instead.)

## 2. Copy the connection string from Neon

1. Log in to **Neon** (<https://console.neon.tech>) → your project.
2. Click **Connect** (or *Connection details*), choose the **main / production** branch, and copy the connection string. It starts with `postgresql://`.
   Don't paste it anywhere except the terminal in step 3: it contains the database password.

## 3. Change the password from your computer

Open a WSL terminal in the project folder:

```bash
cd ~/projects/zpsl-stats
source .venv/bin/activate

# Paste the connection string when asked. Nothing shows while you paste. Press Enter.
read -rs DATABASE_URL && export DATABASE_URL

# See which admin accounts exist (in case the username isn't what you remember)
python manage.py shell -c "from django.contrib.auth import get_user_model as U; print(list(U().objects.filter(is_superuser=True).values_list('username', flat=True)))"

# Set a new password for that username (you'll type it twice; nothing shows while typing)
python manage.py changepassword sirbastian

# Disconnect from the live database
unset DATABASE_URL
```

**Choose a strong password:** at least 12 characters, not used anywhere else. Store it in a password manager (Bitwarden is free, for example).

✅ **Done when:** the terminal says `Password changed successfully for user 'sirbastian'`, and you can log in at `https://zpsl-stats.onrender.com/admin/` with the new password.

## Why `read -rs`?

`read -rs` puts the connection string into the terminal's memory without showing it on screen, and without saving it in your command history. If you typed `DATABASE_URL=postgresql://…` directly, the database password would be stored in `~/.bash_history`.

## If you'd rather set the password from scratch on a fresh database

Set `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL` and `DJANGO_SUPERUSER_PASSWORD` in Render's environment. `build.sh` then creates the account on the next deploy, **only if it doesn't already exist**.
