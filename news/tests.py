from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.utils import timezone

from .models import AdvertInquiry, Post


class UploadValidatorsTest(TestCase):
    def setUp(self):
        self.base_data = {
            "title": "Test Post",
            "content": "Content",
            "short_description": "desc",
            "post_url": "https://example.test/post1",
            "category": "Business",
            "published_at": timezone.now(),
        }

    def test_video_extension_rejected(self):
        bad_file = SimpleUploadedFile("bad.txt", b"hello world")
        p = Post(**self.base_data)
        p.video = bad_file
        with self.assertRaises(ValidationError):
            p.full_clean()

    def test_video_size_rejected(self):
        # create dummy content larger than MAX_UPLOAD_SIZE
        large = b"0" * (getattr(settings, "MAX_UPLOAD_SIZE", 50 * 1024 * 1024) + 1)
        big_video = SimpleUploadedFile("big.mp4", large)
        p = Post(**self.base_data)
        p.video = big_video
        with self.assertRaises(ValidationError):
            p.full_clean()

    def test_valid_video_allowed(self):
        small = b"0" * 1024
        video = SimpleUploadedFile("clip.mp4", small, content_type="video/mp4")
        p = Post(**self.base_data)
        p.video = video
        # should not raise
        p.full_clean()


class AdvertInquiryTest(TestCase):
    def test_create_inquiry(self):
        ai = AdvertInquiry.objects.create(
            name="Alice", company="Co", email="a@b.com", message="Hello"
        )
        self.assertIsNotNone(ai.pk)
