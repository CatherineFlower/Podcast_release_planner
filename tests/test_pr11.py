"""Проверки ключевых сценариев ПР11 Django Forms."""

from datetime import timedelta

import pytest
from django.conf import settings
from django.urls import reverse
from django.utils import timezone

from authors_web.models import User, hash_password
from episodes_web.forms import EpisodeFilterForm, EpisodeForm
from episodes_web.models import Episode
from homepage.auth import SESSION_USER_ID
from podcasts_web.forms import PodcastForm
from podcasts_web.models import Podcast
from topics_web.models import Topic


@pytest.fixture
def pr11_data(db):
    author = User.objects.create(
        name="PR11 Автор",
        login="pr11-author",
        password_hash=hash_password("pass"),
        role=User.Role.AUTHOR,
    )
    topic = Topic.objects.create(name="PR11 Forms")
    podcast = Podcast.objects.create(
        title="PR11 Podcast",
        description="Forms test",
        author=author,
    )
    return author, topic, podcast


def login_domain_user(client, user):
    session = client.session
    session[SESSION_USER_ID] = user.pk
    session.save()


@pytest.mark.django_db
def test_filter_form_validates_date_range(pr11_data):
    form = EpisodeFilterForm(
        data={
            "date_from": "2026-12-20",
            "date_to": "2026-12-10",
            "sort": "date",
        }
    )
    assert not form.is_valid()
    assert form.non_field_errors()


@pytest.mark.django_db
def test_episode_form_rejects_past_date(pr11_data):
    author, topic, podcast = pr11_data
    yesterday = timezone.localdate() - timedelta(days=1)
    form = EpisodeForm(
        data={
            "podcast": podcast.pk,
            "title": "Новый выпуск",
            "topic": topic.pk,
            "author": author.pk,
            "status": Episode.Status.PLANNED,
            "release_date": yesterday.isoformat(),
        },
        current_user=author,
    )
    assert not form.is_valid()
    assert "release_date" in form.errors


@pytest.mark.django_db
def test_create_conflict_cancel_and_reuse_slot(client, pr11_data):
    author, topic, podcast = pr11_data
    login_domain_user(client, author)
    release_date = timezone.localdate() + timedelta(days=20)
    payload = {
        "podcast": podcast.pk,
        "title": "Первый выпуск",
        "topic": topic.pk,
        "author": author.pk,
        "status": Episode.Status.PLANNED,
        "release_date": release_date.isoformat(),
    }

    response = client.post(reverse("episodes_web:create"), payload)
    assert response.status_code == 302
    episode = Episode.objects.get(title="Первый выпуск")

    conflict = payload | {"title": "Второй выпуск"}
    response = client.post(reverse("episodes_web:create"), conflict)
    assert response.status_code == 200
    assert not Episode.objects.filter(title="Второй выпуск").exists()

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

    response = client.post(reverse("episodes_web:create"), conflict)
    assert response.status_code == 302
    assert Episode.objects.filter(title="Второй выпуск").exists()


@pytest.mark.django_db
def test_update_excludes_current_episode(client, pr11_data):
    author, topic, podcast = pr11_data
    login_domain_user(client, author)
    release_date = timezone.localdate() + timedelta(days=25)
    episode = Episode.objects.create(
        podcast=podcast,
        title="Редактируемый выпуск",
        topic=topic,
        author=author,
        status=Episode.Status.PLANNED,
        release_date=release_date,
    )
    payload = {
        "podcast": podcast.pk,
        "title": "Обновлённый выпуск",
        "topic": topic.pk,
        "author": author.pk,
        "status": Episode.Status.PLANNED,
        "release_date": release_date.isoformat(),
    }
    response = client.post(
        reverse("episodes_web:update", kwargs={"episode_id": episode.pk}),
        payload,
    )
    assert response.status_code == 302
    episode.refresh_from_db()
    assert episode.title == "Обновлённый выпуск"


@pytest.mark.django_db
def test_media_and_podcast_form(pr11_data):
    _, _, podcast = pr11_data
    assert settings.MEDIA_URL == "/media/"
    assert str(settings.MEDIA_ROOT).endswith("media")
    assert "cover" in PodcastForm().fields
    assert hasattr(podcast, "cover")
