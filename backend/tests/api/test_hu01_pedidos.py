"""HU01 · E1 Registro exitoso y E2 Datos obligatorios incompletos."""

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.modelos import DetallePedido, Pedido


def _pedido(cliente, productos, **cambios) -> dict:
    datos = {
        "cliente_id": str(cliente.id),
        "modalidad_pago": "contado",
        "lineas": [
            {"producto_id": str(productos[0].id), "cantidad": 2},
            {"producto_id": str(productos[1].id), "cantidad": 1},
        ],
    }
    datos.update(cambios)
    return datos


def _campos(respuesta) -> dict[str, str]:
    return {error["loc"][-1]: error["msg"] for error in respuesta.json()["detail"]}


def _cuantos(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Pedido))


def test_hu01_e1_pedido_de_contado_queda_registrado_con_consecutivo(
    duena: TestClient, cliente, productos
):
    respuesta = duena.post("/api/pedidos", json=_pedido(cliente, productos))

    assert respuesta.status_code == 201
    pedido = respuesta.json()
    assert pedido["consecutivo"] == 1
    assert pedido["estado"] == "registrado"
    assert pedido["estado_pago"] == "pendiente_de_pago"
    assert pedido["total"] == 2 * 25_000 + 38_000
    assert pedido["cliente"]["telefono"] == "3005550112"
    assert [(linea["nombre"], linea["subtotal"]) for linea in pedido["lineas"]] == [
        ("Labial mate", 50_000),
        ("Polvo compacto", 38_000),
    ]


