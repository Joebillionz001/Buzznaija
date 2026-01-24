from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import CATEGORY_CHOICES, AdvertInquiry, Comment, NewsletterSubscriber, Post


def homepage(request):
    query = request.GET.get("q")
    category = request.GET.get("category")

    posts_list = Post.objects.all()

    # Search functionality
    if query:
        posts_list = posts_list.filter(
            Q(title__icontains=query) | Q(short_description__icontains=query)
        ).distinct()

    # Category filtering
    if category and category != "All":
        posts_list = posts_list.filter(category__iexact=category)

    # Pagination
    paginator = Paginator(posts_list, 10)  # Show 10 posts per page.
    page_number = request.GET.get("page")
    posts = paginator.get_page(page_number)

    # Get categories for the navbar
    categories = [category[0] for category in CATEGORY_CHOICES]

    # For the sidebar and navbar
    one_week_ago = timezone.now() - timezone.timedelta(days=7)
    trending_posts = Post.objects.filter(published_at__gte=one_week_ago).order_by(
        "-view_count", "-published_at"
    )[:5]

    context = {
        "posts": posts,
        "categories": categories,
        "trending_posts": trending_posts,
        "current_category": category,
    }
    return render(request, "news/homepage.html", context)


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)

    # Increment view count safely using an F() expression
    post.view_count = F("view_count") + 1
    post.save(update_fields=["view_count"])
    post.refresh_from_db()  # Load the updated value from the database

    comments = post.comments.all().order_by("-created_at")
    related_posts = Post.objects.filter(category=post.category).exclude(pk=pk)[:4]

    # Handle comment submission
    if request.method == "POST":
        author = request.POST.get("author")
        body = request.POST.get("body")
        if author and body:
            Comment.objects.create(post=post, author=author, body=body)
            # Re-fetch comments to show the new one immediately
            comments = post.comments.all().order_by("-created_at")

    # Get categories for the navbar
    categories = [category[0] for category in CATEGORY_CHOICES]

    context = {
        "post": post,
        "comments": comments,
        "related_posts": related_posts,
        "categories": categories,
        "current_category": post.category,
        "meta_title": f"{post.title} - BuzzNaija",
        "meta_description": post.short_description
        or " ".join(post.content.split()[:25]),
    }
    return render(request, "news/post_detail.html", context)


def subscribe_newsletter(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()

        if not name or not email:
            messages.error(request, "Name and email are required.")
            return redirect(request.META.get("HTTP_REFERER", "homepage"))

        if NewsletterSubscriber.objects.filter(email=email).exists():
            messages.warning(request, f"The email {email} is already subscribed.")
        else:
            NewsletterSubscriber.objects.create(name=name, email=email)
            messages.success(request, "Thank you for subscribing to our newsletter!")

    return redirect(request.META.get("HTTP_REFERER", "homepage"))


def advertise(request):
    """Render the Advertise page and handle simple inquiry submissions."""
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        company = request.POST.get("company", "").strip()
        message_text = request.POST.get("message", "").strip()

        if not email or not message_text:
            messages.error(request, "Please provide at least an email and a message.")
            return redirect("advertise")

        # Persist the inquiry
        try:
            inquiry = AdvertInquiry.objects.create(
                name=name,
                company=company,
                email=email,
                message=message_text,
            )
        except Exception:
            inquiry = None

        # Send notification email to ads team (console or SMTP configured in settings)
        subject = "New Advertise Inquiry from BuzzNaija"
        body_lines = [
            f'Name: {name or "(not provided)"}',
            f'Company: {company or "(not provided)"}',
            f"Email: {email}",
            "Message:",
            message_text,
            "",
            f"Inquiry saved: {bool(inquiry)}",
        ]
        body = "\n".join(body_lines)

        try:
            send_mail(
                subject,
                body,
                getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@buzznaija.com"),
                [getattr(settings, "ADS_EMAIL", "ads@buzznaija.com")],
                fail_silently=False,
            )
        except Exception:
            # Don't block user on email failures; log could be added later
            pass

        messages.success(
            request,
            "Thanks! Your advertisement inquiry has been received. We will contact you at "
            + email,
        )
        return redirect("advertise")

    categories = [category[0] for category in CATEGORY_CHOICES]
    context = {
        "categories": categories,
        "current_category": None,
    }
    return render(request, "news/advertise.html", context)
