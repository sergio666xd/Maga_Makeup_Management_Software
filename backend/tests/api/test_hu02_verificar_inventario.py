"""HU02 · Verificar inventario: E1 existencias suficientes, E2 insuficientes o agotadas,
E3 consulta de un producto y E4 producto no encontrado.

Fixture `productos`: Labial mate (existencia 10) y Polvo compacto (existencia 0).
"""

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.modelos import DetallePedido, Producto


def _pedido(cliente, lineas: list[tuple[Producto, int]], **cambios) -> dict:
    datos = {
        "cliente_id": str(cliente.id),
        "modalidad_pago": "contado",
        "lineas": [{"producto_id": str(p.id), "cantidad": cantidad} for p, cantidad in lineas],
    }
    datos.update(cambios)
    return datos


def _linea(pedido: dict, nombre: str) -> dict:
    return next(linea for linea in pedido["lineas"] if linea["nombre"] == nombre)


# E1 · Existencias suficientes


def test_hu02_e1_existencias_suficientes_marca_disponible_y_no_requiere_compra(
    duena: TestClient, cliente, productos
):
    labial = productos[0]
    respuesta = duena.post("/api/pedidos", json=_pedido(cliente, [(labial, 10)]))

    assert respuesta.status_code == 201
    pedido = respuesta.json()
    assert pedido["requiere_compra"] is False
    linea = _linea(pedido, "Labial mate")
    assert linea["disponible"] is True
    assert linea["existencia_al_registrar"] == 10
    assert linea["faltantes"] == 0


def test_hu02_e1_lista_de_pedidos_muestra_que_no_requiere_compra(
    duena: TestClient, cliente, productos
):
    duena.post("/api/pedidos", json=_pedido(cliente, [(productos[0], 2)]))

    lista = duena.get("/api/pedidos").json()
    assert lista[0]["requiere_compra"] is False


# E2 · Existencias insuficientes o agotadas


def test_hu02_e2_existencia_menor_muestra_existencia_y_faltantes_y_requiere_compra(
    duena: TestClient, cliente, productos
):
    labial = productos[0]
    respuesta = duena.post("/api/pedidos", json=_pedido(cliente, [(labial, 13)]))

    assert respuesta.status_code == 201
    pedido = respuesta.json()
    assert pedido["requiere_compra"] is True
    linea = _linea(pedido, "Labial mate")
    assert linea["disponible"] is False
    assert linea["existencia_al_registrar"] == 10
    assert linea["faltantes"] == 3


def test_hu02_e2_producto_agotado_requiere_compra_aunque_otro_alcance(
    duena: TestClient, cliente, productos
):
    labial, polvo = productos
    respuesta = duena.post("/api/pedidos", json=_pedido(cliente, [(labial, 1), (polvo, 2)]))

    pedido = respuesta.json()
    assert pedido["requiere_compra"] is True
    assert _linea(pedido, "Labial mate")["disponible"] is True
    agotado = _linea(pedido, "Polvo compacto")
    assert (agotado["disponible"], agotado["existencia_al_registrar"], agotado["faltantes"]) == (
        False,
        0,
        2,
    )


def test_hu02_e2_productos_repetidos_se_suman_antes_de_verificar(
    duena: TestClient, cliente, productos
):
    labial = productos[0]
    respuesta = duena.post("/api/pedidos", json=_pedido(cliente, [(labial, 6), (labial, 6)]))

    linea = _linea(respuesta.json(), "Labial mate")
    assert (linea["cantidad"], linea["faltantes"]) == (12, 2)


def test_hu02_e2_la_verificacion_queda_guardada_aunque_cambie_la_existencia(
    duena: TestClient, db: Session, cliente, productos
):
    labial = productos[0]
    pedido = duena.post("/api/pedidos", json=_pedido(cliente, [(labial, 13)])).json()

    labial.existencia = 50
    db.commit()

    detalle = db.scalar(select(DetallePedido).where(DetallePedido.producto_id == labial.id))
    assert (detalle.existencia_al_registrar, detalle.faltantes) == (10, 3)
    lista = duena.get("/api/pedidos").json()
    assert lista[0]["id"] == pedido["id"]
    assert lista[0]["requiere_compra"] is True