def test_hu01_e1_credito_menor_a_100000_queda_registrado(duena: TestClient, cliente, productos):
    respuesta = duena.post(
        "/api/pedidos", json=_pedido(cliente, productos, modalidad_pago="credito")
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["estado"] == "registrado"
    assert respuesta.json()["estado_pago"] is None


def test_hu01_e1_consecutivos_crecen_de_uno_en_uno(duena: TestClient, cliente, productos):
    numeros = [
        duena.post("/api/pedidos", json=_pedido(cliente, productos)).json()["consecutivo"]
        for _ in range(3)
    ]

    assert numeros == [1, 2, 3]


def test_hu01_e1_producto_repetido_se_suma_en_una_linea(duena: TestClient, cliente, productos):
    lineas = [
        {"producto_id": str(productos[0].id), "cantidad": 1},
        {"producto_id": str(productos[0].id), "cantidad": 2},
    ]

    pedido = duena.post("/api/pedidos", json=_pedido(cliente, productos, lineas=lineas)).json()

    assert [(linea["cantidad"], linea["subtotal"]) for linea in pedido["lineas"]] == [(3, 75_000)]


def test_hu01_e1_precio_queda_congelado_en_el_detalle(
    duena: TestClient, db: Session, cliente, productos
):
    duena.post("/api/pedidos", json=_pedido(cliente, productos))
    productos[0].valor_venta = 99_000
    db.commit()

    detalle = db.scalar(select(DetallePedido).where(DetallePedido.producto_id == productos[0].id))
    assert detalle.valor_unitario == 25_000


def test_hu01_e1_domicilio_sin_direccion_usa_la_de_trabajo(duena: TestClient, cliente, productos):
    datos = _pedido(cliente, productos, modalidad_entrega="domicilio")

    pedido = duena.post("/api/pedidos", json=datos).json()

    assert pedido["direccion_entrega"] == "CC Monterrey, piso 2"


def test_hu01_e1_pedido_sin_revisar_existencias(duena: TestClient, cliente, productos):
    # El polvo tiene 0 unidades: HU01 lo deja registrar; HU02 verifica el inventario.
    lineas = [{"producto_id": str(productos[1].id), "cantidad": 5}]

    respuesta = duena.post("/api/pedidos", json=_pedido(cliente, productos, lineas=lineas))

    assert respuesta.status_code == 201


def test_hu01_e2_sin_cliente_no_guarda(duena: TestClient, db: Session, cliente, productos):
    respuesta = duena.post("/api/pedidos", json=_pedido(cliente, productos, cliente_id=None))

    assert respuesta.status_code == 422
    assert _campos(respuesta) == {"cliente_id": "Selecciona un cliente."}
    assert _cuantos(db) == 0


def test_hu01_e2_sin_productos_no_guarda(duena: TestClient, db: Session, cliente, productos):
    respuesta = duena.post("/api/pedidos", json=_pedido(cliente, productos, lineas=[]))

    assert respuesta.status_code == 422
    assert _campos(respuesta) == {"lineas": "Agrega al menos un producto."}
    assert _cuantos(db) == 0


def test_hu01_e2_cantidad_vacia_o_cero_no_guarda(
    duena: TestClient, db: Session, cliente, productos
):
    lineas = [
        {"producto_id": str(productos[0].id), "cantidad": 0},
        {"producto_id": str(productos[1].id)},
    ]

    respuesta = duena.post("/api/pedidos", json=_pedido(cliente, productos, lineas=lineas))

    assert respuesta.status_code == 422
    errores = respuesta.json()["detail"]
    assert [(e["loc"][-2], e["msg"]) for e in errores] == [
        (0, "La cantidad debe ser mayor a 0."),
        (1, "La cantidad debe ser mayor a 0."),
    ]
    assert _cuantos(db) == 0


def test_hu01_e2_sin_modalidad_de_pago_no_guarda(
    duena: TestClient, db: Session, cliente, productos
):
    datos = _pedido(cliente, productos)
    del datos["modalidad_pago"]

    respuesta = duena.post("/api/pedidos", json=datos)

    assert respuesta.status_code == 422
    assert _campos(respuesta) == {
        "modalidad_pago": "Elige la modalidad de pago: contado o crédito."
    }
    assert _cuantos(db) == 0


def test_hu01_e2_senala_todos_los_datos_que_faltan_a_la_vez(duena: TestClient, db: Session):
    respuesta = duena.post("/api/pedidos", json={})

    assert respuesta.status_code == 422
    assert set(_campos(respuesta)) == {"cliente_id", "modalidad_pago", "lineas"}
    assert _cuantos(db) == 0


def test_hu01_credito_desde_100000_aun_no_se_puede_guardar(
    duena: TestClient, db: Session, cliente, productos
):
    lineas = [{"producto_id": str(productos[0].id), "cantidad": 4}]  # $100.000 justos (RN01)

    respuesta = duena.post(
        "/api/pedidos",
        json=_pedido(cliente, productos, modalidad_pago="credito", lineas=lineas),
    )

    assert respuesta.status_code == 422
    assert "necesita cuota inicial" in _campos(respuesta)["modalidad_pago"]
    assert _cuantos(db) == 0


def test_hu01_contado_desde_100000_si_se_guarda(duena: TestClient, cliente, productos):
    lineas = [{"producto_id": str(productos[0].id), "cantidad": 4}]

    respuesta = duena.post("/api/pedidos", json=_pedido(cliente, productos, lineas=lineas))

    assert respuesta.status_code == 201


def test_hu01_lista_de_pedidos_mas_recientes_primero(contador: TestClient, cliente, productos):
    # Los tres roles tienen acceso a los mismos módulos (docs/arquitectura.md, Permisos).
    for _ in range(2):
        assert contador.post("/api/pedidos", json=_pedido(cliente, productos)).status_code == 201

    lista = contador.get("/api/pedidos").json()

    assert [p["consecutivo"] for p in lista] == [2, 1]
    assert lista[0]["cantidad_productos"] == 3
    assert lista[0]["cliente"]["nombre"] == "Laura Gómez"


def test_hu01_pedidos_exige_sesion(client: TestClient):
    assert client.get("/api/pedidos").status_code == 401
    assert client.post("/api/pedidos", json={}).status_code == 401
