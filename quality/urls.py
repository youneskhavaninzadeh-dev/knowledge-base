from django.urls import path

from . import views

urlpatterns = [
    path("articles/<int:pk>/rate/", views.rate, name="article-rate"),
    path("articles/<int:pk>/feedback/", views.send_feedback, name="article-feedback"),
    path("feedback/<int:pk>/resolve/", views.resolve_feedback, name="feedback-resolve"),
    path("feedback/<int:pk>/react/", views.react, name="feedback-react"),
    path("feedback/<int:pk>/reply/", views.reply, name="feedback-reply"),
    path("quality/", views.report, name="quality-report"),
]
