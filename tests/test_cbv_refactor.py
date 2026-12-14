"""Регрессия: все прикладные маршруты используют CBV после ПР15."""

from urllib.parse import unquote

import pytest
from django.conf import settings
from django.test import Client
from django.urls import resolve, reverse
from django.utils.module_loading import import_string
from django.views import View
from django.views.generic import DetailView, ListView, UpdateView

from authors_web.models import User
from podcasts_web.models import Podcast
from topics_web.models import Topic


@pytest.mark.parametrize("name, kwargs", [
    ("homepage:index", {}),
    ("homepage:statistics", {}),
    ("homepage:login", {}),
    ("homepage:logout", {}),
    ("homepage:password_change", {}),
    ("homepage:password_change_done", {}),
    ("homepage:password_reset", {}),
    ("homepage:password_reset_done", {}),
    ("homepage:password_reset_confirm", {"uidb64": "MQ", "token": "abc"}),
    ("homepage:password_reset_complete", {}),
    ("authors_web:authors", {}),
    ("authors_web:register", {}),
    ("authors_web:register_done", {}),
    ("authors_web:profile", {}),
    ("authors_web:profile_edit", {}),
    ("topics_web:topics", {}),
    ("podcasts_web:podcasts", {}),
    ("podcasts_web:detail", {"podcast_id": 1}),
    ("podcasts_web:detail_slug", {"slug": "подкаст"}),
    ("podcasts_web:update", {"podcast_id": 1}),
    ("episodes_web:episodes", {}),
    ("episodes_web:detail", {"episode_id": 1}),
    ("episodes_web:create", {}),
    ("episodes_web:update", {"episode_id": 1}),
    ("episodes_web:cancel", {"episode_id": 1}),
    ("catch_all_404", {"path": "missing/path/"}),
])
def test_app_routes_are_cbv(name, kwargs):
    callback = resolve(unquote(reverse(name, kwargs=kwargs))).func
    assert issubclass(callback.view_class, View)


def test_error_handlers_are_cbv():
    from podcast_planner.urls import handler404

    assert issubclass(import_string(handler404).view_class, View)
    callback = import_string(settings.CSRF_FAILURE_VIEW)
    assert issubclass(callback.view_class, View)


def test_podcast_generic_classes():
    from podcasts_web.views import (
        PodcastDetailView, PodcastListView, PodcastSlugDetailView,
        PodcastUpdateView,
    )

    assert issubclass(PodcastListView, ListView)
    assert issubclass(PodcastDetailView, DetailView)
    assert issubclass(PodcastSlugDetailView, PodcastDetailView)
    assert issubclass(PodcastUpdateView, UpdateView)


@pytest.mark.django_db
def test_podcast_read_access(author_client, podcast, episode, other_podcast):
    response = author_client.get(reverse("podcasts_web:podcasts"))
    assert response.status_code == 200
    assert list(response.context["podcasts"]) == [podcast]
    detail = reverse("podcasts_web:detail", args=[podcast.pk])
    for url in (detail, podcast.get_absolute_url()):
        response = author_client.get(url)
        assert response.status_code == 200
        assert response.context["podcast"] == podcast
        assert list(response.context["podcast_episodes"]) == [episode]
    for url in (
        reverse("podcasts_web:detail", args=[other_podcast.pk]),
        other_podcast.get_absolute_url(),
    ):
        assert author_client.get(url).status_code == 403
    missing = reverse("podcasts_web:detail", args=[999999])
    assert author_client.get(missing).status_code == 404


@pytest.mark.django_db
def test_author_cannot_manage_catalogs(author_client, podcast):
    for url in (
        reverse("authors_web:authors"), reverse("topics_web:topics"),
        reverse("podcasts_web:update", args=[podcast.pk]),
    ):
        assert author_client.get(url).status_code == 403
        assert author_client.post(url).status_code == 403
    url = reverse("podcasts_web:podcasts")
    assert author_client.post(url).status_code == 403


@pytest.mark.django_db
def test_admin_creates_author_topic_and_podcast(admin_client, author):
    authors_url = reverse("authors_web:authors")
    topics_url = reverse("topics_web:topics")
    podcasts_url = reverse("podcasts_web:podcasts")
    assert admin_client.get(authors_url).status_code == 200
    assert admin_client.get(topics_url).status_code == 200
    assert admin_client.get(podcasts_url).status_code == 200
    response = admin_client.post(authors_url, {
        "name": "CBV Author", "login": "cbv_author",
        "password": "Complex-Demo-741!",
    })
    assert response.status_code == 302
    new_author = User.objects.get(username="cbv_author")
    assert new_author.role == User.Role.AUTHOR
    assert new_author.check_password("Complex-Demo-741!")
    assert admin_client.post(topics_url, {"name": "CBV"}).status_code == 302
    assert Topic.objects.filter(name="CBV").exists()
    response = admin_client.post(podcasts_url, {
        "title": "Новый подкаст", "description": "Описание",
        "author_id": author.pk,
    })
    assert response.status_code == 302
    podcast = Podcast.objects.get(title="Новый подкаст")
    assert podcast.author == author
    assert admin_client.get(podcast.get_absolute_url()).status_code == 200


@pytest.mark.django_db
def test_admin_updates_podcast(admin_client, podcast, author):
    url = reverse("podcasts_web:update", args=[podcast.pk])
    response = admin_client.get(url)
    assert response.status_code == 200
    assert "cover" in response.context["form"].fields
    response = admin_client.post(url, {
        "title": "Изменённый подкаст", "description": "Новое описание",
        "author": author.pk,
    })
    assert response.status_code == 302
    assert response.url == reverse("podcasts_web:detail", args=[podcast.pk])
    podcast.refresh_from_db()
    assert podcast.title == "Изменённый подкаст"
    assert podcast.description == "Новое описание"
    assert podcast.author == author


@pytest.mark.django_db
def test_error_responses(client, author, episode):
    assert client.get("/missing/path/").status_code == 404
    csrf_client = Client(enforce_csrf_checks=True)
    csrf_client.force_login(author)
    url = reverse("episodes_web:cancel", args=[episode.pk])
    assert csrf_client.post(url).status_code == 403
