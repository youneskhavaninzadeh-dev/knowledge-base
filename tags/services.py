import re

from .models import Tag

MAX_TAGS = 10


def parse_tags(raw):
    """Split on Latin or Persian commas, trim, unify case and drop duplicates."""
    names = []
    for part in re.split(r"[,،]", raw or ""):
        name = " ".join(part.split()).lower().replace("ي", "ی").replace("ك", "ک")
        if name and name not in names:
            names.append(name[:40])
    return names[:MAX_TAGS]


def set_tags(article, names):
    article.tags.set([Tag.objects.get_or_create(name=name)[0] for name in names])
