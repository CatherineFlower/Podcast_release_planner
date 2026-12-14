"""Именованные маршруты авторов."""

from django.urls import path

from . import views

app_name = "authors_web"

urlpatterns = [
    path("", views.AuthorListView.as_view(), name="authors"),
    path("register/", views.RegisterView.as_view(), name="register"),
    path("register-done/", views.RegisterDoneView.as_view(),
         name="register_done"),
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("profile/edit/", views.ProfileUpdateView.as_view(),
         name="profile_edit"),
]
