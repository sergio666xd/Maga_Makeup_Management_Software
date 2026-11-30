"""Log in with document and password, with a temporary lockout after failed attempts."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.modelos import User
from backend.security.document import normalize_document
from backend.security.passwords import DUMMY_HASH, hash_password, needs_rehash, verify_password

MAX_FAILED_ATTEMPTS = 5
LOCKOUT_DURATION = timedelta(minutes=15)

INVALID_CREDENTIALS_MESSAGE = "El documento o la clave no son correctos."


class InvalidCredentials(Exception):
    pass


class UserLocked(Exception):
    def __init__(self, minutes: int):
        self.minutes = minutes
        unit = "minuto" if minutes == 1 else "minutos"
        super().__init__(f"Demasiados intentos fallidos. Intenta de nuevo en {minutes} {unit}.")


def _as_utc(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=UTC)


def authenticate(
    session: Session, document: str, password: str, now: datetime | None = None
) -> User:
    now = now or datetime.now(UTC)
    user = session.scalar(select(User).where(User.document == normalize_document(document)))

    if user is None or not user.is_active:
        verify_password(DUMMY_HASH, password)  # same response time
        raise InvalidCredentials(INVALID_CREDENTIALS_MESSAGE)

    if user.locked_until and _as_utc(user.locked_until) > now:
        remaining = _as_utc(user.locked_until) - now
        raise UserLocked(max(1, -(-int(remaining.total_seconds()) // 60)))

    if not verify_password(user.password_hash, password):
        user.failed_attempts += 1
        if user.failed_attempts >= MAX_FAILED_ATTEMPTS:
            user.failed_attempts = 0
            user.locked_until = now + LOCKOUT_DURATION
        session.commit()
        raise InvalidCredentials(INVALID_CREDENTIALS_MESSAGE)

    user.failed_attempts = 0
    user.locked_until = None
    if needs_rehash(user.password_hash):
        user.password_hash = hash_password(password)
    session.commit()
    return user


class WrongCurrentPassword(Exception):
    pass


class SamePassword(Exception):
    pass


WRONG_CURRENT_PASSWORD_MESSAGE = "La clave actual no es correcta."
SAME_PASSWORD_MESSAGE = "La clave nueva debe ser distinta de la actual."


def change_password(session: Session, user: User, current: str, new: str) -> User:
    """Change the password and clear the temporary-password flag. Ends other sessions."""
    if not verify_password(user.password_hash, current):
        raise WrongCurrentPassword(WRONG_CURRENT_PASSWORD_MESSAGE)
    if new == current:
        raise SamePassword(SAME_PASSWORD_MESSAGE)
    user.password_hash = hash_password(new)
    user.must_change_password = False
    session.commit()
    return user
