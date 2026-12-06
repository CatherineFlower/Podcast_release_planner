import hashlib

import pytest
from django.contrib.auth import get_user_model

from authors_web.hashers import wrap_legacy_hash

pytestmark = [pytest.mark.django_db, pytest.mark.models, pytest.mark.auth]


def test_password_hash_and_user_model(author, password):
    assert isinstance(author, get_user_model())
    assert author.password != password
    assert author.password.startswith("pbkdf2_sha256$")
    assert author.check_password(password)
    assert not author.check_password("wrong-password")
    assert str(author) == author.name


def test_legacy_password_upgrades_to_django_hash(author, password):
    digest = hashlib.sha256(password.encode()).hexdigest()
    author.password = wrap_legacy_hash(digest)
    author.save(update_fields=["password"])
    assert author.check_password(password)
    author.refresh_from_db()
    assert author.password.startswith("pbkdf2_sha256$")
