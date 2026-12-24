from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import PasswordChangeView
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy

from .forms import UserForm
from .models import User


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
    success_url = reverse_lazy("profile")

    def form_valid(self, form):
        form.user.must_change_password = False
        response = super().form_valid(form)  # saves and keeps the user signed in
        messages.success(self.request, "رمز عبور شما تغییر کرد.")
        return response
