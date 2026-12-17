from django.contrib import messages
from django.db import connection
from django.shortcuts import redirect, render
from django.http import HttpResponse
from django.db.models import Q
from .forms import LeadForm
from .models import Product

def home(request):
    initial = {}
    product_id = request.GET.get("product")
    if product_id and product_id.isdigit():
        product = Product.objects.filter(pk=product_id, is_active=True).first()
        if product: initial["product_interest"] = product.title
    form = LeadForm(request.POST if request.method == "POST" else None, initial=initial if request.method == "GET" else None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Заявка сохранена. Спасибо! Мы свяжемся с вами после обработки обращения.")
        return redirect("home")
    active = Product.objects.filter(is_active=True)
    search_query = request.GET.get("q", "").strip()[:100]
    selected_category = request.GET.get("category", "").strip()
    valid_categories = {code for code, _label in Product.CATEGORY_CHOICES}
    if selected_category not in valid_categories:
        selected_category = ""
    # SQLite's built-in case-insensitive LIKE handles ASCII reliably but not
    # Cyrillic; use Unicode casefold for the small local demo catalogue.
    sqlite_search = bool(search_query and connection.vendor == "sqlite")
    if search_query and not sqlite_search:
        active = active.filter(
            Q(title__icontains=search_query)
            | Q(brand__icontains=search_query)
            | Q(volume__icontains=search_query)
        )
    if selected_category and not sqlite_search:
        active = active.filter(category=selected_category)
    filtered_products = list(active)
    if sqlite_search:
        needle = search_query.casefold()
        filtered_products = [
            product for product in filtered_products
            if needle in " ".join((product.title, product.brand, product.volume)).casefold()
            and (not selected_category or product.category == selected_category)
        ]
    products_count = len(filtered_products)
    categories = [
        (label, [product for product in filtered_products if product.category == code])
        for code, label in Product.CATEGORY_CHOICES
    ]
    categories = [(label, products) for label, products in categories if products]
    return render(request, "siteapp/home.html", {
        "form": form,
        "categories": categories,
        "category_options": Product.CATEGORY_CHOICES,
        "selected_category": selected_category,
        "search_query": search_query,
        "products_count": products_count,
    })

def privacy(request): return render(request, "siteapp/privacy.html")


def robots(request):
    sitemap = request.build_absolute_uri("/sitemap.xml")
    return HttpResponse(f"User-agent: *\nAllow: /\nSitemap: {sitemap}\n", content_type="text/plain; charset=utf-8")
