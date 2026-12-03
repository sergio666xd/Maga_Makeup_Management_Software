"""HU03 · Calcular total y si el pedido requiere cuota inicial (RN01).

Productos de prueba (conftest): Labial mate $25.000 y Polvo compacto $38.000.
"""

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.modelos import Pedido


def _linea(producto, cantidad: int) -> dict:
    return {"producto_id": producto.id, "cantidad": cantidad}


def _calcular(cliente_http: TestClient, lineas: list[dict], modalidad_pago=None):
    return cliente_http.post(
        "/api/pedidos/calculo", json={"lineas": lineas, "modalidad_pago": modalidad_pago}
    )


def _campos(respuesta) -> dict[str, str]:
    return {error["loc"][-1]: error["msg"] for error in respuesta.json()["detail"]}


def test_hu03_e1_total_es_suma_de_cantidad_por_valor_unitario(duena: TestClient, productos):
    labial, polvo = productos

    respuesta = _calcular(duena, [_linea(labial, 2), _linea(polvo, 1)])

    assert respuesta.status_code == 200
    calculo = respuesta.json()
    assert calculo["total"] == 2 * 25_000 + 38_000
    assert [
        (linea["cantidad"], linea["valor_unitario"], linea["subtotal"])
        for linea in calculo["lineas"]
    ] == [
        (2, 25_000, 50_000),
        (1, 38_000, 38_000),
    ]


def test_hu03_e1_producto_repetido_suma_sus_cantidades(duena: TestClient, productos):
    labial, _ = productos

    respuesta = _calcular(duena, [_linea(labial, 1), _linea(labial, 2)])

    assert respuesta.json()["total"] == 75_000
    assert len(respuesta.json()["lineas"]) == 1


def test_hu03_e2_total_se_recalcula_al_agregar_quitar_o_cambiar_cantidad(
    duena: TestClient, productos
):
    labial, polvo = productos

    inicial = _calcular(duena, [_linea(labial, 1)]).json()["total"]
    con_otro_producto = _calcular(duena, [_linea(labial, 1), _linea(polvo, 1)]).json()["total"]
    con_mas_cantidad = _calcular(duena, [_linea(labial, 3), _linea(polvo, 1)]).json()["total"]
    sin_el_labial = _calcular(duena, [_linea(polvo, 1)]).json()["total"]

    assert (inicial, con_otro_producto, con_mas_cantidad, sin_el_labial) == (
        25_000,
        63_000,
        113_000,
        38_000,
    )


def test_hu03_e3_credito_desde_100000_requiere_cuota(duena: TestClient, productos):
    labial, polvo = productos

    exacto = _calcular(duena, [_linea(labial, 4)], "credito")  # $100.000 justos (inclusive)
    mayor = _calcular(duena, [_linea(labial, 2), _linea(polvo, 2)], "credito")

    assert exacto.json()["total"] == 100_000
    assert exacto.json()["requiere_cuota_inicial"] is True
    assert mayor.json()["requiere_cuota_inicial"] is True


def test_hu03_e3_credito_desde_100000_sin_cuota_se_guarda_cuota_inicial_por_fijar(
    duena: TestClient, cliente, productos
):
    labial, _ = productos

    respuesta = duena.post(
        "/api/pedidos",
        json={
            "cliente_id": cliente.id,
            "modalidad_pago": "credito",
            "lineas": [_linea(labial, 4)],
        },
    )

    assert respuesta.status_code == 201
    pedido = respuesta.json()
    assert pedido["total"] == 100_000
    assert pedido["estado"] == "cuota_inicial_por_fijar"
    assert pedido["estado_pago"] is None
    assert pedido["requiere_cuota_inicial"] is True


def test_hu03_e4_contado_no_requiere_cuota_sin_importar_el_valor(duena: TestClient, productos):
    labial, _ = productos

    respuesta = _calcular(duena, [_linea(labial, 8)], "contado")

    assert respuesta.json()["total"] == 200_000
    assert respuesta.json()["requiere_cuota_inicial"] is False


def test_hu03_e4_credito_menor_a_100000_no_requiere_cuota(duena: TestClient, productos):
    labial, polvo = productos

    respuesta = _calcular(duena, [_linea(labial, 1), _linea(polvo, 1)], "credito")

    assert respuesta.json()["total"] == 63_000
    assert respuesta.json()["requiere_cuota_inicial"] is False


def test_hu03_e4_pedidos_sin_cuota_se_guardan_registrados(duena: TestClient, cliente, productos):
    labial, _ = productos
    base = {"cliente_id": cliente.id, "lineas": [_linea(labial, 1)]}

    credito = duena.post("/api/pedidos", json={**base, "modalidad_pago": "credito"}).json()
    contado = duena.post(
        "/api/pedidos", json={**base, "modalidad_pago": "contado", "lineas": [_linea(labial, 8)]}
    ).json()

    assert (credito["estado"], credito["requiere_cuota_inicial"]) == ("registrado", False)
    assert (contado["estado"], contado["requiere_cuota_inicial"]) == ("registrado", False)


def test_hu03_sin_modalidad_aun_no_se_sabe_si_requiere_cuota(duena: TestClient, productos):
    labial, _ = productos

    respuesta = _calcular(duena, [_linea(labial, 4)])

    assert respuesta.status_code == 200
    assert respuesta.json()["requiere_cuota_inicial"] is None


def test_hu03_calculo_no_guarda_nada(duena: TestClient, db: Session, productos):
    labial, _ = productos

    _calcular(duena, [_linea(labial, 4)], "credito")

    assert db.scalar(select(func.count()).select_from(Pedido)) == 0


def test_hu03_calculo_valida_productos_y_cantidades(duena: TestClient, productos):
    labial, _ = productos

    sin_lineas = _calcular(duena, [])
    cantidad_cero = _calcular(duena, [_linea(labial, 0)])
    producto_inexistente = _calcular(duena, [{"producto_id": 900001, "cantidad": 1}])
    modalidad_invalida = _calcular(duena, [_linea(labial, 1)], "fiado")

    assert sin_lineas.status_code == 422
    assert _campos(sin_lineas)["lineas"] == "Agrega al menos un producto."
    assert cantidad_cero.status_code == 422
    assert _campos(cantidad_cero)["cantidad"] == "La cantidad debe ser mayor a 0."
    assert producto_inexistente.status_code == 422
    assert "ya no existe" in _campos(producto_inexistente)["lineas"]
    assert modalidad_invalida.status_code == 422
    assert "modalidad_pago" in _campos(modalidad_invalida)


def test_hu03_calculo_requiere_sesion(client: TestClient):
    assert client.post("/api/pedidos/calculo", json={}).status_code == 401


def test_ids_calculo_rechaza_un_producto_que_no_es_un_id_entero(duena: TestClient, productos):
    for invalido in ("abc", "11111111-1111-1111-1111-111111111111", 0, -3, True):
        respuesta = _calcular(duena, [{"producto_id": invalido, "cantidad": 1}])

        assert respuesta.status_code == 422
        assert _campos(respuesta)["producto_id"] == "Elige el producto."
