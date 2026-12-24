from django.urls import path

from . import views

urlpatterns = [
    path("articles/<int:pk>/history/", views.history, name="article-history"),
    path("articles/<int:pk>/history/<int:number>/", views.version_detail, name="version-detail"),
    path("articles/<int:pk>/history/<int:number>/restore/", views.restore, name="version-restore"),
]
