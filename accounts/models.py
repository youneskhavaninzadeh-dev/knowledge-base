from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "مدیر"
        AUTHOR = "author", "نویسنده"
        READER = "reader", "خواننده"

    role = models.CharField("نقش", max_length=10, choices=Role.choices, default=Role.READER)

    @property
    def is_kb_admin(self):
        return self.is_superuser or self.role == self.Role.ADMIN

    @property
    def can_write(self):
        return self.is_kb_admin or self.role == self.Role.AUTHOR
