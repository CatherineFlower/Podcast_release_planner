import pytest
from django.urls import resolve, reverse

pytestmark = pytest.mark.views


@pytest.mark.parametrize("name,kwargs,expected", [
    ("episodes", {}, "/episodes/"),
    ("create", {}, "/episodes/create/"),
    ("detail", {"episode_id": 42}, "/episodes/42/"),
    ("update", {"episode_id": 42}, "/episodes/42/edit/"),
    ("cancel", {"episode_id": 42}, "/episodes/42/cancel/"),
])
def test_episode_urls(name, kwargs, expected):
    route = f"episodes_web:{name}"
    assert reverse(route, kwargs=kwargs) == expected
    assert resolve(expected).view_name == route
