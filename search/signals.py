from django.db.models.signals import m2m_changed, post_delete, post_save, pre_delete
from django.dispatch import receiver

from articles.models import Article
from tags.models import Tag

from . import engine


@receiver(post_save, sender=Article)
def article_saved(sender, instance, **kwargs):
    engine.index(instance)


@receiver(post_delete, sender=Article)
def article_deleted(sender, instance, **kwargs):
    engine.remove(instance.pk)


@receiver(m2m_changed, sender=Article.tags.through)
def article_tags_changed(sender, instance, action, reverse, **kwargs):
    if action.startswith("post_") and not reverse:
        engine.index(instance)


@receiver(post_save, sender=Tag)
def tag_renamed(sender, instance, created, **kwargs):
    if not created:
        for article in instance.articles.all():
            engine.index(article)


@receiver(pre_delete, sender=Tag)
def tag_deleting(sender, instance, **kwargs):
    instance._affected_articles = list(instance.articles.all())


@receiver(post_delete, sender=Tag)
def tag_deleted(sender, instance, **kwargs):
    for article in instance._affected_articles:
        engine.index(article)
