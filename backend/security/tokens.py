"""Session tokens: JWT signed by the backend (HS256) carried in an httpOnly cookie."""

import hashlib
import uuid
from datetime import UTC, datetime, timedelta

import jwt

from backend.config import get_settings

COOKIE_NAME = "maga_session"  # The frontend (src/proxy.ts) uses the same name.
SESSION_DURATION = timedelta(hours=12)
ALGORITHM = "HS256"
ISSUER = "maga-makeup-api"
MIN_SECRET_LENGTH = 32


class InvalidToken(Exception):
    pass


def _secret() -> str:
    secret = get_settings().session_secret
    if len(secret) < MIN_SECRET_LENGTH:
        raise RuntimeError(f"SESSION_SECRET must be at least {MIN_SECRET_LENGTH} characters")
    return secret


def password_fingerprint(password_hash: str) -> str:
    """Changes when the password changes, so a password change ends open sessions."""
    return hashlib.sha256(password_hash.encode()).hexdigest()[:16]


def create_token(user_id: uuid.UUID, password_hash: str, now: datetime | None = None) -> str:
    now = now or datetime.now(UTC)
    claims = {
        "sub": str(user_id),
        "iss": ISSUER,
        "iat": now,
        "exp": now + SESSION_DURATION,
        "pwd": password_fingerprint(password_hash),
    }
    return jwt.encode(claims, _secret(), algorithm=ALGORITHM)


def read_token(token: str) -> tuple[uuid.UUID, str]:
    """Check signature, issuer and expiry. Return (user id, password fingerprint)."""
    try:
        claims = jwt.decode(
            token,
            _secret(),
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            options={"require": ["sub", "exp", "iat", "iss", "pwd"]},
        )
        return uuid.UUID(claims["sub"]), str(claims["pwd"])
    except (jwt.PyJWTError, ValueError) as error:
        raise InvalidToken from error
