"""Initial accounts with a temporary password that must be changed on first login."""

import re
import uuid
from pathlib import Path
from typing import Annotated

import pytest
from fastapi import APIRouter, Depends
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.auth import require_role
from backend.main import app
from backend.modelos import User
from backend.schemas.auth import CurrentUser
from backend.security.passwords import hash_password, verify_password

MIGRATION = Path(__file__).parents[3] / "supabase/migrations/20261130011500_initial_users.sql"
TEMPORARY_PASSWORD = "MagaMakeUp2026"
NEW_PASSWORD = "MiClaveNueva2026"
OWNER_ONLY_PATH = "/api/_test/owner-only"


@pytest.fixture
def owner_only_route():
    router = APIRouter()

    @router.get(OWNER_ONLY_PATH)
    def owner_only(user: Annotated[CurrentUser, Depends(require_role("duena"))]):
        return {"ok": user.name}

    app.include_router(router)
    yield
    app.router.routes[:] = [
        r for r in app.router.routes if getattr(r, "path", "") != OWNER_ONLY_PATH
    ]


def _add_user(db: Session, document: str, role: str, temporary: bool) -> None:
    db.add(
        User(
            id=uuid.uuid4(),
            document=document,
            name=role.capitalize(),
            role=role,
            password_hash=hash_password(TEMPORARY_PASSWORD),
            must_change_password=temporary,
        )
    )
    db.commit()


def _login(client: TestClient, document: str, password: str = TEMPORARY_PASSWORD):
    return client.post("/api/auth/login", json={"document": document, "password": password})


def _change(client: TestClient, current: str, new: str):
    return client.post(
        "/api/auth/password", json={"current_password": current, "new_password": new}
    )


def test_setup_users_migration_creates_three_accounts_with_temporary_password():
    sql = MIGRATION.read_text()
    rows = re.findall(r"\('(\d+)', '([^']+)', '(\w+)', '(\$argon2id\$[^']+)', true\)", sql)

    assert {role for _, _, role, _ in rows} == {"admin", "duena", "contador"}
    for _, _, _, password_hash in rows:
        assert verify_password(password_hash, TEMPORARY_PASSWORD)
    assert "on conflict (document) do nothing" in sql


def test_setup_users_temporary_password_only_allows_me_and_change(
    client: TestClient, db: Session, owner_only_route
):
    _add_user(db, "1111111111", "duena", temporary=True)

    login = _login(client, "1111111111")
    blocked = client.get(OWNER_ONLY_PATH)

    assert login.status_code == 200
    assert login.json()["must_change_password"] is True
    assert client.get("/api/me").json()["must_change_password"] is True
    assert blocked.status_code == 403
    assert blocked.json()["detail"] == "Cambia tu clave temporal para continuar."


def test_setup_users_changing_password_unlocks_the_system(
    client: TestClient, db: Session, owner_only_route
):
    _add_user(db, "1111111111", "duena", temporary=True)
    _login(client, "1111111111")

    response = _change(client, TEMPORARY_PASSWORD, NEW_PASSWORD)

    assert response.status_code == 200
    assert response.json()["must_change_password"] is False
    assert client.get(OWNER_ONLY_PATH).status_code == 200
    assert _login(client, "1111111111").status_code == 401
    assert _login(client, "1111111111", NEW_PASSWORD).status_code == 200


def test_setup_users_wrong_current_password_returns_422_on_the_field(
    client: TestClient, db: Session
):
    _add_user(db, "1111111111", "duena", temporary=True)
    _login(client, "1111111111")

    response = _change(client, "not-my-password", NEW_PASSWORD)

    assert response.status_code == 422
    error = response.json()["detail"][0]
    assert error["loc"][-1] == "current_password"
    assert error["msg"] == "La clave actual no es correcta."


@pytest.mark.parametrize(
    ("new", "message"),
    [
        ("corta", "La clave nueva debe tener al menos 8 caracteres."),
        (TEMPORARY_PASSWORD, "La clave nueva debe ser distinta de la actual."),
    ],
)
def test_setup_users_invalid_new_password_returns_422_on_the_field(
    client: TestClient, db: Session, new: str, message: str
):
    _add_user(db, "1111111111", "duena", temporary=True)
    _login(client, "1111111111")

    response = _change(client, TEMPORARY_PASSWORD, new)

    assert response.status_code == 422
    error = response.json()["detail"][0]
    assert error["loc"][-1] == "new_password"
    assert error["msg"] == message


def test_setup_users_change_password_requires_a_session(client: TestClient):
    assert _change(client, TEMPORARY_PASSWORD, NEW_PASSWORD).status_code == 401


def test_setup_users_admin_passes_every_role_check(
    client: TestClient, db: Session, owner_only_route
):
    _add_user(db, "3333333333", "admin", temporary=False)
    _login(client, "3333333333")

    response = client.get(OWNER_ONLY_PATH)

    assert response.status_code == 200
