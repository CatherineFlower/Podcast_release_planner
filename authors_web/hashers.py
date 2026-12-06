"""Безопаснее перенести старые SHA-256-хеши без исходных паролей."""

import hashlib

from django.contrib.auth.hashers import PBKDF2PasswordHasher


class LegacySHA256Hasher(PBKDF2PasswordHasher):
    algorithm = "pbkdf2_legacy_sha256"

    def encode(self, password, salt, iterations=None):
        digest = hashlib.sha256(password.encode("utf-8")).hexdigest()
        return self.encode_digest(digest, salt, iterations)

    def encode_digest(self, digest, salt, iterations=None):
        return super().encode(digest, salt, iterations)


def wrap_legacy_hash(digest):
    hasher = LegacySHA256Hasher()
    return hasher.encode_digest(digest, hasher.salt())
