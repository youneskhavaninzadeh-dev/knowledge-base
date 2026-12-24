from django import forms

from tags.services import parse_tags, set_tags

from .models import Article


class ArticleForm(forms.ModelForm):
    tag_names = forms.CharField(label="تگ‌ها (با ویرگول جدا کنید)", required=False)

    change_note = forms.CharField(label="توضیح تغییر", required=False, max_length=200)
    base_version = forms.IntegerField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = Article
        fields = ["title", "summary", "category", "status", "body"]
        widgets = {"body": forms.Textarea(attrs={"rows": 16})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["tag_names"] = "، ".join(tag.name for tag in self.instance.tags.all())

    def clean_tag_names(self):
        return parse_tags(self.cleaned_data["tag_names"])

    def _save_m2m(self):
        super()._save_m2m()
        set_tags(self.instance, self.cleaned_data["tag_names"])
