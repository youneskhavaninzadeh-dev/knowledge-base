from articles.models import Article

from . import engine

ORDERINGS = {"newest": "-updated_at", "oldest": "updated_at", "quality": "-quality_score"}
FILTERS = {
    "category": "category",
    "tag": "tags",
    "author": "author",
    "min_quality": "quality_score__gte",
    "date_from": "updated_at__date__gte",
    "date_to": "updated_at__date__lte",
}


def search_articles(user, data):
    """Combine full-text matching with filters, limited to what the user may see."""
    articles = Article.objects.visible_to(user).select_related("author", "category")
    for field, lookup in FILTERS.items():
        if data.get(field) not in (None, ""):
            articles = articles.filter(**{lookup: data[field]})

    query = (data.get("q") or "").strip()
    sort = data.get("sort") or "relevance"
    if not query:
        return list(articles.order_by(ORDERINGS.get(sort, "-updated_at")))

    ids = engine.matching_ids(query)
    articles = articles.filter(pk__in=ids)
    if sort in ORDERINGS:
        return list(articles.order_by(ORDERINGS[sort]))
    rank = {pk: position for position, pk in enumerate(ids)}
    return sorted(articles, key=lambda article: rank[article.pk])
