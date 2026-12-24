from django import forms
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import AccountRequest, User


class UserForm(forms.ModelForm):
    """Create or edit a user. The password is required only for new users."""

    password = forms.CharField(label="رمز عبور", widget=forms.PasswordInput, required=False, strip=False)

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "department", "job_title", "phone", "role", "is_active"]

    def __init__(self, *args, actor, **kwargs):
        super().__init__(*args, **kwargs)
        self.actor = actor
        self.is_new = self.instance.pk is None
        self.fields["is_active"].label = "حساب فعال است"
        self.fields["is_active"].help_text = ""
        self.fields["username"].help_text = "فقط حروف، عدد و @ . + - _"
        self.fields["first_name"].required = True
        self.fields["last_name"].required = True
        if "email" in (kwargs.get("initial") or {}):
            self.fields["email"].required = True
        if self.is_new:
            self.fields["password"].required = True
            self.fields["password"].help_text = "حداقل ۸ نویسه. کاربر پس از ورود می‌تواند آن را تغییر دهد."
        else:
            self.fields["password"].label = "رمز جدید (اختیاری)"
            self.fields["password"].help_text = "فقط اگر کاربر رمزش را فراموش کرده است."
            # Nobody can lock themselves out, and a superuser stays an administrator.
            if self.instance == actor or self.instance.is_superuser:
                self.fields["role"].disabled = True
                self.fields["is_active"].disabled = True
            if self.instance == actor:
                del self.fields["password"]  # own password is changed on the password page

    def clean(self):
        data = super().clean()
        password = data.get("password")
        if password:
            candidate = User(username=data.get("username", ""), first_name=data.get("first_name", ""))
            try:
                validate_password(password, candidate)
            except ValidationError as error:
                self.add_error("password", error)
        return data

    def save(self, commit=True):
        user = super().save(commit=False)
        if self.cleaned_data.get("password"):
            user.set_password(self.cleaned_data["password"])
            user.must_change_password = True
        user.save()
        return user


MAX_PENDING_REQUESTS = 200


class AccountRequestForm(forms.ModelForm):
    # Hidden from people by CSS; simple bots fill every field.
    website = forms.CharField(required=False, label="", widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    class Meta:
        model = AccountRequest
        fields = ["first_name", "last_name", "email", "department", "job_title", "phone", "note"]
        widgets = {"note": forms.Textarea(attrs={"rows": 3})}

    def clean(self):
        data = super().clean()
        if data.get("website"):
            raise ValidationError("درخواست پذیرفته نشد.")
        if AccountRequest.objects.filter(status=AccountRequest.Status.PENDING).count() >= MAX_PENDING_REQUESTS:
            raise ValidationError("فعلاً امکان ثبت درخواست جدید نیست. با مدیر سامانه تماس بگیرید.")
        return data
