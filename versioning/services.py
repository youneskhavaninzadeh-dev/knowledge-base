import difflib

from django.db import transaction
from django.db.models import F

from articles.models import Article
from tags.services import set_tags

from .models import ArticleVersion


class EditConflict(Exception):
    """Someone else saved the article after this editor opened it."""


def record_version(article, editor, note=""):
    last = article.versions.first()
    return ArticleVersion.objects.create(
        article=article,
        number=last.number + 1 if last else 1,
        title=article.title,
        summary=article.summary,
        body=article.body,
        tag_names=sorted(tag.name for tag in article.tags.all()),
        editor=editor,
        note=note,
    )


def current_number(article):
    last = article.versions.first()
    return last.number if last else 0


@transaction.atomic
def save_form(form, editor, note="", base_number=None):
    """Save an article form and snapshot it, refusing to overwrite newer changes."""
    if base_number is not None:
        # SQLite serialises writers: take the write lock before reading the latest number.
        Article.objects.filter(pk=form.instance.pk).update(status=F("status"))
        if current_number(form.instance) != base_number:
            raise EditConflict
    article = form.save()
    record_version(article, editor, note)
    return article


@transaction.atomic
def restore(version, editor):
    """Bring back old content as a new version; history is never rewritten."""
    article = version.article
    article.title, article.summary, article.body = version.title, version.summary, version.body
    article.save()
    set_tags(article, version.tag_names)
    return record_version(article, editor, f"بازگردانی از نسخه {version.number}")


def _as_lines(version):
    header = [f"عنوان: {version.title}", f"خلاصه: {version.summary}", f"تگ‌ها: {'، '.join(version.tag_names)}", ""]
    return header + version.body.splitlines()


def diff(old, new):
    """List of (kind, line) where kind is 'same', 'add' or 'del'."""
    kinds = {" ": "same", "+": "add", "-": "del"}
    return [
        (kinds[line[0]], line[2:])
        for line in difflib.ndiff(_as_lines(old), _as_lines(new))
        if line[0] in kinds
    ]
