from django.db import models


class Tag(models.Model):
    name = models.CharField("نام", max_length=40, unique=True)

    class Meta:
        verbose_name = "تگ"
        verbose_name_plural = "تگ‌ها"
        ordering = ["name"]

    def __str__(self):
        return self.name
