Deployment checklist (minimal)

1. Create a system user and clone the repo to `/home/youruser/Desktop/Buzznaija`.
2. Copy `.env.example` to `.env` and fill values.
3. Create & activate virtualenv, install requirements:

   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt

4. Collect static and apply migrations:

   python manage.py collectstatic --noinput
   python manage.py migrate

5. Configure Gunicorn systemd service:
   - Edit `deploy/gunicorn.service` replacing `youruser` with your account.
   - Enable and start service:

   sudo systemctl daemon-reload
   sudo systemctl enable --now gunicorn

6. Configure Nginx:
   - Copy `deploy/nginx.conf` to `/etc/nginx/sites-available/buzznaija` and adjust paths and `server_name`.
   - Create symlink to `sites-enabled` and test nginx config:

   sudo ln -s /etc/nginx/sites-available/buzznaija /etc/nginx/sites-enabled
   sudo nginx -t
   sudo systemctl restart nginx

7. (Optional) Configure HTTPS using Certbot.
8. Set up backups, monitoring, and log rotation.

Certbot (Let's Encrypt) quick steps
- Install certbot and the nginx plugin (Ubuntu/Debian):

   sudo apt update
   sudo apt install certbot python3-certbot-nginx

- Obtain and install a certificate (replace example.com):

   sudo certbot --nginx -d example.com -d www.example.com

- Set up automatic renewal (certbot sets a cron timer/systemd timer by default). Test renewal:

   sudo certbot renew --dry-run

Notes:
- For media files, configure S3 or Cloudinary and set `USE_S3` or `USE_CLOUDINARY` in `.env`.
- Ensure environment variables are available to the systemd service (via `EnvironmentFile` or exported in service file).

S3 setup (brief):

1. Ensure `USE_S3=True` in your `.env`.
2. Set `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_STORAGE_BUCKET_NAME`, and optionally `AWS_S3_REGION_NAME`.
3. Install `django-storages[boto3]` and `boto3` (already in `requirements.txt`).
4. Confirm `DEFAULT_FILE_STORAGE` is `storages.backends.s3boto3.S3Boto3Storage` when `USE_S3=True` (settings.py handles this).

Cloudinary setup (brief):

1. Ensure `USE_CLOUDINARY=True` in `.env`.
2. Set `CLOUDINARY_URL` to the value provided by Cloudinary (format: `cloudinary://API_KEY:API_SECRET@CLOUD_NAME`).
3. Install `django-cloudinary-storage` and `cloudinary` (already in `requirements.txt`).
4. Confirm `DEFAULT_FILE_STORAGE` is `cloudinary_storage.storage.MediaCloudinaryStorage` when `USE_CLOUDINARY=True`.

Systemd tips:
- Use an `EnvironmentFile=/home/youruser/Desktop/Buzznaija/.env` in your `gunicorn.service` so secrets are loaded into the service environment.
- Make sure the service user has write access to the `media/` and `staticfiles/` folders if not using external storage.

Post-deploy tests
- Send a test email (after populating SMTP env vars):

   source .venv/bin/activate
   python manage.py send_test_email you@yourdomain.com

- Test storage (local or external):

   python manage.py test_storage

Check output for success messages and URLs to verify uploads.
