from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render

from .forms import SearchForm
from .services import search_articles
from .text import snippet


@login_required
def search(request):
    form = SearchForm(request.GET or None)
    page, results = None, []
    if form.is_bound and form.is_valid():
        data = form.cleaned_data
        page = Paginator(search_articles(request.user, data), 10).get_page(request.GET.get("page"))
        results = [(a, snippet(a.body, data["q"]) or snippet(a.summary, data["q"])) for a in page]
    params = request.GET.copy()
    params.pop("page", None)
    context = {"form": form, "page": page, "results": results, "params": params.urlencode()}
    return render(request, "search/search.html", context)
