"""Именованные маршруты выпусков ПР13."""

from django.urls import path

from . import views

app_name = "episodes_web"

urlpatterns = [
    path("", views.EpisodeListView.as_view(), name="episodes"),
    path("create/", views.EpisodeCreateView.as_view(), name="create"),
    path(
        "<int:episode_id>/edit/",
        views.EpisodeUpdateView.as_view(),
        name="update",
    ),
    path(
        "<int:episode_id>/cancel/",
        views.EpisodeCancelView.as_view(),
        name="cancel",
    ),
    path(
        "<int:episode_id>/",
        views.EpisodeDetailView.as_view(),
        name="detail",
    ),
]
