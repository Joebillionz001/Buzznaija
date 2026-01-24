from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Test saving a small file to the configured DEFAULT_FILE_STORAGE (local, S3, Cloudinary)."

    def handle(self, *args, **options):
        test_path = "test_uploads/storage_test.txt"
        content = ContentFile(b"This is a storage test file.")
        try:
            if default_storage.exists(test_path):
                default_storage.delete(test_path)
            saved_name = default_storage.save(test_path, content)
            url = default_storage.url(saved_name)
            self.stdout.write(
                self.style.SUCCESS(f"Successfully saved test file: {saved_name}")
            )
            self.stdout.write(f"Accessible at: {url}")
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"Failed to save test file: {e}"))
