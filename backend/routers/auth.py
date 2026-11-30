"""Log in, log out and the logged-in user."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from backend.auth import current_user
from backend.db import get_session
from backend.schemas.auth import CurrentUser, LoginRequest
from backend.security.tokens import COOKIE_NAME, SESSION_DURATION, create_token
from backend.servicios.auth import InvalidCredentials, UserLocked, authenticate

router = APIRouter(tags=["auth"])

_COOKIE_OPTIONS = {"httponly": True, "secure": True, "samesite": "lax", "path": "/"}


@router.post("/auth/login", response_model=CurrentUser)
def login(
    body: LoginRequest,
    response: Response,
    session: Annotated[Session, Depends(get_session)],
) -> CurrentUser:
    try:
        user = authenticate(session, body.document, body.password)
    except InvalidCredentials as error:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(error)) from error
    except UserLocked as error:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, str(error)) from error

    response.set_cookie(
        COOKIE_NAME,
        create_token(user.id, user.password_hash),
        max_age=int(SESSION_DURATION.total_seconds()),
        **_COOKIE_OPTIONS,
    )
    return CurrentUser(document=user.document, name=user.name, role=user.role)


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response) -> None:
    response.delete_cookie(COOKIE_NAME, **_COOKIE_OPTIONS)


@router.get("/me", response_model=CurrentUser)
def me(user: Annotated[CurrentUser, Depends(current_user)]) -> CurrentUser:
    return user
