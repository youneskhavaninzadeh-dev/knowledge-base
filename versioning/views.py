from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from articles.views import get_visible_article

from . import services


def _editable(request, pk):
    # History may contain unpublished text, so it is limited to people who can edit.
    article = get_visible_article(request, pk)
    if not article.can_edit(request.user):
        raise PermissionDenied
    return article


@login_required
def history(request, pk):
    article = _editable(request, pk)
    versions = article.versions.select_related("editor")
    return render(request, "versioning/history.html", {"article": article, "versions": versions})


@login_required
def version_detail(request, pk, number):
    """Show what a version changed compared with the one before it."""
    article = _editable(request, pk)
    version = get_object_or_404(article.versions, number=number)
    previous = article.versions.filter(number__lt=number).first() or version
    context = {"article": article, "version": version, "lines": services.diff(previous, version)}
    return render(request, "versioning/version.html", context)


@login_required
@require_POST
def restore(request, pk, number):
    article = _editable(request, pk)
    services.restore(get_object_or_404(article.versions, number=number), request.user)
    messages.success(request, f"نسخه {number} بازگردانی شد.")
    return redirect(article)
