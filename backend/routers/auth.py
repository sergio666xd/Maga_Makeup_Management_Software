"""Log in, log out and the logged-in user."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from backend.auth import logged_in_user, session_user, to_current_user
from backend.db import get_session
from backend.modelos import User
from backend.schemas.auth import ChangePasswordRequest, CurrentUser, LoginRequest
from backend.security.tokens import COOKIE_NAME, SESSION_DURATION, create_token
from backend.servicios.auth import (
    InvalidCredentials,
    SamePassword,
    UserLocked,
    WrongCurrentPassword,
    authenticate,
    change_password,
)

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

    _set_session_cookie(response, user)
    return to_current_user(user)


@router.post("/auth/password", response_model=CurrentUser)
def update_password(
    body: ChangePasswordRequest,
    response: Response,
    user: Annotated[User, Depends(logged_in_user)],
    session: Annotated[Session, Depends(get_session)],
) -> CurrentUser:
    try:
        user = change_password(session, user, body.current_password, body.new_password)
    except WrongCurrentPassword as error:
        raise _field_error("current_password", str(error)) from error
    except SamePassword as error:
        raise _field_error("new_password", str(error)) from error
    # The old token stops working (its fingerprint changed): give a new one.
    _set_session_cookie(response, user)
    return to_current_user(user)


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response) -> None:
    response.delete_cookie(COOKIE_NAME, **_COOKIE_OPTIONS)


@router.get("/me", response_model=CurrentUser)
def me(user: Annotated[CurrentUser, Depends(session_user)]) -> CurrentUser:
    return user


def _set_session_cookie(response: Response, user: User) -> None:
    response.set_cookie(
        COOKIE_NAME,
        create_token(user.id, user.password_hash),
        max_age=int(SESSION_DURATION.total_seconds()),
        **_COOKIE_OPTIONS,
    )


def _field_error(field: str, message: str) -> HTTPException:
    """422 with the same shape as Pydantic's errors, so the frontend shows it on the field."""
    detail = [{"loc": ["body", field], "msg": message, "type": field}]
    return HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail)
