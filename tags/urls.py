from django.urls import path

from . import views

urlpatterns = [
    path("tags/", views.tag_list, name="tag-list"),
    path("tags/<int:pk>/", views.tag_detail, name="tag-detail"),
]
