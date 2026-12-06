"""Именованные маршруты общей части сайта ПР13."""

from django.urls import path

from . import views

app_name = "homepage"

urlpatterns = [
    path("", views.HomePageView.as_view(), name="index"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path(
        "statistics/",
        views.statistics,
        name="statistics",
    ),
]
