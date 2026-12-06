from datetime import timedelta

import pytest

from episodes_web.models import Episode

pytestmark = [pytest.mark.django_db, pytest.mark.models]


@pytest.fixture
def status_episodes(episode_factory, podcast, future_date):
    planned = episode_factory(podcast)
    cancelled = episode_factory(podcast, status=Episode.Status.CANCELLED)
    published = episode_factory(
        podcast, status=Episode.Status.PUBLISHED,
        release_date=future_date - timedelta(days=20),
    )
    return planned, cancelled, published


def test_manager_methods(status_episodes, future_date):
    planned, cancelled, published = status_episodes
    assert list(Episode.objects.active()) == [planned]
    assert list(Episode.objects.cancelled()) == [cancelled]
    assert list(Episode.objects.completed()) == [published]
    assert list(Episode.objects.published()) == [published]
    assert set(Episode.objects.for_date(future_date)) == {planned, cancelled}


@pytest.mark.parametrize("method,index", [
    pytest.param("active", 0, id="active"),
    pytest.param("cancelled", 1, id="cancelled"),
    pytest.param("completed", 2, id="completed"),
])
def test_queryset_by_status(status_episodes, method, index):
    result = getattr(Episode.objects, method)()
    assert list(result) == [status_episodes[index]]


def test_invalid_status_raises(episode):
    original = episode.status
    with pytest.raises(ValueError, match="Недопустимый статус"):
        episode.change_status("invalid")
    episode.refresh_from_db()
    assert episode.status == original
