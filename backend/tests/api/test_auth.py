from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.auth import require_role
from backend.main import app
from backend.modelos import User
from backend.schemas.auth import CurrentUser
from backend.security.passwords import hash_password
from backend.security.tokens import COOKIE_NAME, create_token
from backend.tests.conftest import ACCOUNTANT_PASSWORD, OWNER_ID, OWNER_PASSWORD


def _login(client: TestClient, document: str, password: str):
    return client.post("/api/auth/login", json={"document": document, "password": password})


def test_setup_login_right_document_and_password_logs_in(client: TestClient):
    response = _login(client, "1.020.304.050", OWNER_PASSWORD)

    assert response.status_code == 200
    assert response.json() == {
        "document": "1020304050",
        "name": "Dueña Prueba",
        "role": "duena",
        "must_change_password": False,
    }
    cookie = response.headers["set-cookie"].lower()
    assert cookie.startswith(f"{COOKIE_NAME}=")
    for attribute in ("httponly", "secure", "samesite=lax", "path=/"):
        assert attribute in cookie


def test_setup_login_me_returns_the_logged_in_user(client: TestClient):
    _login(client, "9876543", ACCOUNTANT_PASSWORD)

    response = client.get("/api/me")

    assert response.status_code == 200
    assert response.json()["role"] == "contador"


def test_setup_login_wrong_password_returns_generic_401(client: TestClient):
    response = _login(client, "1020304050", "wrong-password")

    assert response.status_code == 401
    assert response.json()["detail"] == "El documento o la clave no son correctos."
    assert "set-cookie" not in response.headers


def test_setup_login_unknown_document_looks_like_wrong_password(client: TestClient):
    response = _login(client, "5555555", OWNER_PASSWORD)

    assert response.status_code == 401
    assert response.json()["detail"] == "El documento o la clave no son correctos."


def test_setup_login_document_with_letters_returns_422_with_message(client: TestClient):
    response = _login(client, "12AB45", OWNER_PASSWORD)

    assert response.status_code == 422
    error = response.json()["detail"][0]
    assert error["loc"][-1] == "document"
    assert error["msg"] == "Escribe tu número de documento, solo números."


def test_setup_login_empty_password_returns_422_with_message(client: TestClient):
    response = _login(client, "1020304050", "")

    assert response.status_code == 422
    assert response.json()["detail"][0]["msg"] == "Escribe tu clave."


def test_setup_login_five_failed_attempts_lock_for_15_minutes(client: TestClient, db: Session):
    for _ in range(5):
        assert _login(client, "1020304050", "wrong").status_code == 401

    locked = _login(client, "1020304050", OWNER_PASSWORD)

    assert locked.status_code == 429
    assert (
        locked.json()["detail"] == "Demasiados intentos fallidos. Intenta de nuevo en 15 minutos."
    )
    db.get(User, OWNER_ID).locked_until = datetime.now(UTC) - timedelta(seconds=1)
    db.commit()
    assert _login(client, "1020304050", OWNER_PASSWORD).status_code == 200
    assert db.get(User, OWNER_ID).failed_attempts == 0


def test_setup_login_inactive_user_cannot_log_in(client: TestClient, db: Session):
    db.get(User, OWNER_ID).is_active = False
    db.commit()

    assert _login(client, "1020304050", OWNER_PASSWORD).status_code == 401


def test_setup_login_me_without_cookie_returns_401(client: TestClient):
    response = client.get("/api/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Inicia sesión para continuar."


def test_setup_login_tampered_or_expired_token_returns_401(client: TestClient, db: Session):
    user = db.get(User, OWNER_ID)
    expired = create_token(user.id, user.password_hash, datetime.now(UTC) - timedelta(days=1))
    valid = create_token(user.id, user.password_hash)

    for token in (expired, valid[:-2] + "xx", "not-a-jwt"):
        client.cookies.set(COOKIE_NAME, token, domain="testserver")
        assert client.get("/api/me").status_code == 401
        client.cookies.clear()


def test_setup_login_password_change_ends_open_sessions(client: TestClient, db: Session):
    _login(client, "1020304050", OWNER_PASSWORD)
    assert client.get("/api/me").status_code == 200

    db.get(User, OWNER_ID).password_hash = hash_password("NewPassword123")
    db.commit()

    assert client.get("/api/me").status_code == 401


def test_setup_login_logout_clears_the_cookie(client: TestClient):
    _login(client, "1020304050", OWNER_PASSWORD)

    response = client.post("/api/auth/logout")

    assert response.status_code == 204
    assert client.get("/api/me").status_code == 401


def test_setup_login_require_role_blocks_other_roles(client: TestClient):
    router = APIRouter()
    path = "/api/_test/owner-only"

    @router.get(path)
    def owner_only(user: Annotated[CurrentUser, Depends(require_role("duena"))]):
        return {"ok": user.name}

    app.include_router(router)
    try:
        _login(client, "9876543", ACCOUNTANT_PASSWORD)
        accountant = client.get(path)
        _login(client, "1020304050", OWNER_PASSWORD)
        owner = client.get(path)
    finally:
        app.router.routes[:] = [r for r in app.router.routes if getattr(r, "path", "") != path]

    assert accountant.status_code == 403
    assert accountant.json()["detail"] == "No tienes permiso para hacer esta acción."
    assert owner.status_code == 200
