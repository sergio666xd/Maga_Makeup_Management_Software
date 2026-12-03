import pytest

from backend.db import normalize_url
from backend.security import tokens
from backend.security.document import is_valid_document, normalize_document
from backend.security.passwords import hash_password, verify_password


def test_setup_login_document_is_stripped_of_dots_and_spaces():
    assert normalize_document(" 1.020.304-050 ") == "1020304050"


def test_setup_login_document_is_5_to_12_digits():
    assert is_valid_document("12345")
    assert is_valid_document("123456789012")
    assert not is_valid_document("1234")
    assert not is_valid_document("1234567890123")
    assert not is_valid_document("12A456")


def test_setup_login_password_is_stored_as_argon2_hash():
    password_hash = hash_password("SafePassword123")

    assert password_hash.startswith("$argon2id$")
    assert "SafePassword123" not in password_hash
    assert verify_password(password_hash, "SafePassword123")
    assert not verify_password(password_hash, "other")
    assert not verify_password("not-a-hash", "SafePassword123")


def test_setup_login_short_secret_cannot_sign_tokens(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("SESSION_SECRET", "short")
    tokens.get_settings.cache_clear()

    with pytest.raises(RuntimeError, match="SESSION_SECRET"):
        tokens.create_token(900001, "hash")


def test_setup_db_supabase_url_uses_psycopg():
    assert normalize_url("postgres://u:p@h:5432/db") == "postgresql+psycopg://u:p@h:5432/db"
    assert normalize_url("postgresql://u:p@h/db") == "postgresql+psycopg://u:p@h/db"
    assert normalize_url("postgresql+psycopg://u@h/db") == "postgresql+psycopg://u@h/db"


def test_setup_ids_session_token_carries_the_integer_user_id():
    token = tokens.create_token(7, "hash")

    assert tokens.read_token(token)[0] == 7


def test_setup_ids_old_session_with_uuid_user_id_is_rejected():
    # Sessions opened before the integer ids (migration 20261203003000) carry a UUID: they end
    # and the person logs in again.
    token = tokens.create_token("11111111-1111-1111-1111-111111111111", "hash")  # type: ignore[arg-type]

    with pytest.raises(tokens.InvalidToken):
        tokens.read_token(token)
