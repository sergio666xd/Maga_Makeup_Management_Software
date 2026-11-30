"""Password hashing with Argon2id (argon2-cffi with its recommended defaults)."""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

MIN_PASSWORD_LENGTH = 8

_hasher = PasswordHasher()

# Hash of a password nobody knows. It's verified when the document doesn't exist so the
# response takes the same time and doesn't reveal which documents are registered.
DUMMY_HASH = _hasher.hash("dummy-password-that-never-matches")


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def needs_rehash(password_hash: str) -> bool:
    return _hasher.check_needs_rehash(password_hash)
