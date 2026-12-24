from django.urls import path

from . import views

urlpatterns = [
    path("articles/<int:pk>/star/", views.toggle, name="article-star"),
    path("starred/", views.starred, name="starred"),
]
