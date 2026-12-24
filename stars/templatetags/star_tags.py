from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def is_starred(context, article):
    request = context["request"]
    if not hasattr(request, "_starred_ids"):  # one query per request
        request._starred_ids = set(request.user.stars.values_list("article_id", flat=True))
    return article.pk in request._starred_ids
