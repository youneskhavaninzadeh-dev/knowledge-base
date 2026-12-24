from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from articles.models import Article
from articles.views import get_visible_article

from .models import Star


@login_required
@require_POST
def toggle(request, pk):
    article = get_visible_article(request, pk)
    star, created = Star.objects.get_or_create(article=article, user=request.user)
    if not created:
        star.delete()
    return redirect(article)


@login_required
def starred(request):
    articles = (
        Article.objects.visible_to(request.user)
        .filter(stars__user=request.user)
        .select_related("author", "category")
        .order_by("-stars__created_at")
    )
    return render(request, "stars/list.html", {"articles": articles})
