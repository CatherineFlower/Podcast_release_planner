import pytest

from episodes_web.models import Episode
from podcasts_web.models import Podcast

pytestmark = [pytest.mark.django_db, pytest.mark.models]


def test_podcast_and_episode_relations(podcast, episode, author, topic):
    saved = Podcast.objects.get(pk=podcast.pk)
    saved_episode = Episode.objects.get(pk=episode.pk)
    assert saved.author == author
    assert saved.description == "Учебный подкаст"
    assert str(saved) == saved.title
    assert saved_episode.podcast == saved
    assert saved_episode.author == author
    assert saved_episode.topic == topic
    assert saved.episodes.get() == saved_episode
    assert saved.title_length == len(saved.title)
