"""Own authentication (ADR 0003): read the token from the session cookie and load the user.

Dependencies for routers:
- `current_user`: anyone logged in who already changed their temporary password. The three
  roles reach the same business modules (only their panel's focus changes), so business
  endpoints use this one.
- `require_role("admin")`: WhatsApp Cloud API settings, templates and system status.
  The `admin` role passes every `require_role`.
- `session_user` / `logged_in_user`: logged in, even with a temporary password. Only for
  `/api/me`, the password change and logout.
"""

from collections.abc import Callable
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.db import get_session
from backend.modelos import User
from backend.schemas.auth import CurrentUser, Role
from backend.security.tokens import COOKIE_NAME, InvalidToken, password_fingerprint, read_token

ADMIN_ROLE: Role = "admin"

NOT_LOGGED_IN_MESSAGE = "Inicia sesión para continuar."
FORBIDDEN_MESSAGE = "No tienes permiso para hacer esta acción."
MUST_CHANGE_PASSWORD_MESSAGE = "Cambia tu clave temporal para continuar."


def to_current_user(user: User) -> CurrentUser:
    return CurrentUser(
        document=user.document,
        name=user.name,
        role=user.role,
        must_change_password=user.must_change_password,
    )


def logged_in_user(
    session: Annotated[Session, Depends(get_session)],
    token: Annotated[str | None, Cookie(alias=COOKIE_NAME)] = None,
) -> User:
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, NOT_LOGGED_IN_MESSAGE)
    try:
        user_id, fingerprint = read_token(token)
    except InvalidToken as error:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, NOT_LOGGED_IN_MESSAGE) from error
    user = session.get(User, user_id)
    if (
        user is None
        or not user.is_active
        or password_fingerprint(user.password_hash) != fingerprint
    ):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, NOT_LOGGED_IN_MESSAGE)
    return user


def session_user(user: Annotated[User, Depends(logged_in_user)]) -> CurrentUser:
    return to_current_user(user)


def current_user(user: Annotated[CurrentUser, Depends(session_user)]) -> CurrentUser:
    if user.must_change_password:
        raise HTTPException(status.HTTP_403_FORBIDDEN, MUST_CHANGE_PASSWORD_MESSAGE)
    return user


def require_role(*roles: Role) -> Callable[..., CurrentUser]:
    def dependency(user: Annotated[CurrentUser, Depends(current_user)]) -> CurrentUser:
        if user.role != ADMIN_ROLE and user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, FORBIDDEN_MESSAGE)
        return user

    return dependency
