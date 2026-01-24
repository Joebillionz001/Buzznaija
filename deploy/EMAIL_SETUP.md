# Email Setup for BuzzNaija

This guide explains how to configure email so users can receive emails from your site.

## Email Flows in BuzzNaija

Currently, the app sends emails in these scenarios:

1. **Advertise Inquiry Notifications** — When someone submits an advertising inquiry via `/advertise/`, a notification email is sent to your `ADS_EMAIL` address (e.g., `ads@buzznaija.com`).
   - Triggered in: `news/views.py:advertise()`
   - Recipients: `ADS_EMAIL` env var (site admin)
   - Future: could also send a confirmation to the inquirer's email

2. **Newsletter Confirmations** (planned) — When a user subscribes to the newsletter, you can send a welcome email.
   - Currently saves subscriber but doesn't send email yet
   - Can be added to `subscribe_newsletter()` view

3. **Admin Notifications** (future) — Email admins on new comments, new posts, etc.

---

## Option 1: Local Development (Console Backend)

**Current default:** Emails print to the console instead of sending.

Useful for testing views without SMTP setup.

To see emails in the console:
```bash
export DEBUG=True
export EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
.venv/bin/python manage.py runserver
```

Emails will appear in stdout when views call `send_mail()`.

---

## Option 2: Gmail SMTP (Free, Single Account)

**Pros:** Free, reliable, familiar.
**Cons:** Limited to one Gmail account; not ideal for multiple team members.

### Setup Steps

