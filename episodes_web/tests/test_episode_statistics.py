import pytest
from django.urls import reverse

from episodes_web.models import Episode

pytestmark = [pytest.mark.django_db, pytest.mark.views]


def test_personal_statistics(
    author_client, podcast, episode_factory, other_episode,
):
    episode_factory(podcast, status=Episode.Status.PLANNED)
    episode_factory(podcast, status=Episode.Status.CANCELLED)
    episode_factory(podcast, status=Episode.Status.PUBLISHED)
    response = author_client.get(reverse("homepage:statistics"))
    assert response.status_code == 200
    assert response.context["dashboard"]["episode_count"] == 3
    assert response.context["dashboard"]["published_count"] == 1
    assert response.context["personal"] is True
