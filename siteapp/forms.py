import re
from django import forms
from .models import Lead
class LeadForm(forms.ModelForm):
    class Meta:
        model = Lead
        fields = ["name", "phone", "cafe_name", "comment", "consent", "product_interest"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ваше имя", "autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "+7 (___) ___-__-__", "autocomplete": "tel", "inputmode": "tel"}),
            "cafe_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Например: Coffee Bean"}),
            "comment": forms.Textarea(attrs={"class": "form-control", "placeholder": "Например: Интересует молоко и сиропы", "rows": 4}),
            "consent": forms.CheckboxInput(attrs={"required": True}),
            "product_interest": forms.HiddenInput(),
        }
        labels = {"name": "Имя", "phone": "Телефон", "cafe_name": "Название кофейни", "comment": "Комментарий", "consent": "Согласие на обработку персональных данных"}
    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if not re.fullmatch(r"\+?[0-9 ()-]{10,32}", phone) or sum(ch.isdigit() for ch in phone) < 10:
            raise forms.ValidationError("Укажите телефон минимум с 10 цифрами.")
        return phone