1. **Enable "App Password" on your Gmail account:**
   - Go to [myaccount.google.com/security](https://myaccount.google.com/security)
   - Enable 2-Step Verification (if not already enabled)
   - Create an App Password for "Mail" / "Windows"
   - Copy the 16-character password

2. **Set environment variables locally (`.env`):**
   ```
   EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
   EMAIL_HOST=smtp.gmail.com
   EMAIL_PORT=587
   EMAIL_HOST_USER=your-email@gmail.com
   EMAIL_HOST_PASSWORD=xxxx xxxx xxxx xxxx
   EMAIL_USE_TLS=True
   DEFAULT_FROM_EMAIL=your-email@gmail.com
   ADS_EMAIL=your-email@gmail.com
   ```

3. **Test locally:**
   ```bash
   source .env  # load env vars
   .venv/bin/python manage.py send_test_email your-email@gmail.com
   ```

4. **For Render production:**
   - Go to Render dashboard → select your service
   - Under Environment, add the same variables
   - Redeploy

---

## Option 3: SendGrid (Free Tier, Professional)

**Pros:** Free tier (100 emails/day), professional, scalable.
**Cons:** Requires account registration.

### Setup Steps

1. **Sign up at [sendgrid.com](https://sendgrid.com)**
   - Create a free account
   - Go to **Settings** → **API Keys**
   - Create a new API key (copy it immediately)

2. **Set environment variables:**
   ```
   EMAIL_BACKEND=sendgrid_backend.SendgridBackend
   SENDGRID_API_KEY=SG.xxxxxxxxxxxxx
   DEFAULT_FROM_EMAIL=noreply@yourdomain.com
   ADS_EMAIL=ads@yourdomain.com
   ```

3. **Install the SendGrid backend package:**
   ```bash
   .venv/bin/pip install django-sendgrid-v5
   ```

4. **Add to `requirements.txt`:**
   ```
   django-sendgrid-v5
   ```

5. **Update `buzznaija_project/settings.py`** (if using SendGrid):
   ```python
   if os.environ.get("SENDGRID_API_KEY"):
       EMAIL_BACKEND = "sendgrid_backend.SendgridBackend"
   else:
       EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
   ```

6. **Test locally:**
   ```bash
   export SENDGRID_API_KEY=SG.xxxxxxxxxxxxx
   export EMAIL_BACKEND=sendgrid_backend.SendgridBackend
   .venv/bin/python manage.py send_test_email your-email@example.com
   ```

7. **For Render production:**
   - Add `SENDGRID_API_KEY` to Render environment
   - Redeploy

---

## Option 4: Resend (Free Tier, Developer-Friendly)

**Pros:** Modern, API-first, free tier (100/day), great for developers.
**Cons:** Newer service, but very reliable.

### Setup Steps

1. **Sign up at [resend.com](https://resend.com)**
   - Create account and verify email
   - Go to **API Keys** → create a new key (copy it)

2. **Install the Resend client:**
   ```bash
   .venv/bin/pip install resend
   ```

3. **Create a Django email backend for Resend:**
   - Create file: `news/email_backends.py`
   ```python
   from django.core.mail.backends.base import BaseEmailBackend
   from resend import Resend
   import os

   class ResendBackend(BaseEmailBackend):
       def __init__(self):
           self.client = Resend(api_key=os.environ.get("RESEND_API_KEY"))

       def send_messages(self, email_messages):
           sent = 0
           for message in email_messages:
               try:
                   self.client.emails.send({
                       "from": message.from_email,
                       "to": message.to,
                       "subject": message.subject,
                       "html": message.body,
                   })
                   sent += 1
               except Exception as e:
                   if not message.connection.fail_silently:
                       raise
           return sent
   ```

4. **Set environment variables:**
   ```
   EMAIL_BACKEND=news.email_backends.ResendBackend
   RESEND_API_KEY=re_xxxxxxxxxxxxx
   DEFAULT_FROM_EMAIL=noreply@yourdomain.com
   ```

5. **Add to `requirements.txt`:**
   ```
   resend
   ```

---

## Recommended for Render Free Tier

**Use SendGrid or Resend** because:
- Free tier covers moderate traffic
- No credit card required for free tier
- SMTP is not rate-limited like Gmail
- Professional support

**Avoid Gmail SMTP on Render** if you expect moderate traffic (Gmail SMTP can be slow under load and may block requests).

---

## Testing Email Setup

Once configured, run the test command:

```bash
.venv/bin/python manage.py send_test_email your-test-email@example.com
```

Expected output (success):
```
Email sent successfully!
```

Expected output (failure):
```
Failed to send email: [error message]
```

---

## Verify on Render After Deploy

1. **SSH into your Render service** (if available on your plan) or use Render Shell:
   ```bash
   # Access via Render Dashboard → select service → "Shell" tab
   python manage.py send_test_email your-email@example.com
   ```

2. **Check Render logs** for any email errors:
   - Render Dashboard → select service → "Logs" tab

3. **Test the advertise form** on your deployed site:
   - Visit `/advertise/`
   - Submit a test inquiry
   - Check your `ADS_EMAIL` inbox for the notification

---

## Future Enhancements

- **Welcome email on newsletter signup** — send confirmation to subscriber
- **Unsubscribe management** — allow users to unsubscribe via email links
- **Transactional emails** — send order confirmations, password resets, etc.
- **Bulk newsletters** — scheduled bulk emails to subscribers

---

## Troubleshooting

| Error | Cause | Solution |
|-------|-------|----------|
| "No address associated with hostname" | EMAIL_HOST is set to dummy value (smtp.example.com) | Set EMAIL_HOST to real SMTP server (gmail.com, sendgrid.net, etc.) |
| "Authentication failed" | Wrong EMAIL_HOST_USER or EMAIL_HOST_PASSWORD | Double-check credentials in env vars |
| "Connection refused" | EMAIL_PORT is wrong or firewall blocks it | For Gmail, use port 587 with TLS; for SendGrid, use port 587 or 25 |
| Email sent but not received | EMAIL_BACKEND set to console backend | Set EMAIL_BACKEND to `django.core.mail.backends.smtp.EmailBackend` or provider backend |
| "Certificate verify failed" | SSL/TLS issue | Try EMAIL_USE_TLS=True and EMAIL_PORT=587 |

---

## Quick Setup Checklist

- [ ] Choose an email provider (Gmail, SendGrid, Resend, etc.)
- [ ] Install required packages (if any) in `.venv` and add to `requirements.txt`
- [ ] Set environment variables locally (in `.env`)
- [ ] Test with `python manage.py send_test_email`
- [ ] Add environment variables to Render dashboard
- [ ] Redeploy on Render
- [ ] Test the advertise form on your deployed site
- [ ] Monitor Render logs for email errors
