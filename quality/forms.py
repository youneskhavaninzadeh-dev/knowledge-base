from django import forms

from .models import Feedback, Reply


class RatingForm(forms.Form):
    score = forms.TypedChoiceField(
        label="امتیاز شما",
        coerce=int,
        choices=[(5, "۵ - عالی"), (4, "۴ - خوب"), (3, "۳ - متوسط"), (2, "۲ - ضعیف"), (1, "۱ - بی‌فایده")],
    )


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ["kind", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 3})}


class ReplyForm(forms.ModelForm):
    class Meta:
        model = Reply
        fields = ["message"]
