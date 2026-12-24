from functools import wraps
from urllib.parse import quote

from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import PasswordChangeView
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST

from .forms import AccountRequestForm, UserForm
from .models import AccountRequest, User


def kb_admin_required(view):
    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_kb_admin:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapper


@kb_admin_required
def user_list(request):
    return render(request, "accounts/user_list.html", {"users": User.objects.order_by("username")})


def _user_form(request, instance, heading, done):
    form = UserForm(request.POST or None, instance=instance, actor=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, done)
        return redirect("user-list")
    return render(request, "accounts/user_form.html", {"form": form, "heading": heading})


@kb_admin_required
def user_create(request):
    return _user_form(request, None, "کاربر جدید", "کاربر ساخته شد. نام کاربری و رمز را به او بدهید.")


@kb_admin_required
def user_edit(request, pk):
    target = get_object_or_404(User, pk=pk)
    # Otherwise a site admin could take over a superuser by resetting its password.
    if target.is_superuser and not request.user.is_superuser:
        raise PermissionDenied
    return _user_form(request, target, "ویرایش کاربر", "تغییرات کاربر ذخیره شد.")


@login_required
def profile(request):
    return render(request, "accounts/profile.html")


class ChangePasswordView(PasswordChangeView):
    template_name = "accounts/password.html"
    success_url = reverse_lazy("home")

    def form_valid(self, form):
        form.user.must_change_password = False
        response = super().form_valid(form)
        logout(self.request)  # the user signs in again with the new password
        messages.success(self.request, "رمز عبور تغییر کرد. با رمز جدید وارد شوید.")
        return response


def request_account(request):
    """Public page: anyone can ask for an account, nobody gets one without an admin."""
    form = AccountRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"]
        # Same answer for a repeated request, so the page reveals nothing about others.
        if not AccountRequest.objects.filter(email__iexact=email, status=AccountRequest.Status.PENDING).exists():
            form.save()
        messages.success(request, "درخواست شما ثبت شد. پس از بررسی مدیر، نام کاربری و رمز به ایمیل شما فرستاده می‌شود.")
        return redirect("home")
    return render(request, "accounts/request_form.html", {"form": form})


@kb_admin_required
def request_list(request):
    requests = AccountRequest.objects.all()
    pending = [item for item in requests if item.status == AccountRequest.Status.PENDING]
    done = [item for item in requests if item.status != AccountRequest.Status.PENDING]
    return render(request, "accounts/request_list.html", {"pending": pending, "done": done[:50]})


def _suggest_username(email):
    base = email.split("@")[0][:30] or "user"
    name, number = base, 1
    while User.objects.filter(username__iexact=name).exists():
        number += 1
        name = f"{base}{number}"
    return name


@kb_admin_required
@transaction.atomic
def request_approve(request, pk):
    """Create the user from a request, then show what the admin must e-mail."""
    item = get_object_or_404(AccountRequest, pk=pk, status=AccountRequest.Status.PENDING)
    fields = ["first_name", "last_name", "email", "department", "job_title", "phone"]
    initial = {name: getattr(item, name) for name in fields}
    initial["username"] = _suggest_username(item.email)
    form = UserForm(request.POST or None, initial=initial, actor=request.user)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        item.status = AccountRequest.Status.APPROVED
        item.save(update_fields=["status"])
        # Rendered straight from this POST so the password is never stored in readable form.
        text = (
            f"{item.first_name} {item.last_name} گرامی،\n\n"
            f"حساب کاربری شما در پایگاه دانش ساخته شد.\n"
            f"آدرس: {request.build_absolute_uri('/')}\n"
            f"نام کاربری: {user.username}\n"
            f"رمز عبور: {form.cleaned_data['password']}\n\n"
            f"پس از اولین ورود، رمز خود را تغییر دهید."
        )
        subject = "حساب کاربری پایگاه دانش"
        mailto = f"mailto:{quote(user.email, safe='@')}?subject={quote(subject)}&body={quote(text)}"
        response = render(request, "accounts/request_send.html", {"email": user.email, "text": text, "mailto": mailto})
        response["Cache-Control"] = "no-store"
        return response
    context = {"form": form, "heading": "تأیید درخواست و ساخت کاربر", "item": item}
    return render(request, "accounts/user_form.html", context)


@kb_admin_required
@require_POST
def request_reject(request, pk):
    item = get_object_or_404(AccountRequest, pk=pk, status=AccountRequest.Status.PENDING)
    item.status = AccountRequest.Status.REJECTED
    item.save(update_fields=["status"])
    messages.success(request, "درخواست رد شد.")
    return redirect("request-list")
