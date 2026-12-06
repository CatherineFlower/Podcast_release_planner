from django.urls import reverse
import pytest

from authors_web.models import User


@pytest.mark.django_db
def test_registration_login_and_profile(client):
    password = "Strong-Podcast-45!"
    response = client.post(reverse("authors_web:register"), {
        "username": "new-author", "name": "New author",
        "email": "new@example.test", "password1": password,
        "password2": password,
    })
    assert response.status_code == 302
    user = User.objects.get(username="new-author")
    assert user.check_password(password)
    assert user.password != password
    assert client.login(username=user.username, password=password)
    response = client.post(reverse("authors_web:profile_edit"), {
        "name": "Updated", "email": "updated@example.test",
        "username": "cannot-change",
    })
    assert response.status_code == 302
    user.refresh_from_db()
    assert user.name == "Updated"
    assert user.username == "new-author"
    assert client.post(reverse("homepage:logout")).status_code == 302
    assert client.get(reverse("episodes_web:episodes")).status_code == 302
