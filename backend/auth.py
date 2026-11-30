"""Own authentication (ADR 0003): read the token from the session cookie and load the user.

Dependencies for routers:
- `current_user`: anyone logged in.
- `require_role("duena")`, `require_role("contador")`, `require_role("duena", "contador")`.
"""

from collections.abc import Callable
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.db import get_session
from backend.modelos import User
from backend.schemas.auth import CurrentUser, Role
from backend.security.tokens import COOKIE_NAME, InvalidToken, password_fingerprint, read_token

NOT_LOGGED_IN_MESSAGE = "Inicia sesión para continuar."
FORBIDDEN_MESSAGE = "No tienes permiso para hacer esta acción."


def current_user(
    session: Annotated[Session, Depends(get_session)],
    token: Annotated[str | None, Cookie(alias=COOKIE_NAME)] = None,
) -> CurrentUser:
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
    return CurrentUser(document=user.document, name=user.name, role=user.role)


def require_role(*roles: Role) -> Callable[..., CurrentUser]:
    def dependency(user: Annotated[CurrentUser, Depends(current_user)]) -> CurrentUser:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, FORBIDDEN_MESSAGE)
        return user

    return dependency
