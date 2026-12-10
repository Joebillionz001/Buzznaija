from django.contrib import admin
from django.utils.html import format_html

from .fetch_news import fetch_from_news_api, fetch_from_rss
from .models import AdvertInquiry, Comment, NewsletterSubscriber, Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "published_at",
        "view_count",
        "image_tag",
        "video_info",
    )
    list_filter = ("category", "published_at")
    search_fields = ("title", "content")
    readonly_fields = ("view_count", "image_preview")
    fieldsets = (
        (
            "Article",
            {
                "fields": (
                    "title",
                    "category",
                    "short_description",
                    "content",
                    "published_at",
                    "post_url",
                )
            },
        ),
        (
            "Media Upload",
            {
                "fields": ("image", "image_preview", "image_url", "video"),
                "description": "Upload a picture or video for this news article. You can also provide an external image URL.",
            },
        ),
        ("Statistics", {"fields": ("view_count",)}),
    )

    def image_tag(self, obj):
        # Prefer uploaded image, then image_url, then video preview
        if hasattr(obj, "image") and obj.image:
            return format_html(
                '<img src="{}" style="width:120px;height:auto;object-fit:cover;border-radius:4px;" />',
                obj.image.url,
            )
        if hasattr(obj, "image_url") and obj.image_url:
            return format_html(
                '<img src="{}" style="width:120px;height:auto;object-fit:cover;border-radius:4px;" />',
                obj.image_url,
            )
        if hasattr(obj, "video") and obj.video:
            # Render a small HTML5 video preview (browser must support the format)
            return format_html(
                '<video controls style="width:180px;height:auto;border-radius:4px;"><source src="{}"></video>',
                obj.video.url,
            )
        return "-"

    image_tag.short_description = "Image Preview"
    actions = ["import_from_api", "import_from_rss"]

    def import_from_api(self, request, queryset):
        count = fetch_from_news_api()
        self.message_user(
            request, f"Successfully imported {count} new posts from NewsAPI."
        )

    import_from_api.short_description = "Import latest news from NewsAPI"

    def import_from_rss(self, request, queryset):
        count = fetch_from_rss()
        self.message_user(
            request, f"Successfully imported {count} new posts from PunchNG RSS."
        )

    import_from_rss.short_description = "Import latest news from RSS"

    def video_info(self, obj):
        if hasattr(obj, "video") and obj.video:
            try:
                size_kb = obj.video.size // 1024
                return format_html(
                    '<span>📹 {}</span><div class="small text-muted">{} KB</div>',
                    obj.video.name.split("/")[-1],
                    size_kb,
                )
            except Exception:
                return "Video attached"
        return "-"

    video_info.short_description = "Video"

    def image_preview(self, obj):
        if obj and obj.image:
            return format_html(
                '<img src="{}" style="max-width:360px;height:auto;border-radius:6px;" />',
                obj.image.url,
            )
        if obj and obj.image_url:
            return format_html(
                '<img src="{}" style="max-width:360px;height:auto;border-radius:6px;" />',
                obj.image_url,
            )
        if obj and obj.video:
            return format_html(
                '<video controls style="max-width:360px;height:auto;border-radius:6px;"><source src="{}"></video>',
                obj.video.url,
            )
        return "No media uploaded yet"

    image_preview.short_description = "Media Preview"


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("author", "post", "created_at")
    list_filter = ("created_at",)
    search_fields = ("author", "body")


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ("email", "name", "subscribed_at")
    search_fields = ("email", "name")


@admin.register(AdvertInquiry)
class AdvertInquiryAdmin(admin.ModelAdmin):
    list_display = ("email", "name", "company", "created_at")
    search_fields = ("email", "name", "company", "message")
    readonly_fields = ("created_at",)

# Admin URL
admin_url = "http://127.0.0.1:8000/admin/"
