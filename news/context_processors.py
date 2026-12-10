from django.conf import settings

from .models import Post


def categories_processor(request):
    """Make categories and public integration settings available globally."""
    categories = (
        Post.objects.values_list("category", flat=True).distinct().order_by("category")
    )
    return {
        "categories": categories,
        "adsense_publisher_id": getattr(settings, "ADSENSE_PUBLISHER_ID", ""),
        "paystack_public_key": getattr(settings, "PAYSTACK_PUBLIC_KEY", ""),
        "paystack_configured": bool(getattr(settings, "PAYSTACK_SECRET_KEY", "")),
        "social_links": getattr(settings, "SOCIAL_LINKS", {}),
        "contact_phone": getattr(settings, "CONTACT_PHONE", ""),
        "ads_email": getattr(settings, "ADS_EMAIL", ""),
    }
