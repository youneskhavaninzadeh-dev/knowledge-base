from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Rating(models.Model):
    article = models.ForeignKey("articles.Article", on_delete=models.CASCADE, related_name="ratings")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    score = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["article", "user"], name="one_rating_per_user")]


class Feedback(models.Model):
    class Kind(models.TextChoices):
        SUGGESTION = "suggestion", "پیشنهاد"
        ERROR = "error", "گزارش خطا"
        OUTDATED = "outdated", "محتوای قدیمی"

    article = models.ForeignKey("articles.Article", on_delete=models.CASCADE, related_name="feedback")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    kind = models.CharField("نوع", max_length=12, choices=Kind.choices, default=Kind.SUGGESTION)
    message = models.TextField("متن بازخورد", max_length=1000)
    resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["resolved", "-created_at"]
