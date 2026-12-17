import csv
import io
from decimal import Decimal

from django.contrib import admin
from django.test import TestCase

from .admin import LeadAdmin
from .models import Lead, Product


class CatalogSearchTests(TestCase):
    def setUp(self):
        self.syrup = Product.objects.create(
            category="syrup",
            title="Сироп ванильный",
            brand="Sweet",
            volume="1 л",
            is_active=True,
        )
        Product.objects.create(
            category="milk",
            title="Молоко для кофе",
            brand="Farm",
            volume="1 л",
            is_active=True,
        )
        Product.objects.create(
            category="syrup",
            title="Сироп карамельный",
            is_active=False,
        )

    def test_cyrillic_search_is_case_insensitive_with_sqlite(self):
        response = self.client.get("/", {"q": "сИрОп"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Сироп ванильный")
        self.assertNotContains(response, "Сироп карамельный")
        self.assertContains(response, "Найдено позиций: 1")

    def test_search_matches_brand_and_category_filter_combines_with_query(self):
        response = self.client.get("/", {"q": "sweet", "category": "syrup"})

        self.assertContains(response, "Сироп ванильный")
        self.assertNotContains(response, "Молоко для кофе")
        self.assertContains(response, "Найдено позиций: 1")

    def test_empty_search_result_has_clear_message(self):
        response = self.client.get("/", {"q": "неизвестный товар"})

        self.assertContains(response, "По заданным условиям товары не найдены.")
        self.assertContains(response, "Найдено позиций: 0")

    def test_mobile_navigation_is_available_in_page(self):
        response = self.client.get("/")

        self.assertContains(response, 'aria-label="Мобильная навигация"')
        self.assertContains(response, 'class="mobile-menu"')

    def test_product_price_is_optional_and_displayed_in_rubles(self):
        self.syrup.price = Decimal("1250.50")
        self.syrup.save(update_fields=["price"])

        response = self.client.get("/")

        self.assertContains(response, "₽")
        self.assertContains(response, "Цена по запросу")


class LeadAdminActionsTests(TestCase):
    def test_admin_actions_update_selected_lead_statuses(self):
        lead = Lead.objects.create(name="Анна", phone="+79990000000")
        another_lead = Lead.objects.create(name="Иван", phone="+79991111111")
        lead_admin = LeadAdmin(Lead, admin.site)

        lead_admin.mark_in_progress(None, Lead.objects.filter(pk=lead.pk))
        lead_admin.mark_done(None, Lead.objects.filter(pk=another_lead.pk))

        lead.refresh_from_db()
        another_lead.refresh_from_db()
        self.assertEqual(lead.status, "in_progress")
        self.assertEqual(another_lead.status, "done")

    def test_csv_export_contains_lead_and_neutralizes_spreadsheet_formulas(self):
        Lead.objects.create(name="=1+1", phone="+79990000000", comment="@formula")
        lead_admin = LeadAdmin(Lead, admin.site)

        response = lead_admin.export_as_csv(None, Lead.objects.all())
        rows = list(csv.reader(io.StringIO(response.content.decode("utf-8-sig"))))

        self.assertEqual(response.status_code, 200)
        self.assertIn("attachment; filename=\"leads.csv\"", response["Content-Disposition"])
        self.assertEqual(rows[1][1], "'=1+1")
        self.assertEqual(rows[1][5], "'@formula")
