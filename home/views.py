from django.shortcuts import render

from articles.models import Article
from tags.models import Tag


def home(request):
    """Public landing page for visitors, personal dashboard for signed-in users."""
    if not request.user.is_authenticated:
        # No article data here: the knowledge base is private.
        return render(request, "home/landing.html")
    visible = Article.objects.visible_to(request.user).select_related("author", "category")
    context = {
        "article_count": visible.count(),
        "tag_count": Tag.objects.filter(articles__in=visible).distinct().count(),
        "star_count": visible.filter(stars__user=request.user).count(),
        "recent": visible.order_by("-updated_at")[:4],
        "best": visible.order_by("-quality_score", "-updated_at")[:4],
    }
    return render(request, "home/dashboard.html", context)
