"""Проверки ключевых сценариев ПР13 Class-Based Views."""

from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from django.views.generic import (
    CreateView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from authors_web.models import User, hash_password
from episodes_web.models import Episode
from episodes_web.views import (
    EpisodeCreateView,
    EpisodeDetailView,
    EpisodeListView,
    EpisodeUpdateView,
)
from homepage.auth import SESSION_USER_ID
from homepage.views import HomePageView
from podcast_planner.utils import DataMixin
from podcasts_web.models import Podcast
from topics_web.models import Topic


@pytest.fixture
def pr13_data(db):
    author = User.objects.create(
        name="PR13 Автор",
        login="pr13-author",
        password_hash=hash_password("pass"),
        role=User.Role.AUTHOR,
    )
    topic = Topic.objects.create(name="PR13 CBV")
    podcast = Podcast.objects.create(
        title="PR13 Podcast",
        description="CBV test",
        author=author,
    )
    return author, topic, podcast


def login_domain_user(client, user):
    session = client.session
    session[SESSION_USER_ID] = user.pk
    session.save()


def test_views_use_required_cbv_classes():
    assert issubclass(HomePageView, TemplateView)
    assert issubclass(EpisodeListView, ListView)
    assert issubclass(EpisodeDetailView, DetailView)
    assert issubclass(EpisodeCreateView, CreateView)
    assert issubclass(EpisodeUpdateView, UpdateView)
    assert issubclass(EpisodeListView, DataMixin)


@pytest.mark.django_db
def test_homepage_template_view(client, pr13_data):
    author, _, _ = pr13_data
    login_domain_user(client, author)
    response = client.get(reverse("homepage:index"))
    assert response.status_code == 200
    assert response.context["title"] == "Главная"


@pytest.mark.django_db
def test_listview_paginates_and_filters(client, pr13_data):
    author, topic, podcast = pr13_data
    login_domain_user(client, author)
    start = timezone.localdate() + timedelta(days=10)
    for number in range(6):
        Episode.objects.create(
            podcast=podcast,
            title=f"PR13 выпуск {number}",
            topic=topic,
            author=author,
            status=Episode.Status.PLANNED,
            release_date=start + timedelta(days=number),
        )

    response = client.get(reverse("episodes_web:episodes"))
    assert response.status_code == 200
    assert response.context["is_paginated"] is True
    assert len(response.context["episodes"]) == 5

    response = client.get(
        reverse("episodes_web:episodes"),
        {"q": "выпуск 5", "sort": "date"},
    )
    assert response.status_code == 200
    assert response.context["total_episodes"] == 1


@pytest.mark.django_db
def test_detailview_and_missing_object(client, pr13_data):
    author, topic, podcast = pr13_data
    login_domain_user(client, author)
    episode = Episode.objects.create(
        podcast=podcast,
        title="PR13 Detail",
        topic=topic,
        author=author,
        status=Episode.Status.PLANNED,
        release_date=timezone.localdate() + timedelta(days=15),
    )
    response = client.get(
        reverse("episodes_web:detail", kwargs={"episode_id": episode.pk})
    )
    assert response.status_code == 200
    assert response.context["episode"] == episode

    response = client.get(
        reverse("episodes_web:detail", kwargs={"episode_id": 999999})
    )
    assert response.status_code == 404


@pytest.mark.django_db
def test_create_update_and_cancel_cbv(client, pr13_data):
    author, topic, podcast = pr13_data
    login_domain_user(client, author)
    release_date = timezone.localdate() + timedelta(days=30)
    payload = {
        "podcast": podcast.pk,
        "title": "PR13 CreateView",
        "topic": topic.pk,
        "author": author.pk,
        "status": Episode.Status.PLANNED,
        "release_date": release_date.isoformat(),
    }

    response = client.post(reverse("episodes_web:create"), payload)
    assert response.status_code == 302
    episode = Episode.objects.get(title="PR13 CreateView")
    assert episode.author == author

    update_payload = payload | {"title": "PR13 UpdateView"}
    response = client.post(
        reverse("episodes_web:update", kwargs={"episode_id": episode.pk}),
        update_payload,
    )
    assert response.status_code == 302
    episode.refresh_from_db()
    assert episode.title == "PR13 UpdateView"

    response = client.get(
        reverse("episodes_web:cancel", kwargs={"episode_id": episode.pk})
    )
    assert response.status_code == 405

    response = client.post(
        reverse("episodes_web:cancel", kwargs={"episode_id": episode.pk})
    )
    assert response.status_code == 302
    episode.refresh_from_db()
    assert episode.status == Episode.Status.CANCELLED
