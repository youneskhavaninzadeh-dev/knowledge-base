from django.urls import path

from . import views

urlpatterns = [
    path("users/", views.user_list, name="user-list"),
    path("users/new/", views.user_create, name="user-create"),
    path("users/<int:pk>/", views.user_edit, name="user-edit"),
    path("request-account/", views.request_account, name="request-account"),
    path("requests/", views.request_list, name="request-list"),
    path("requests/<int:pk>/approve/", views.request_approve, name="request-approve"),
    path("requests/<int:pk>/reject/", views.request_reject, name="request-reject"),
    path("profile/", views.profile, name="profile"),
    path("profile/password/", views.ChangePasswordView.as_view(), name="password-change"),
]
