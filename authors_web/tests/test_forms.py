import pytest

from authors_web.forms import CustomUserCreationForm, ProfileForm

pytestmark = [pytest.mark.django_db, pytest.mark.forms, pytest.mark.auth]


def test_registration_valid(registration_data):
    form = CustomUserCreationForm(registration_data)
    assert form.is_valid(), form.errors
    user = form.save()
    assert user.username == registration_data["username"]
    assert user.check_password(registration_data["password1"])
    assert not user.is_staff and not user.is_superuser


@pytest.mark.parametrize("field,value,error_field", [
    ("username", "author_one", "username"),
    ("email", "FIRST@example.test", "email"),
    ("password2", "different-password", "password2"),
])
def test_registration_invalid(
    author, registration_data, field, value, error_field,
):
    form = CustomUserCreationForm(registration_data | {field: value})
    assert not form.is_valid()
    assert error_field in form.errors


def test_profile_cannot_change_role_or_login(author):
    form = ProfileForm(instance=author)
    assert set(form.fields) == {"name", "email"}
