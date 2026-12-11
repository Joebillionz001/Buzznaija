from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
import requests
from django.http import JsonResponse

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

    # Handle comment submission
    if request.method == "POST":
        author = request.POST.get("author", "").strip()
        body = request.POST.get("body", "").strip()
        if author and body:
            Comment.objects.create(post=post, author=author[:100], body=body)
            return redirect("post_detail", pk=post.pk)
        messages.error(request, "Please provide both a name and a comment before submitting.")
        return redirect("post_detail", pk=post.pk)

    # Increment view count safely using an F() expression on GET requests only
    post.view_count = F("view_count") + 1
    post.save(update_fields=["view_count"])
    post.refresh_from_db()  # Load the updated value from the database

    comments = post.comments.all().order_by("-created_at")
    related_posts = Post.objects.filter(category=post.category).exclude(pk=pk)[:4]
    post_url = request.build_absolute_uri(post.get_absolute_url())

    # Get categories for the navbar
    categories = [category[0] for category in CATEGORY_CHOICES]

    meta_description = post.short_description or " ".join(post.content.split()[:25])

    if post.image:
        meta_image = request.build_absolute_uri(post.image.url)
    elif post.image_url:
        meta_image = post.image_url
    else:
        meta_image = ""

    context = {
        "post": post,
        "comments": comments,
        "related_posts": related_posts,
        "post_url": post_url,
        "categories": categories,
        "current_category": post.category,
        "meta_title": f"{post.title} - BuzzNaija",
        "meta_description": meta_description,
        "meta_image": meta_image,
    }
    return render(request, "news/simple_post_detail.html", context)


def subscribe_newsletter(request):
    def safe_return_url():
        candidate = request.META.get("HTTP_REFERER")
        if candidate and url_has_allowed_host_and_scheme(
            candidate,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return candidate
        return reverse("homepage")

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()

        if not name or not email:
            messages.error(request, "Name and email are required.")
            return redirect(safe_return_url())

        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Invalid email address.")
            return redirect(safe_return_url())

        if NewsletterSubscriber.objects.filter(email=email.lower()).exists():
            messages.warning(request, f"The email {email} is already subscribed.")
        else:
            NewsletterSubscriber.objects.create(name=name[:100], email=email.lower())
            messages.success(request, "Thank you for subscribing to our newsletter!")

    return redirect(safe_return_url())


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

        ads_email = getattr(settings, "ADS_EMAIL", "").strip()
        if ads_email:
            try:
                send_mail(
                    subject,
                    body,
                    getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@buzznaija.com"),
                    [ads_email],
                    fail_silently=False,
                )
            except Exception:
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
    return render(request, "news/simple_advertise.html", context)


def initialize_support(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    secret_key = getattr(settings, "PAYSTACK_SECRET_KEY", "")
    if not secret_key:
        return JsonResponse({"error": "Online support is not configured yet."}, status=503)

    try:
        amount = int(request.POST.get("amount", "0"))
    except (TypeError, ValueError):
        amount = 0
    email = request.POST.get("email", "").strip()

    if amount < 100:
        return JsonResponse({"error": "Minimum support amount is NGN 100."}, status=400)
    try:
        validate_email(email)
    except ValidationError:
        return JsonResponse({"error": "Enter a valid email address."}, status=400)

    callback_url = request.build_absolute_uri(reverse("support_callback"))
    try:
        response = requests.post(
            "https://api.paystack.co/transaction/initialize",
            headers={"Authorization": f"Bearer {secret_key}"},
            json={
                "email": email,
                "amount": amount * 100,
                "currency": "NGN",
                "callback_url": callback_url,
            },
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()
    except requests.RequestException:
        return JsonResponse({"error": "Payment provider unavailable. Please try again."}, status=502)

    if not data.get("status"):
        return JsonResponse({"error": data.get("message", "Unable to start payment.")}, status=502)
    return JsonResponse({"authorization_url": data["data"]["authorization_url"]})


def support_callback(request):
    reference = request.GET.get("reference")
    secret_key = getattr(settings, "PAYSTACK_SECRET_KEY", "")
    if not reference or not secret_key:
        messages.error(request, "Payment could not be verified.")
        return redirect("homepage")

    try:
        response = requests.get(
            f"https://api.paystack.co/transaction/verify/{reference}",
            headers={"Authorization": f"Bearer {secret_key}"},
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()
    except requests.RequestException:
        messages.error(request, "Unable to verify payment at this time.")
        return redirect("homepage")

    if data.get("status") and data.get("data", {}).get("status") == "success":
        messages.success(request, "Thank you! Your support payment was successful.")
    else:
        messages.error(request, "Payment was not successful.")
    return redirect("homepage")


def about(request):
    """Render the About page."""
    return render(request, "news/about.html", {"current_category": None})


def contact(request):
    """Render the Contact page and handle contact form submissions."""
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        message_text = request.POST.get("message", "").strip()

        if not name or not email or not message_text:
            messages.error(request, "All fields are required.")
            return redirect("contact")

        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Invalid email address.")
            return redirect("contact")

        # Here you would typically process the message, e.g., save to database or send an email

        messages.success(request, "Thank you for contacting us! We will get back to you soon.")
        return redirect("contact")

    return render(request, "news/contact.html")


def paystack_webhook(request):
    """Handle Paystack webhook notifications."""
    if request.method == "POST":
        # Process the webhook data
        data = request.body.decode("utf-8")
        # Verify and handle the data as required by your application
        # For example, you might want to save the data to the database or update an order status

        return JsonResponse({"status": "success"})
    return JsonResponse({"status": "invalid request"}, status=400)
