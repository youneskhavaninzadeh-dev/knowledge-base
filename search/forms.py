from django import forms
from django.contrib.auth import get_user_model

from articles.models import Category
from tags.models import Tag


class AuthorChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.get_full_name() or obj.username


class SearchForm(forms.Form):
    SORTS = [("relevance", "مرتبط‌ترین"), ("newest", "جدیدترین"), ("oldest", "قدیمی‌ترین"), ("quality", "باکیفیت‌ترین")]

    q = forms.CharField(label="عبارت", required=False, max_length=200)
    category = forms.ModelChoiceField(Category.objects.all(), label="دسته", required=False)
    tag = forms.ModelChoiceField(Tag.objects.all(), label="تگ", required=False)
    author = AuthorChoiceField(
        get_user_model().objects.filter(articles__isnull=False).distinct(), label="نویسنده", required=False
    )
    date_from = forms.DateField(label="تغییر از", required=False, widget=forms.DateInput(attrs={"type": "date"}))
    date_to = forms.DateField(label="تغییر تا", required=False, widget=forms.DateInput(attrs={"type": "date"}))
    min_quality = forms.IntegerField(label="حداقل کیفیت", required=False, min_value=0, max_value=100)
    sort = forms.ChoiceField(label="مرتب‌سازی", choices=SORTS, required=False)
