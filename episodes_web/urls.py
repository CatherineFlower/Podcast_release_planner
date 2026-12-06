"""Именованные маршруты выпусков ПР11."""

from django.urls import path

from . import views

app_name = "episodes_web"

urlpatterns = [
    path("", views.episodes, name="episodes"),
    path("create/", views.episode_create, name="create"),
    path(
        "<int:episode_id>/edit/",
        views.episode_update,
        name="update",
    ),
    path(
        "<int:episode_id>/cancel/",
        views.episode_cancel,
        name="cancel",
    ),
    path(
        "<int:episode_id>/",
        views.episode_detail,
        name="detail",
    ),
]
