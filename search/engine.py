"""SQLite FTS5 index: one row per article, rowid = article id."""
from django.db import connection

from .text import index_text, tokens


def remove(article_id):
    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM search_index WHERE rowid = %s", [article_id])


def index(article):
    remove(article.pk)
    tag_names = " ".join(tag.name for tag in article.tags.all())
    with connection.cursor() as cursor:
        cursor.execute(
            "INSERT INTO search_index (rowid, title, summary, tags, body) VALUES (%s, %s, %s, %s, %s)",
            [article.pk, *map(index_text, (article.title, article.summary, tag_names, article.body))],
        )


def matching_ids(query):
    """Article ids ordered by relevance. All words must match; each matches as a prefix."""
    words = tokens(query)
    if not words:
        return []
    # Tokens are alphanumeric only, so quoting them is safe FTS5 syntax.
    expression = " ".join(f'"{word}"*' for word in words)
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT rowid FROM search_index WHERE search_index MATCH %s "
            "ORDER BY bm25(search_index, 10.0, 5.0, 5.0, 1.0)",
            [expression],
        )
        return [row[0] for row in cursor.fetchall()]
