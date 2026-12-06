from datetime import timedelta

import pytest
from django.utils import timezone

from episodes_web.forms import EpisodeFilterForm, EpisodeForm
from episodes_web.models import Episode

pytestmark = [pytest.mark.django_db, pytest.mark.forms]


def test_past_date_rejected(author, episode_payload):
    data = episode_payload | {
        "release_date": (timezone.localdate() - timedelta(days=1)).isoformat(),
    }
    form = EpisodeForm(data=data, current_user=author)
    assert not form.is_valid()
    assert "release_date" in form.errors


def test_conflicting_episode_rejected(author, episode_payload, episode):
    form = EpisodeForm(data=episode_payload, current_user=author)
    assert not form.is_valid()
    assert "активный выпуск" in str(form.non_field_errors())


@pytest.mark.parametrize("status", [
    Episode.Status.CANCELLED, Episode.Status.PUBLISHED,
])
def test_inactive_slot_can_be_reused(
    author, episode_payload, episode, status,
):
    # Историческая запись в данном слоте не является активной.
    episode.status = status
    episode.save(update_fields=["status"])
    form = EpisodeForm(data=episode_payload, current_user=author)
    assert form.is_valid(), form.errors


def test_update_excludes_itself(author, episode, episode_payload):
    form = EpisodeForm(
        data=episode_payload, instance=episode, current_user=author,
    )
    assert form.is_valid(), form.errors


def test_filter_range_invalid():
    form = EpisodeFilterForm({
        "date_from": "2026-12-20", "date_to": "2026-12-10",
    })
    assert not form.is_valid()
    assert form.non_field_errors()


def test_forged_author_is_ignored(author, other_author, episode_payload):
    form = EpisodeForm(
        data=episode_payload | {"author": other_author.pk},
        current_user=author,
    )
    assert form.is_valid(), form.errors
    assert form.cleaned_data["author"] == author


def test_foreign_podcast_rejected(author, other_podcast, episode_payload):
    form = EpisodeForm(
        data=episode_payload | {"podcast": other_podcast.pk},
        current_user=author,
    )
    assert not form.is_valid()
    assert "podcast" in form.errors
