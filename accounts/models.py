from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "مدیر"
        AUTHOR = "author", "نویسنده"
        READER = "reader", "خواننده"
        AUTHOR_READER = "author_reader", "نویسنده و خواننده"

    role = models.CharField("نقش", max_length=20, choices=Role.choices, default=Role.READER)
    department = models.CharField("واحد سازمانی", max_length=80, blank=True)
    job_title = models.CharField("سمت", max_length=80, blank=True)
    phone = models.CharField("تلفن", max_length=20, blank=True)
    # Set when someone else chose the password; cleared when the user changes it.
    must_change_password = models.BooleanField(default=False)

    @property
    def is_kb_admin(self):
        return self.is_superuser or self.role == self.Role.ADMIN

    @property
    def can_write(self):
        return self.is_kb_admin or self.role in (self.Role.AUTHOR, self.Role.AUTHOR_READER)


class AccountRequest(models.Model):
    """A visitor's request for an account; an administrator reviews it."""

    class Status(models.TextChoices):
        PENDING = "pending", "در انتظار بررسی"
        APPROVED = "approved", "تأیید شده"
        REJECTED = "rejected", "رد شده"

    first_name = models.CharField("نام", max_length=60)
    last_name = models.CharField("نام خانوادگی", max_length=60)
    email = models.EmailField("ایمیل")
    department = models.CharField("واحد سازمانی", max_length=80)
    job_title = models.CharField("سمت", max_length=80)
    phone = models.CharField("تلفن", max_length=20, blank=True)
    note = models.TextField("توضیحات", max_length=500, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
