from django import forms
from django.contrib.auth import get_user_model

from articles.models import Category
from tags.models import Tag
from ui.jalali import parse


class AuthorChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.get_full_name() or obj.username


class JalaliDateField(forms.CharField):
    """Typed as a Solar Hijri date, cleaned to a Gregorian one for the database."""

    widget = forms.TextInput(attrs={"placeholder": "1405/10/03", "dir": "ltr", "inputmode": "numeric"})

    def clean(self, value):
        value = super().clean(value)
        if not value:
            return None
        try:
            return parse(value)
        except ValueError:
            raise forms.ValidationError("تاریخ را به شکل 1405/10/03 وارد کنید.")


class SearchForm(forms.Form):
    SORTS = [("relevance", "مرتبط‌ترین"), ("newest", "جدیدترین"), ("oldest", "قدیمی‌ترین"), ("quality", "باکیفیت‌ترین")]

    q = forms.CharField(label="عبارت", required=False, max_length=200)
    category = forms.ModelChoiceField(Category.objects.all(), label="دسته", required=False)
    tag = forms.ModelChoiceField(Tag.objects.all(), label="تگ", required=False)
    author = AuthorChoiceField(
        get_user_model().objects.filter(articles__isnull=False).distinct(), label="نویسنده", required=False
    )
    date_from = JalaliDateField(label="تغییر از (شمسی)", required=False)
    date_to = JalaliDateField(label="تغییر تا (شمسی)", required=False)
    min_quality = forms.IntegerField(label="حداقل کیفیت", required=False, min_value=0, max_value=100)
    sort = forms.ChoiceField(label="مرتب‌سازی", choices=SORTS, required=False)
