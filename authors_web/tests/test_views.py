import re

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management import call_command
from django.urls import reverse

from episodes_web.models import Episode

pytestmark = [pytest.mark.django_db, pytest.mark.auth]


def test_register_and_confirmation(client, registration_data):
    response = client.post(reverse("authors_web:register"), registration_data)
    assert response.url == reverse("authors_web:register_done")
    assert response.status_code == 302
    user = get_user_model().objects.get(username=registration_data["username"])
    assert user.check_password(registration_data["password1"])
    assert client.get(response.url).status_code == 200


def test_login_and_logout(client, author, password):
    login = reverse("homepage:login")
    invalid = client.post(
        login, {"username": author.username, "password": "bad"},
    )
    assert invalid.status_code == 200
    assert invalid.context["form"].errors
    response = client.post(
        login, {"username": author.username, "password": password},
    )
    assert response.status_code == 302
    assert str(author.pk) == client.session["_auth_user_id"]
    assert client.get(reverse("homepage:logout")).status_code == 405
    assert client.post(reverse("homepage:logout")).status_code == 302
    assert "_auth_user_id" not in client.session


def test_profile_updates_only_self(author_client, author, other_author):
    response = author_client.post(reverse("authors_web:profile_edit"), {
        "name": "Updated author", "email": "update@example.test",
        "username": "forged", "role": "admin", "pk": other_author.pk,
    })
    assert response.status_code == 302
    author.refresh_from_db()
    other_author.refresh_from_db()
    assert author.name == "Updated author"
    assert author.email == "update@example.test"
    assert author.username == "author_one"
    assert author.role == "author"
    assert other_author.name == "Second author"


def test_password_change_keeps_session(author_client, author, password):
    new_password = "Changed-Password-941!"
    response = author_client.post(reverse("homepage:password_change"), {
        "old_password": password, "new_password1": new_password,
        "new_password2": new_password,
    })
    assert response.status_code == 302
    author.refresh_from_db()
    assert author.check_password(new_password)
    assert author_client.get(reverse("authors_web:profile")).status_code == 200


def test_password_reset_mail_and_token(client, author, mailoutbox):
    response = client.post(reverse("homepage:password_reset"), {
        "email": author.email,
    })
    assert response.status_code == 302
    assert len(mailoutbox) == 1
    assert mailoutbox[0].to == [author.email]
    match = re.search(r"https?://[^\s]+/reset/[^\s]+", mailoutbox[0].body)
    assert match
    reset_url = match.group(0)
    response = client.get(reset_url)
    assert response.status_code == 302
    password = "Reset-Password-384!"
    response = client.post(response.url, {
        "new_password1": password, "new_password2": password,
    })
    assert response.status_code == 302
    author.refresh_from_db()
    assert author.check_password(password)
    response = client.get(reset_url)
    assert response.status_code == 200
    assert not response.context["validlink"]


def test_unknown_email_does_not_send_message(client, mailoutbox):
    response = client.post(reverse("homepage:password_reset"), {
        "email": "nonexistent@example.test",
    })
    assert response.status_code == 302
    assert len(mailoutbox) == 0


@pytest.mark.access
def test_manager_permissions(author_client, author, other_episode):
    call_command("setup_episode_managers", username=author.username)
    author = get_user_model().objects.get(pk=author.pk)
    assert author.has_perm("episodes_web.view_episode")
    assert author.has_perm("episodes_web.change_episode")
    assert author.has_perm("episodes_web.cancel_episode")
    route = reverse(
        "episodes_web:detail", kwargs={"episode_id": other_episode.pk},
    )
    assert author_client.get(route).status_code == 200
    cancel = reverse(
        "episodes_web:cancel", kwargs={"episode_id": other_episode.pk},
    )
    assert author_client.post(cancel).status_code == 302
    other_episode.refresh_from_db()
    assert other_episode.status == Episode.Status.CANCELLED
    author.groups.clear()
    assert author_client.get(route).status_code == 404
    permission = Permission.objects.get(
        codename="view_episode", content_type__app_label="episodes_web",
    )
    author.user_permissions.add(permission)
    assert author_client.get(route).status_code == 200
    author.user_permissions.remove(permission)
    assert author_client.get(route).status_code == 404
