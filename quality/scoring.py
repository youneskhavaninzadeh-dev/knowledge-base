"""Quality score (0-100) = user ratings (60) + completeness (25) + freshness (15)."""
from django.utils import timezone

from articles.models import Article

PRIOR_MEAN, PRIOR_WEIGHT = 3, 3
FRESH_DAYS, STALE_DAYS = 180, 730


def rating_points(scores):
    # Bayesian average: a single 5-star vote must not outrank many good votes.
    mean = (PRIOR_MEAN * PRIOR_WEIGHT + sum(scores)) / (PRIOR_WEIGHT + len(scores))
    return (mean - 1) / 4 * 60


def completeness_points(summary, body, tag_count):
    checks = [
        (bool(summary.strip()), 7),
        (tag_count >= 2, 6),
        (len(body) >= 300, 7),
        (any(line.startswith("#") for line in body.splitlines()), 5),
    ]
    return sum(points for passed, points in checks if passed)


def freshness_points(age_days):
    if age_days <= FRESH_DAYS:
        return 15
    if age_days >= STALE_DAYS:
        return 0
    return 15 * (STALE_DAYS - age_days) / (STALE_DAYS - FRESH_DAYS)


def breakdown(article):
    parts = {
        "ratings": rating_points(list(article.ratings.values_list("score", flat=True))),
        "completeness": completeness_points(article.summary, article.body, article.tags.count()),
        "freshness": freshness_points((timezone.now() - article.updated_at).days),
    }
    parts = {name: round(value) for name, value in parts.items()}
    parts["total"] = sum(parts.values())
    return parts


def recalculate(article):
    score = breakdown(article)["total"]
    # update() keeps updated_at (content freshness) and the search index untouched.
    Article.objects.filter(pk=article.pk).update(quality_score=score)
    article.quality_score = score
    return score
