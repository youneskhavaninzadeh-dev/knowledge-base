from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.safestring import mark_safe
from django.views.decorators.http import require_POST

from versioning.services import EditConflict, current_number, save_form

from .forms import ArticleForm
from .models import Article
from .rendering import render_markdown


def get_visible_article(request, pk):
    return get_object_or_404(Article.objects.visible_to(request.user), pk=pk)


@login_required
def article_list(request):
    articles = Article.objects.visible_to(request.user).select_related("author", "category")
    page = Paginator(articles, 10).get_page(request.GET.get("page"))
    return render(request, "articles/list.html", {"page": page})


@login_required
def article_detail(request, pk):
    article = get_visible_article(request, pk)
    context = {
        "article": article,
        "body_html": mark_safe(render_markdown(article.body)),
        "can_edit": article.can_edit(request.user),
    }
    return render(request, "articles/detail.html", context)


@login_required
def article_create(request):
    if not request.user.can_write:
        raise PermissionDenied
    form = ArticleForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.instance.author = request.user
        article = save_form(form, request.user, form.cleaned_data["change_note"] or "ایجاد مقاله")
        messages.success(request, "مقاله ساخته شد.")
        return redirect(article)
    return render(request, "articles/form.html", {"form": form, "heading": "مقاله جدید"})


@login_required
def article_edit(request, pk):
    article = get_visible_article(request, pk)
    if not article.can_edit(request.user):
        raise PermissionDenied
    form = ArticleForm(request.POST or None, instance=article, initial={"base_version": current_number(article)})
    if request.method == "POST" and form.is_valid():
        try:
            article = save_form(
                form, request.user, form.cleaned_data["change_note"], form.cleaned_data["base_version"] or 0
            )
        except EditConflict:
            form.add_error(None, "این مقاله پس از باز کردن فرم تغییر کرده است. متن خود را کپی کنید، صفحه ویرایش را دوباره باز کنید و تغییرات را اعمال کنید.")
        else:
            messages.success(request, "تغییرات ذخیره شد.")
            return redirect(article)
    return render(request, "articles/form.html", {"form": form, "heading": "ویرایش مقاله"})


@login_required
@require_POST
def article_delete(request, pk):
    article = get_visible_article(request, pk)
    if not request.user.is_kb_admin:
        raise PermissionDenied
    article.delete()
    messages.success(request, "مقاله حذف شد.")
    return redirect("article-list")
