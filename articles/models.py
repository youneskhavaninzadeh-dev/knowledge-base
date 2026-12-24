from django.conf import settings
from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField("نام", max_length=80, unique=True)

    class Meta:
        verbose_name = "دسته"
        verbose_name_plural = "دسته‌ها"
        ordering = ["name"]

    def __str__(self):
        return self.name


class ArticleQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Published articles for everyone; drafts only for their author and admins."""
        if user.is_kb_admin:
            return self
        return self.filter(models.Q(status=Article.Status.PUBLISHED) | models.Q(author=user))


class Article(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "پیش‌نویس"
        PUBLISHED = "published", "منتشرشده"

    title = models.CharField("عنوان", max_length=200)
    summary = models.CharField("خلاصه", max_length=300, blank=True)
    body = models.TextField("متن (Markdown)")
    category = models.ForeignKey(Category, verbose_name="دسته", null=True, blank=True, on_delete=models.SET_NULL)
    status = models.CharField("وضعیت", max_length=10, choices=Status.choices, default=Status.DRAFT)
    tags = models.ManyToManyField("tags.Tag", verbose_name="تگ‌ها", blank=True, related_name="articles")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="articles")
    quality_score = models.PositiveSmallIntegerField("امتیاز کیفیت", default=0, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ArticleQuerySet.as_manager()

    class Meta:
        verbose_name = "مقاله"
        verbose_name_plural = "مقالات"
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("article-detail", args=[self.pk])

    def can_edit(self, user):
        return user.is_kb_admin or (user.can_write and self.author_id == user.pk)
