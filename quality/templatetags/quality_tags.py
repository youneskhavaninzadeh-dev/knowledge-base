from django import template
from django.db.models import Avg, Count

from ..forms import FeedbackForm, RatingForm
from ..scoring import breakdown

register = template.Library()


@register.inclusion_tag("quality/panel.html", takes_context=True)
def quality_panel(context, article):
    request = context["request"]
    mine = article.ratings.filter(user=request.user).first()
    can_edit = article.can_edit(request.user)
    feedback = article.feedback.select_related("user")
    return {
        "article": article,
        "parts": breakdown(article),
        "stats": article.ratings.aggregate(average=Avg("score"), count=Count("id")),
        "rating_form": RatingForm(initial={"score": mine.score if mine else 5}),
        "can_rate": article.author_id != request.user.pk,
        "my_rating": mine,
        "feedback_form": FeedbackForm(),
        # Editors see all feedback; others see only what they sent themselves.
        "feedback": feedback if can_edit else feedback.filter(user=request.user),
        "can_edit": can_edit,
        "csrf_token": context["csrf_token"],
    }
