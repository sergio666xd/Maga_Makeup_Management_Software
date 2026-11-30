from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_setup_health_returns_ok():
    response = client.get("/api/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "maga-makeup-api"
    assert body["version"]


def test_setup_docs_live_under_api():
    assert client.get("/api/docs").status_code == 200
    assert client.get("/api/openapi.json").status_code == 200


def test_setup_no_routes_outside_api():
    assert client.get("/health").status_code == 404
