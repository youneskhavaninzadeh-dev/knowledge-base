from django import template
from django.db.models import Avg, Count, Prefetch, Q

from ..forms import FeedbackForm, RatingForm
from ..models import Reaction, Reply
from ..scoring import breakdown

register = template.Library()


@register.inclusion_tag("quality/panel.html", takes_context=True)
def quality_panel(context, article):
    request = context["request"]
    mine = article.ratings.filter(user=request.user).first()
    can_edit = article.can_edit(request.user)
    feedback = article.feedback.select_related("user").annotate(
        likes=Count("reactions", filter=Q(reactions__value=1)),
        dislikes=Count("reactions", filter=Q(reactions__value=-1)),
    ).prefetch_related(Prefetch("replies", queryset=Reply.objects.select_related("user"))).order_by("resolved", "-created_at")
    my_reactions = dict(
        Reaction.objects.filter(feedback__article=article, user=request.user).values_list("feedback_id", "value")
    )
    items = list(feedback)
    for item in items:
        item.my_reaction = my_reactions.get(item.pk)
    return {
        "article": article,
        "parts": breakdown(article),
        "stats": article.ratings.aggregate(average=Avg("score"), count=Count("id")),
        "rating_form": RatingForm(initial={"score": mine.score if mine else 5}),
        "can_rate": article.author_id != request.user.pk,
        "my_rating": mine,
        "feedback_form": FeedbackForm(),
        # Visible to everyone who can read the article.
        "feedback": items,
        "can_edit": can_edit,
        "csrf_token": context["csrf_token"],
    }
