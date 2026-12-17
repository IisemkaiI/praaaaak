from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
class Product(models.Model):
    CATEGORY_CHOICES = [("milk", "Молоко"), ("cream", "Сливки"), ("syrup", "Сиропы для кофе"), ("plant", "Растительное молоко")]
    category = models.CharField("Категория", max_length=16, choices=CATEGORY_CHOICES)
    title = models.CharField("Название", max_length=120)
    brand = models.CharField("Бренд", max_length=100, blank=True)
    volume = models.CharField("Объём", max_length=40, blank=True)
    price = models.DecimalField("Цена, ₽", max_digits=10, decimal_places=2, blank=True, null=True, validators=[MinValueValidator(Decimal("0.01"))])
    image_url = models.URLField("Ссылка на изображение", blank=True)
    is_demo = models.BooleanField("Демонстрационная позиция", default=True)
    is_active = models.BooleanField("Показывать на сайте", default=True)
    sort_order = models.PositiveSmallIntegerField("Порядок", default=0)
    class Meta:
        ordering = ["sort_order", "title"]
        verbose_name = "товар"
        verbose_name_plural = "товары"
    def __str__(self): return f"{self.get_category_display()}: {self.title}"

class Lead(models.Model):
    STATUS_CHOICES = [("new", "Новая"), ("in_progress", "В работе"), ("done", "Обработана")]
    name = models.CharField("Имя", max_length=120)
    phone = models.CharField("Телефон", max_length=32)
    cafe_name = models.CharField("Название заведения", max_length=160, blank=True)
    comment = models.TextField("Комментарий", blank=True)
    product_interest = models.CharField("Интересующий товар", max_length=180, blank=True)
    consent = models.BooleanField("Согласие на обработку", default=False)
    status = models.CharField("Статус", max_length=16, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField("Создана", auto_now_add=True)
    class Meta:
        ordering = ["-created_at"]
        verbose_name = "заявка"
        verbose_name_plural = "заявки"
    def __str__(self): return f"{self.name} — {self.phone}"
