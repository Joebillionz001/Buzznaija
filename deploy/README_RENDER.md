# Deploying to Render (free tier) — quick notes

Key considerations for Render free:
- The filesystem is ephemeral and not suitable for storing user uploads; configure external storage (S3 or Cloudinary) and set `USE_S3` or `USE_CLOUDINARY` env var in Render.
- Use a managed database (set `DATABASE_URL`) — do not rely on SQLite in production.
- Set `SECRET_KEY`, `ALLOWED_HOSTS`, and email env vars in Render's dashboard environment settings.

Recommended Render settings (Environment Variables):
- `SECRET_KEY` — your Django secret
- `DATABASE_URL` — e.g. postgres://user:pass@host:port/dbname
- `ALLOWED_HOSTS` — comma-separated hostnames (optional; Render sets `RENDER_EXTERNAL_HOSTNAME` automatically)
- `USE_S3` or `USE_CLOUDINARY` and provider credentials
- `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`
- `ADS_EMAIL` — where advertise inquiries are sent

Render build & start commands:
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn buzznaija_project.wsgi --log-file -`
- Release command (runs on deploy): `python manage.py migrate --noinput && python manage.py collectstatic --noinput`

Important post-deploy checks:
1. Verify migrations applied (Render releaseCommand runs them automatically if set).
2. Verify `collectstatic` ran and static files are available (or configure S3 as STATIC storage).
3. Verify media uploads save to S3/Cloudinary by running `python manage.py test_storage` (requires credentials set).
4. Send a test email with `python manage.py send_test_email someone@example.com` (requires SMTP credentials).

Notes:
- On free plan Render may sleep inactive services; consider this for scheduled tasks or background workers.
- If you use the free PostgreSQL add-on on Render, ensure DATABASE_URL is set and you migrate the DB.
