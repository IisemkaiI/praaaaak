import csv
from django.contrib import admin
from django.http import HttpResponse
from .models import Lead, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "brand", "volume", "price_display", "is_demo", "is_active", "sort_order")
    list_filter = ("category", "is_demo", "is_active")
    search_fields = ("title", "brand")
    list_editable = ("is_active", "sort_order")
    ordering = ("category", "sort_order", "title")

    @admin.display(description="Цена")
    def price_display(self, obj):
        if obj.price is None:
            return "—"
        amount = format(obj.price, "f")
        if "." in amount:
            amount = amount.rstrip("0").rstrip(".")
        return f"{amount} ₽"


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "cafe_name", "status", "created_at")
    list_filter = ("status", "created_at", "consent")
    search_fields = ("name", "phone", "cafe_name", "comment")
    readonly_fields = ("created_at", "consent")
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    actions = ("mark_in_progress", "mark_done", "export_as_csv")

    @admin.action(description="Перевести выбранные заявки в статус «В работе»")
    def mark_in_progress(self, request, queryset):
        queryset.update(status="in_progress")

    @admin.action(description="Отметить выбранные заявки как обработанные")
    def mark_done(self, request, queryset):
        queryset.update(status="done")

    @admin.action(description="Экспортировать выбранные заявки в CSV", permissions=["view"])
    def export_as_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="leads.csv"'
        response.write("\ufeff")
        writer = csv.writer(response)
        writer.writerow(("Дата", "Имя", "Телефон", "Заведение", "Интересующий товар", "Комментарий", "Согласие", "Статус"))

        for lead in queryset.iterator():
            values = (
                lead.created_at.isoformat(),
                lead.name,
                lead.phone,
                lead.cafe_name,
                lead.product_interest,
                lead.comment,
                "Да" if lead.consent else "Нет",
                lead.get_status_display(),
            )
            writer.writerow(tuple(_safe_csv_cell(value) for value in values))
        return response


def _safe_csv_cell(value):
    value = str(value or "")
    if value.lstrip(" \t\r\n")[:1] in {"=", "+", "-", "@"}:
        return "'" + value
    return value
