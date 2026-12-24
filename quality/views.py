from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from articles.models import Article
from articles.views import get_visible_article

from .forms import FeedbackForm, RatingForm, ReplyForm
from .models import Feedback, Rating, Reaction


@login_required
@require_POST
def rate(request, pk):
    article = get_visible_article(request, pk)
    if article.author_id == request.user.pk:
        raise PermissionDenied
    form = RatingForm(request.POST)
    if form.is_valid():
        Rating.objects.update_or_create(
            article=article, user=request.user, defaults={"score": form.cleaned_data["score"]}
        )
        messages.success(request, "امتیاز شما ثبت شد.")
    else:
        messages.error(request, "امتیاز باید بین ۱ تا ۵ باشد.")
    return redirect(article)


@login_required
@require_POST
def send_feedback(request, pk):
    article = get_visible_article(request, pk)
    form = FeedbackForm(request.POST)
    if form.is_valid():
        form.instance.article, form.instance.user = article, request.user
        form.save()
        messages.success(request, "بازخورد شما ارسال شد.")
    else:
        messages.error(request, "متن بازخورد خالی یا بیش از حد طولانی است.")
    return redirect(article)


@login_required
@require_POST
def resolve_feedback(request, pk):
    feedback = get_object_or_404(Feedback, pk=pk)
    article = get_visible_article(request, feedback.article_id)
    if not article.can_edit(request.user):
        raise PermissionDenied
    feedback.resolved = True
    feedback.save(update_fields=["resolved"])
    messages.success(request, "بازخورد رسیدگی‌شده علامت خورد.")
    return redirect(article)


@login_required
def report(request):
    """Weakest articles first. Authors see their own, admins see all."""
    if not request.user.can_write:
        raise PermissionDenied
    articles = Article.objects.all() if request.user.is_kb_admin else request.user.articles.all()
    articles = articles.select_related("author").annotate(
        open_feedback=Count("feedback", filter=Q(feedback__resolved=False))
    ).order_by("quality_score", "-open_feedback")
    return render(request, "quality/report.html", {"articles": articles})


def _visible_feedback(request, pk):
    feedback = get_object_or_404(Feedback, pk=pk)
    return feedback, get_visible_article(request, feedback.article_id)


def _back_to(article, feedback):
    return redirect(f"{article.get_absolute_url()}#feedback-{feedback.pk}")


@login_required
@require_POST
def react(request, pk):
    feedback, article = _visible_feedback(request, pk)
    value = {"like": 1, "dislike": -1}.get(request.POST.get("kind"))
    if value:
        with transaction.atomic():
            current = Reaction.objects.filter(feedback=feedback, user=request.user).first()
            if current and current.value == value:
                current.delete()  # pressing the same button again withdraws it
            else:
                Reaction.objects.update_or_create(feedback=feedback, user=request.user, defaults={"value": value})
    return _back_to(article, feedback)


@login_required
@require_POST
def reply(request, pk):
    feedback, article = _visible_feedback(request, pk)
    form = ReplyForm(request.POST)
    if form.is_valid():
        form.instance.feedback, form.instance.user = feedback, request.user
        form.save()
    else:
        messages.error(request, "متن پاسخ خالی یا بیش از حد طولانی است.")
    return _back_to(article, feedback)
