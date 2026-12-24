from django.urls import path

from . import views

urlpatterns = [
    path("users/", views.user_list, name="user-list"),
    path("users/new/", views.user_create, name="user-create"),
    path("users/<int:pk>/", views.user_edit, name="user-edit"),
    path("profile/", views.profile, name="profile"),
    path("profile/password/", views.ChangePasswordView.as_view(), name="password-change"),
]
