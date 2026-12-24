from django.db.models.signals import m2m_changed, post_delete, post_save
from django.dispatch import receiver

from articles.models import Article

from .models import Rating
from .scoring import recalculate


@receiver(post_save, sender=Article)
def article_saved(sender, instance, **kwargs):
    recalculate(instance)


@receiver(m2m_changed, sender=Article.tags.through)
def tags_changed(sender, instance, action, reverse, **kwargs):
    if action.startswith("post_") and not reverse:
        recalculate(instance)


@receiver(post_save, sender=Rating)
@receiver(post_delete, sender=Rating)
def rating_changed(sender, instance, **kwargs):
    article = Article.objects.filter(pk=instance.article_id).first()
    if article:
        recalculate(article)
