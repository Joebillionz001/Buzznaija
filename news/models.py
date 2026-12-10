from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse

CATEGORY_CHOICES = [
    ("Entertainment", "Entertainment"),
    ("Sports", "Sports"),
    ("Politics", "Politics"),
    ("Business", "Business"),
    ("Technology", "Technology"),
    ("World", "World"),
]


def validate_video_size(value):
    """Validate uploaded video does not exceed settings.MAX_UPLOAD_SIZE."""
    try:
        size = value.size
    except Exception:
        return
    if hasattr(settings, "MAX_UPLOAD_SIZE") and size > settings.MAX_UPLOAD_SIZE:
        raise ValidationError(
            f"Video file too large (max {settings.MAX_UPLOAD_SIZE} bytes)."
        )


class Post(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField()
    short_description = models.TextField(blank=True)
    image_url = models.URLField(max_length=500, blank=True, null=True)
    image = models.ImageField(
        upload_to="post_images/",
        blank=True,
        null=True,
        help_text="Recommended: JPG/PNG. Max recommended size: 5MB.",
    )
    video = models.FileField(
        upload_to="post_videos/",
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(allowed_extensions=["mp4", "webm", "mov"]),
            validate_video_size,
        ],
        help_text="Accepted formats: mp4, webm, mov. Max size controlled via MAX_UPLOAD_SIZE setting.",
    )
    post_url = models.URLField(max_length=500, unique=True)  # To avoid duplicate posts
    category = models.CharField(
        max_length=50, choices=CATEGORY_CHOICES, default="Entertainment"
    )
    published_at = models.DateTimeField()
    view_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("post_detail", kwargs={"pk": self.pk})

    class Meta:
        ordering = ["-published_at"]  # Show newest posts first


class Comment(models.Model):
    post = models.ForeignKey(Post, related_name="comments", on_delete=models.CASCADE)
    author = models.CharField(max_length=100)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.author} on {self.post}"


class NewsletterSubscriber(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email


class AdvertInquiry(models.Model):
    name = models.CharField(max_length=150, blank=True)
    company = models.CharField(max_length=150, blank=True)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        display_name = self.name if self.name else "Anonymous"
        return f"{display_name} <{self.email}>"