def test_hu02_e2_no_se_descuentan_existencias_al_guardar(
    duena: TestClient, db: Session, cliente, productos
):
    labial = productos[0]
    duena.post("/api/pedidos", json=_pedido(cliente, [(labial, 4)]))

    db.refresh(labial)
    assert labial.existencia == 10


def test_hu02_e2_filtro_de_pedidos_que_requieren_compra(duena: TestClient, cliente, productos):
    labial, polvo = productos
    sin_faltantes = duena.post("/api/pedidos", json=_pedido(cliente, [(labial, 1)])).json()
    con_faltantes = duena.post("/api/pedidos", json=_pedido(cliente, [(polvo, 1)])).json()

    requieren = duena.get("/api/pedidos", params={"requiere_compra": "true"}).json()
    no_requieren = duena.get("/api/pedidos", params={"requiere_compra": "false"}).json()

    assert [p["id"] for p in requieren] == [con_faltantes["id"]]
    assert [p["id"] for p in no_requieren] == [sin_faltantes["id"]]


def test_hu02_e1_e2_calculo_previo_muestra_existencias_sin_guardar(
    duena: TestClient, db: Session, cliente, productos
):
    labial, polvo = productos
    respuesta = duena.post(
        "/api/pedidos/calculo",
        json={
            "lineas": [
                {"producto_id": str(labial.id), "cantidad": 2},
                {"producto_id": str(polvo.id), "cantidad": 1},
            ]
        },
    )

    assert respuesta.status_code == 200
    calculo = respuesta.json()
    assert calculo["requiere_compra"] is True
    por_producto = {linea["producto_id"]: linea for linea in calculo["lineas"]}
    assert (
        por_producto[str(labial.id)]["disponible"],
        por_producto[str(labial.id)]["existencia"],
        por_producto[str(labial.id)]["faltantes"],
    ) == (True, 10, 0)
    assert (
        por_producto[str(polvo.id)]["disponible"],
        por_producto[str(polvo.id)]["existencia"],
        por_producto[str(polvo.id)]["faltantes"],
    ) == (False, 0, 1)
    assert db.scalar(select(DetallePedido)) is None


# E3 · Consulta de un producto


def test_hu02_e3_buscar_por_nombre_muestra_la_existencia(duena: TestClient, productos):
    respuesta = duena.get("/api/productos", params={"q": "labial"})

    assert respuesta.status_code == 200
    assert [(p["nombre"], p["existencia"], p["agotado"]) for p in respuesta.json()] == [
        ("Labial mate", 10, False)
    ]


def test_hu02_e3_buscar_por_marca_o_peso(duena: TestClient, productos):
    por_marca = duena.get("/api/productos", params={"q": "marca b"}).json()
    por_peso = duena.get("/api/productos", params={"q": "4 g"}).json()

    assert [(p["nombre"], p["existencia"], p["agotado"]) for p in por_marca] == [
        ("Polvo compacto", 0, True)
    ]
    assert [p["nombre"] for p in por_peso] == ["Labial mate"]


def test_hu02_e3_inventario_lista_todos_o_solo_agotados(duena: TestClient, productos):
    todos = duena.get("/api/productos", params={"limite": 500}).json()
    agotados = duena.get("/api/productos", params={"agotados": "true", "limite": 500}).json()

    assert [p["nombre"] for p in todos] == ["Labial mate", "Polvo compacto"]
    assert [p["nombre"] for p in agotados] == ["Polvo compacto"]


def test_hu02_e3_limite_del_inventario_no_pasa_de_500(duena: TestClient, productos):
    respuesta = duena.get("/api/productos", params={"limite": 501})

    assert respuesta.status_code == 422


# E4 · Producto no encontrado


def test_hu02_e4_producto_no_registrado_no_devuelve_existencias(duena: TestClient, productos):
    respuesta = duena.get("/api/productos", params={"q": "rubor"})

    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_hu02_consultar_inventario_requiere_sesion(client: TestClient, productos):
    assert client.get("/api/productos", params={"q": "labial"}).status_code == 401
