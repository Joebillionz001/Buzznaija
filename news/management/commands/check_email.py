from django.core.management.base import BaseCommand
from django.conf import settings
from django.core.mail import get_connection


class Command(BaseCommand):
    help = "Check and validate email configuration"

    def handle(self, *args, **options):
        self.stdout.write("=== Email Configuration Status ===\n")

        # Check EMAIL_BACKEND
        backend = settings.EMAIL_BACKEND
        self.stdout.write(f"EMAIL_BACKEND: {backend}")

        if "console" in backend.lower():
            self.stdout.write(
                self.style.WARNING("⚠️  Console backend active — emails print to stdout only")
            )
        elif "smtp" in backend.lower():
            self.stdout.write(self.style.SUCCESS("✓ SMTP backend configured"))
            self.stdout.write(f"EMAIL_HOST: {settings.EMAIL_HOST}")
            self.stdout.write(f"EMAIL_PORT: {settings.EMAIL_PORT}")
            self.stdout.write(f"EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
            self.stdout.write(
                f"EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}"
            )
        elif "sendgrid" in backend.lower():
            self.stdout.write(self.style.SUCCESS("✓ SendGrid backend configured"))
        elif "resend" in backend.lower():
            self.stdout.write(self.style.SUCCESS("✓ Resend backend configured"))
        else:
            self.stdout.write(self.style.WARNING(f"? Unknown backend: {backend}"))

        # Check DEFAULT_FROM_EMAIL
        self.stdout.write(f"\nDEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")

        # Check ADS_EMAIL
        ads_email = getattr(settings, "ADS_EMAIL", None)
        self.stdout.write(f"ADS_EMAIL: {ads_email}")

        # Try to get a connection
        self.stdout.write("\n=== Attempting Connection ===")
        try:
            connection = get_connection()
            connection.open()
            self.stdout.write(self.style.SUCCESS("✓ Connection successful"))
            connection.close()
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"✗ Connection failed: {str(e)}")
            )

        self.stdout.write("\n=== Next Steps ===")
        self.stdout.write("1. Run: python manage.py send_test_email your-email@example.com")
        self.stdout.write("2. Check your inbox for the test email")
        self.stdout.write("3. For Render, set EMAIL_* env vars in the Render dashboard")
