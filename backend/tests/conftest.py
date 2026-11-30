import uuid
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from backend.config import get_settings
from backend.db import Base, get_session
from backend.main import app
from backend.modelos import User
from backend.security.passwords import hash_password

TEST_SECRET = "test-secret-with-more-than-32-characters"
OWNER_PASSWORD = "OwnerPassword123"
ACCOUNTANT_PASSWORD = "AccountantPassword123"
OWNER_ID = uuid.UUID("11111111-1111-1111-1111-111111111111")
ACCOUNTANT_ID = uuid.UUID("22222222-2222-2222-2222-222222222222")


@pytest.fixture(autouse=True)
def settings(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setenv("SESSION_SECRET", TEST_SECRET)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def db() -> Iterator[Session]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    with factory() as session:
        session.add_all(
            [
                User(
                    id=OWNER_ID,
                    document="1020304050",
                    name="Dueña Prueba",
                    role="duena",
                    password_hash=hash_password(OWNER_PASSWORD),
                ),
                User(
                    id=ACCOUNTANT_ID,
                    document="9876543",
                    name="Contador Prueba",
                    role="contador",
                    password_hash=hash_password(ACCOUNTANT_PASSWORD),
                ),
            ]
        )
        session.commit()
        yield session


@pytest.fixture
def client(db: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_session] = lambda: db
    # https base_url: the session cookie is Secure and the client only sends it over https.
    yield TestClient(app, base_url="https://testserver")
    app.dependency_overrides.clear()
