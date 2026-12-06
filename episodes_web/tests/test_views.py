from datetime import timedelta

import pytest
from django.test import Client
from django.urls import reverse

from episodes_web.models import Episode

pytestmark = [pytest.mark.django_db, pytest.mark.views]


def url(name, episode=None):
    kwargs = {"episode_id": episode.pk} if episode else {}
    return reverse(f"episodes_web:{name}", kwargs=kwargs)


def test_list_shows_only_own_episodes(
    author_client, episode, other_episode, episode_factory, podcast,
):
    second = episode_factory(podcast, title="Второй выпуск")
    response = author_client.get(url("episodes"))
    assert response.status_code == 200
    assert {row["id"] for row in response.context["episodes"]} == {
        episode.pk, second.pk,
    }
    assert response.context["total_episodes"] == 2


def test_second_user_list(client, other_author, other_episode, episode):
    client.force_login(other_author)
    response = client.get(url("episodes"))
    assert response.status_code == 200
    assert [row["id"] for row in response.context["episodes"]] == [
        other_episode.pk,
    ]


def test_detail_context_and_missing(author_client, episode, podcast):
    response = author_client.get(url("detail", episode))
    assert response.status_code == 200
    assert response.context["episode"] == episode
    assert podcast.title in response.content.decode()
    missing = reverse("episodes_web:detail", kwargs={"episode_id": 999999})
    assert author_client.get(missing).status_code == 404


@pytest.mark.access
@pytest.mark.parametrize("route", ["episodes", "create", "detail", "update"])
def test_anonymous_redirects_to_login(client, episode, route):
    target = url(route, episode if route in {"detail", "update"} else None)
    response = client.get(target)
    assert response.status_code == 302
    assert response.url == f"{reverse('homepage:login')}?next={target}"


@pytest.mark.access
def test_foreign_detail_update_cancel_are_forbidden(
    author_client, episode, other_episode, episode_payload,
):
    assert author_client.get(url("detail", episode)).status_code == 200
    assert author_client.get(url("detail", other_episode)).status_code == 404
    original_title = other_episode.title
    original_status = other_episode.status
    assert author_client.get(url("update", other_episode)).status_code == 404
    response = author_client.post(
        url("update", other_episode), episode_payload,
    )
    assert response.status_code == 404
    response = author_client.post(url("cancel", other_episode))
    assert response.status_code == 404
    other_episode.refresh_from_db()
    assert other_episode.title == original_title
    assert other_episode.status == original_status


def test_create_owner_server_side(
    author_client, author, other_author, episode_payload,
):
    response = author_client.post(url("create"), episode_payload | {
        "author": other_author.pk,
    })
    assert response.status_code == 302
    saved = Episode.objects.get(title=episode_payload["title"])
    assert saved.author == author


def test_update_preserves_pk_and_owner(
    author_client, episode, episode_payload, author, other_author, future_date,
):
    date = future_date + timedelta(days=2)
    data = episode_payload | {
        "title": "Изменённый выпуск", "release_date": date.isoformat(),
        "author": other_author.pk,
    }
    count = Episode.objects.count()
    response = author_client.post(url("update", episode), data)
    assert response.status_code == 302
    episode.refresh_from_db()
    assert episode.title == data["title"]
    assert episode.release_date == date
    assert episode.author == author
    assert Episode.objects.count() == count


def test_cancel_post_only(author_client, episode):
    response = author_client.get(url("cancel", episode))
    assert response.status_code == 405
    episode.refresh_from_db()
    assert episode.status == Episode.Status.PLANNED
    response = author_client.post(url("cancel", episode))
    assert response.status_code == 302
    episode.refresh_from_db()
    assert episode.status == Episode.Status.CANCELLED


@pytest.mark.parametrize("status", [
    Episode.Status.CANCELLED, Episode.Status.PUBLISHED,
])
def test_cancel_inactive_does_not_change_status(
    author_client, episode, status,
):
    episode.status = status
    episode.save(update_fields=["status"])
    response = author_client.post(url("cancel", episode))
    assert response.status_code == 302
    episode.refresh_from_db()
    assert episode.status == status


def test_create_conflict_does_not_save(
    author_client, episode, episode_payload,
):
    count = Episode.objects.count()
    response = author_client.post(url("create"), episode_payload)
    assert response.status_code == 200
    assert response.context["form"].non_field_errors()
    assert Episode.objects.count() == count


def test_cancel_requires_csrf(author, episode):
    client = Client(enforce_csrf_checks=True)
    client.force_login(author)
    response = client.post(url("cancel", episode))
    assert response.status_code == 403
    episode.refresh_from_db()
    assert episode.status == Episode.Status.PLANNED
    client.get(url("detail", episode))
    token = client.cookies["csrftoken"].value
    response = client.post(
        url("cancel", episode), {"csrfmiddlewaretoken": token},
    )
    assert response.status_code == 302
    episode.refresh_from_db()
    assert episode.status == Episode.Status.CANCELLED


@pytest.mark.access
def test_filter_cannot_leak_foreign_episodes(
    author_client, episode, other_episode, other_podcast,
):
    response = author_client.get(
        url("episodes"), {"podcast": other_podcast.pk},
    )
    assert response.status_code == 200
    assert response.context["form"].errors
    assert [row["id"] for row in response.context["episodes"]] == [episode.pk]
