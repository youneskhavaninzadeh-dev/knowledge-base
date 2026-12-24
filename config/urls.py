from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from home.views import home

urlpatterns = [
    path("", home, name="home"),
    path("admin/", admin.site.urls),
    path("", include("accounts.urls")),
    path("", include("stars.urls")),
    path("", include("articles.urls")),
    path("", include("tags.urls")),
    path("", include("search.urls")),
    path("", include("versioning.urls")),
    path("", include("quality.urls")),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
