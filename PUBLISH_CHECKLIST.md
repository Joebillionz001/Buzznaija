Publish checklist — BuzzNaija

1) Environment
- Create `.env` from `.env.example` and fill values.
- Set `SECRET_KEY`, `DATABASE_URL`, `ALLOWED_HOSTS`, and `DEBUG=False`.

2) Security
- Ensure `DEBUG=False`.
- Set `SECURE_SSL_REDIRECT=True` and HSTS (`SECURE_HSTS_SECONDS` >= 31536000) if serving over HTTPS.
- Use strong superuser credentials; consider 2FA for admin.
- Limit admin access by IP or use a separate admin hostname.

3) Static & Media
- Configure S3 or Cloudinary for media if serving large files; set `USE_S3` or `USE_CLOUDINARY`.
- Run:
  python manage.py collectstatic --noinput
- Ensure `STATIC_ROOT` and (if using local media) `MEDIA_ROOT` are writable by the application user.

4) Database
- Use a production-grade DB (Postgres). Set `DATABASE_URL`.
- Create backups and snapshot strategy.
- Run migrations:
  python manage.py migrate

5) Email & Notifications
- Configure SMTP for `EMAIL_*` env vars.
- Set `ADS_EMAIL` to the correct contact.
- (Optional) configure `SENTRY_DSN` for error monitoring.

6) Application server
- Use Gunicorn (systemd) + Nginx (static/media reverse proxy).
- Update `deploy/gunicorn.service` with correct paths and user; enable and start.

7) TLS
- Use Certbot or other provider to obtain certificates and configure Nginx.

8) Monitoring & Logs
- Configure logging, rotate logs, add uptime checks.
- Configure Sentry or another error tracker.

9) Testing & QA
- Run `python manage.py test`.
- Do a staging deploy and smoke-test key flows (posting, uploads, advertise form, newsletter subscription).

10) Performance
- Consider Redis caching for templates and DB query caching.
- Use a CDN for static assets.

11) Go-live tasks
- Start with a maintenance window.
- Run `collectstatic`, `migrate`, restart services.
- Verify site on production domain and complete smoke tests.

12) Post-launch
- Monitor error reporting and server metrics closely for first 24-72 hours.
