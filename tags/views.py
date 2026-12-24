from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from articles.models import Article

from .models import Tag


@login_required
def tag_list(request):
    visible = Article.objects.visible_to(request.user)
    tags = Tag.objects.annotate(total=Count("articles", filter=Q(articles__in=visible))).filter(total__gt=0)
    return render(request, "tags/list.html", {"tags": tags})


@login_required
def tag_detail(request, pk):
    tag = get_object_or_404(Tag, pk=pk)
    articles = tag.articles.visible_to(request.user).select_related("author", "category")
    return render(request, "tags/detail.html", {"tag": tag, "articles": articles})
