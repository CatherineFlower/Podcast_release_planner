from django.urls import path

from . import views

app_name = "podcasts_web"

urlpatterns = [
    path("", views.PodcastListView.as_view(), name="podcasts"),
    path("<int:podcast_id>/edit/", views.PodcastUpdateView.as_view(),
         name="update"),
    path("<int:podcast_id>/", views.PodcastDetailView.as_view(),
         name="detail"),
    path(
        "slug/<str:slug>/",
        views.PodcastSlugDetailView.as_view(),
        name="detail_slug",
    ),
]
