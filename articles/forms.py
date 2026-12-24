from django import forms

from .models import Article


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["title", "summary", "category", "status", "body"]
        widgets = {"body": forms.Textarea(attrs={"rows": 16})}
