"""Общие изолированные данные для тестов Django (ПР15)."""

from datetime import timedelta

import pytest
from django.utils import timezone

from episodes_web.models import Episode
from podcasts_web.models import Podcast
from topics_web.models import Topic


@pytest.fixture
def password():
    return "Robust-Podcast-73!"


@pytest.fixture
def author(db, django_user_model, password):
    return django_user_model.objects.create_user(
        username="author_one", name="First author",
        email="first@example.test", password=password,
    )


@pytest.fixture
def other_author(db, django_user_model, password):
    return django_user_model.objects.create_user(
        username="author_two", name="Second author",
        email="second@example.test", password=password,
    )


@pytest.fixture
def author_client(client, author):
    client.force_login(author)
    return client


@pytest.fixture
def topic(db):
    return Topic.objects.create(name="Python")


@pytest.fixture
def podcast(author):
    return Podcast.objects.create(
        title="Подкаст о Python", description="Учебный подкаст",
        author=author,
    )


@pytest.fixture
def other_podcast(other_author):
    return Podcast.objects.create(
        title="Другой подкаст", description="Другой автор",
        author=other_author,
    )


@pytest.fixture
def future_date():
    return timezone.localdate() + timedelta(days=14)


@pytest.fixture
def episode_factory(db, topic, future_date):
    def create(podcast, **kwargs):
        data = {
            "podcast": podcast, "author": podcast.author, "topic": topic,
            "title": "Планирование выпуска", "release_date": future_date,
            "status": Episode.Status.PLANNED,
        }
        data.update(kwargs)
        return Episode.objects.create(**data)
    return create


@pytest.fixture
def episode(episode_factory, podcast):
    return episode_factory(podcast)


@pytest.fixture
def other_episode(episode_factory, other_podcast):
    return episode_factory(other_podcast, title="Чужой выпуск")


@pytest.fixture
def episode_payload(podcast, author, topic, future_date):
    return {
        "podcast": podcast.pk, "author": author.pk, "topic": topic.pk,
        "title": "Новый выпуск о Python", "status": Episode.Status.PLANNED,
        "release_date": future_date.isoformat(),
    }


@pytest.fixture
def registration_data(password):
    return {
        "username": "fresh_author", "name": "New author",
        "email": "fresh@example.test", "password1": password,
        "password2": password,
    }
