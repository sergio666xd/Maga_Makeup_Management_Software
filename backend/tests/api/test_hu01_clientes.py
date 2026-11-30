"""HU01 · E3 Cliente no registrado y E4 Teléfono obligatorio."""

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.modelos import Cliente

NUEVO = {
    "nombre": "Camila Restrepo",
    "telefono": "301 222 3344",
    "direccion_trabajo": "CC Unicentro, local 120",
    "direccion_residencia": "Carrera 70 # 1-10",
    "numero_local": "120",
}


def _campos(respuesta) -> dict[str, str]:
    return {error["loc"][-1]: error["msg"] for error in respuesta.json()["detail"]}


def test_hu01_e3_telefono_inexistente_avisa_que_el_cliente_no_existe(duena: TestClient):
    respuesta = duena.get("/api/clientes", params={"telefono": "3019998877"})

    assert respuesta.status_code == 404
    assert respuesta.json()["detail"] == "No hay un cliente con ese teléfono."


def test_hu01_e3_busca_cliente_existente_por_telefono_con_espacios(duena: TestClient, cliente):
    respuesta = duena.get("/api/clientes", params={"telefono": "300 555 0112"})

    assert respuesta.status_code == 200
    assert respuesta.json()["nombre"] == "Laura Gómez"


def test_hu01_e3_registra_cliente_nuevo_y_queda_disponible(duena: TestClient):
    respuesta = duena.post("/api/clientes", json=NUEVO)

    assert respuesta.status_code == 201
    creado = respuesta.json()
    assert creado["telefono"] == "3012223344"
    assert creado["acepta_whatsapp"] is False
    assert duena.get("/api/clientes", params={"telefono": "3012223344"}).status_code == 200


def test_hu01_e4_cliente_sin_telefono_no_se_guarda(duena: TestClient, db: Session):
    sin_telefono = {**NUEVO, "telefono": ""}

    respuesta = duena.post("/api/clientes", json=sin_telefono)

    assert respuesta.status_code == 422
    assert _campos(respuesta) == {"telefono": "El teléfono es obligatorio."}
    assert db.scalar(select(func.count()).select_from(Cliente)) == 0


def test_hu01_e4_cliente_sin_campo_telefono_no_se_guarda(duena: TestClient):
    datos = {k: v for k, v in NUEVO.items() if k != "telefono"}

    respuesta = duena.post("/api/clientes", json=datos)

    assert respuesta.status_code == 422
    assert _campos(respuesta)["telefono"] == "El teléfono es obligatorio."


def test_hu01_e4_telefono_que_no_es_celular_se_rechaza(duena: TestClient):
    respuesta = duena.post("/api/clientes", json={**NUEVO, "telefono": "604 444 5566"})

    assert respuesta.status_code == 422
    assert _campos(respuesta)["telefono"] == "Escribe un celular de 10 dígitos que empiece por 3."


def test_hu01_e4_telefono_repetido_responde_409(duena: TestClient, cliente):
    respuesta = duena.post("/api/clientes", json={**NUEVO, "telefono": "3005550112"})

    assert respuesta.status_code == 409
    assert respuesta.json()["detail"] == "Ya hay un cliente registrado con ese teléfono."


def test_hu01_cliente_exige_nombre_y_direcciones(duena: TestClient):
    respuesta = duena.post("/api/clientes", json={"telefono": "3012223344"})

    assert respuesta.status_code == 422
    assert _campos(respuesta) == {
        "nombre": "Escribe el nombre del cliente.",
        "direccion_trabajo": "Escribe la dirección de trabajo.",
        "direccion_residencia": "Escribe la dirección de residencia.",
    }


def test_hu01_clientes_exige_sesion(client: TestClient):
    assert client.get("/api/clientes", params={"telefono": "3005550112"}).status_code == 401
