from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Send a test email using current email settings. Usage: manage.py send_test_email recipient@example.com"

    def add_arguments(self, parser):
        parser.add_argument(
            "recipient", nargs="?", help="Recipient email address (optional)."
        )

    def handle(self, *args, **options):
        recipient = (
            options.get("recipient")
            or getattr(settings, "ADS_EMAIL", None)
            or "test@example.com"
        )
        subject = "BuzzNaija test email"
        message = "This is a test email from the BuzzNaija application."
        from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@buzznaija.com")
        try:
            send_mail(subject, message, from_email, [recipient], fail_silently=False)
            self.stdout.write(
                self.style.SUCCESS(f"Successfully sent test email to {recipient}")
            )
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"Failed to send email: {e}"))
