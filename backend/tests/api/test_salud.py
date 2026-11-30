from fastapi.testclient import TestClient

from backend.main import app

cliente = TestClient(app)


def test_setup_salud_responde_ok():
    respuesta = cliente.get("/api/salud")

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["estado"] == "ok"
    assert cuerpo["servicio"] == "maga-makeup-api"
    assert cuerpo["version"]


def test_setup_documentacion_bajo_api():
    assert cliente.get("/api/docs").status_code == 200
    assert cliente.get("/api/openapi.json").status_code == 200


def test_setup_rutas_fuera_de_api_no_existen():
    assert cliente.get("/salud").status_code == 404
