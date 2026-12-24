from django.urls import path

from . import views

urlpatterns = [
    path("articles/<int:pk>/rate/", views.rate, name="article-rate"),
    path("articles/<int:pk>/feedback/", views.send_feedback, name="article-feedback"),
    path("feedback/<int:pk>/resolve/", views.resolve_feedback, name="feedback-resolve"),
    path("quality/", views.report, name="quality-report"),
]
