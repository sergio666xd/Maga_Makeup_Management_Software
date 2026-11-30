"""HU10 · Generar deuda: E1 a E5, más saldo $0, una deuda por pedido y costo de envío.

Mientras HU04 y HU08 no existan, las pruebas llaman directamente al punto único
`al_cambiar_estado`, que es lo que esos servicios usarán (decisión de Sergio, 30 nov 2026).
"""

import uuid

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.modelos import Cliente, DetallePedido, Deuda, Pedido, Producto
from backend.servicios.cartera import al_cambiar_estado, cargar_envio_a_deuda, generar_deuda

# En conftest: "Labial mate" vale $25.000 y "Polvo compacto" $38.000.


def _pedido(
    db: Session,
    cliente: Cliente,
    lineas: list[tuple[Producto, int]],
    modalidad_pago: str = "credito",
    estado: str = "registrado",
    cuota_inicial: int | None = None,
    costo_envio: int | None = None,
) -> Pedido:
    pedido = Pedido(
        cliente_id=cliente.id,
        modalidad_pago=modalidad_pago,
        estado=estado,
        estado_pago="pendiente_de_pago" if modalidad_pago == "contado" else None,
        total=sum(p.valor_venta * c for p, c in lineas),
        cuota_inicial=cuota_inicial,
        costo_envio=costo_envio,
        detalle=[
            DetallePedido(producto_id=p.id, cantidad=c, valor_unitario=p.valor_venta)
            for p, c in lineas
        ],
    )
    db.add(pedido)
    db.commit()
    db.refresh(pedido)
    return pedido


def _cambiar(db: Session, pedido: Pedido, estado: str) -> Deuda | None:
    deuda = al_cambiar_estado(db, pedido, estado)
    db.commit()
    return deuda


def _cuantas(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Deuda))


# --- E1 · Crédito menor a $100.000 -------------------------------------------------------


def test_hu10_e1_credito_menor_100000_genera_deuda_al_entregar(
    contador: TestClient, db: Session, cliente, productos
):
    labial, polvo = productos
    pedido = _pedido(db, cliente, [(labial, 1), (polvo, 1)], estado="despachado")

    deuda = _cambiar(db, pedido, "entregado")

    assert pedido.estado == "entregado"
    assert deuda is not None
    assert (deuda.valor_total, deuda.cuota_inicial, deuda.saldo) == (63_000, 0, 63_000)
    assert deuda.estado == "abierta"
    assert deuda.creada_en is not None

    respuesta = contador.get(f"/api/clientes/{cliente.id}/deudas")
    assert respuesta.status_code == 200
    salida = respuesta.json()["deudas"][0]
    assert salida["pedido_consecutivo"] == pedido.consecutivo
    assert salida["valor_total"] == 63_000
    assert salida["saldo"] == 63_000
    assert [(p["nombre"], p["cantidad"], p["subtotal"]) for p in salida["productos"]] == [
        ("Labial mate", 1, 25_000),
        ("Polvo compacto", 1, 38_000),
    ]


def test_hu10_e1_credito_menor_100000_no_genera_deuda_antes_de_entregar(
    db: Session, almacen, cliente, productos
):
    pedido = _pedido(db, cliente, [(productos[0], 2)])

    assert _cambiar(db, pedido, "despachado") is None
    assert _cambiar(db, pedido, "listo_para_recoger") is None
    assert _cuantas(db) == 0


# --- E2 · Crédito desde $100.000 ---------------------------------------------------------


def test_hu10_e2_credito_desde_100000_genera_deuda_al_pagar_cuota(
    db: Session, almacen, cliente, productos
):
    labial, polvo = productos
    # 4 × 25.000 + 38.000 = 138.000, cuota 30.000.
    pedido = _pedido(
        db,
        cliente,
        [(labial, 4), (polvo, 1)],
        estado="esperando_cuota_inicial",
        cuota_inicial=30_000,
    )

    deuda = _cambiar(db, pedido, "cuota_inicial_abonada")

    assert deuda is not None
    assert (deuda.valor_total, deuda.cuota_inicial, deuda.saldo) == (138_000, 30_000, 108_000)
    assert pedido.estado == "cuota_inicial_abonada"


def test_hu10_e2_credito_desde_100000_no_genera_otra_deuda_al_entregar(
    db: Session, almacen, cliente, productos
):
    pedido = _pedido(
        db, cliente, [(productos[0], 4)], estado="esperando_cuota_inicial", cuota_inicial=20_000
    )
    primera = _cambiar(db, pedido, "cuota_inicial_abonada")

    assert _cambiar(db, pedido, "entregado") is None
    assert _cuantas(db) == 1
    assert primera is not None and primera.saldo == 80_000


def test_hu10_e2_cuota_igual_al_total_no_genera_deuda(db: Session, almacen, cliente, productos):
    # 4 × 25.000 = 100.000 con cuota de 100.000: saldo $0, no hay deuda (decisión de Sergio).
    pedido = _pedido(
        db, cliente, [(productos[0], 4)], estado="esperando_cuota_inicial", cuota_inicial=100_000
    )

    assert _cambiar(db, pedido, "cuota_inicial_abonada") is None
    assert pedido.estado == "cuota_inicial_abonada"
    assert _cuantas(db) == 0


# --- E3 · Deuda antes de la entrega ------------------------------------------------------


def test_hu10_e3_deuda_visible_en_estado_de_cuenta_antes_de_entregar(
    contador: TestClient, db: Session, cliente, productos
):
    pedido = _pedido(
        db,
        cliente,
        [(productos[0], 6)],
        estado="esperando_cuota_inicial",
        cuota_inicial=50_000,
    )
    _cambiar(db, pedido, "cuota_inicial_abonada")

    respuesta = contador.get(f"/api/clientes/{cliente.id}/deudas")

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["cliente"]["telefono"] == cliente.telefono
    assert cuerpo["saldo_total"] == 100_000
    [deuda] = cuerpo["deudas"]
    assert deuda["pedido_estado"] == "cuota_inicial_abonada"
    assert (deuda["valor_total"], deuda["cuota_inicial"], deuda["saldo"]) == (
        150_000,
        50_000,
        100_000,
    )


# --- E4 · Pedido de contado --------------------------------------------------------------


def test_hu10_e4_pedido_de_contado_entregado_no_genera_deuda(
    db: Session, almacen, cliente, productos
):
    labial, polvo = productos
    pequeno = _pedido(db, cliente, [(labial, 1)], modalidad_pago="contado", estado="despachado")
    grande = _pedido(
        db, cliente, [(labial, 4), (polvo, 2)], modalidad_pago="contado", estado="despachado"
    )

    assert _cambiar(db, pequeno, "entregado") is None
    assert _cambiar(db, grande, "entregado") is None
    assert _cuantas(db) == 0


# --- E5 · Cliente con deuda anterior -----------------------------------------------------


def test_hu10_e5_cliente_con_deuda_anterior_suma_saldo_y_conserva_cada_pedido(
    contador: TestClient, db: Session, cliente, productos
):
    labial, polvo = productos
    primero = _pedido(db, cliente, [(labial, 2)], estado="despachado")
    _cambiar(db, primero, "entregado")
    segundo = _pedido(db, cliente, [(polvo, 1)], estado="despachado")
    _cambiar(db, segundo, "entregado")

    cuerpo = contador.get(f"/api/clientes/{cliente.id}/deudas").json()

    assert cuerpo["saldo_total"] == 50_000 + 38_000
    assert [(d["pedido_consecutivo"], d["saldo"]) for d in cuerpo["deudas"]] == [
        (primero.consecutivo, 50_000),
        (segundo.consecutivo, 38_000),
    ]
    assert [p["nombre"] for p in cuerpo["deudas"][0]["productos"]] == ["Labial mate"]
    assert [p["nombre"] for p in cuerpo["deudas"][1]["productos"]] == ["Polvo compacto"]


def test_hu10_e5_saldo_total_no_cuenta_deudas_cerradas(
    contador: TestClient, db: Session, cliente, productos
):
    pedido = _pedido(db, cliente, [(productos[0], 1)], estado="despachado")
    deuda = _cambiar(db, pedido, "entregado")
    assert deuda is not None
    deuda.saldo, deuda.estado = 0, "cerrada"  # como lo hará HU16
    db.commit()

    cuerpo = contador.get(f"/api/clientes/{cliente.id}/deudas").json()

    assert cuerpo["saldo_total"] == 0
    assert cuerpo["deudas"][0]["estado"] == "cerrada"


# --- Una deuda por pedido ----------------------------------------------------------------


def test_hu10_una_sola_deuda_por_pedido(db: Session, almacen, cliente, productos):
    pedido = _pedido(db, cliente, [(productos[0], 1)], estado="despachado")
    primera = _cambiar(db, pedido, "entregado")

    segunda = generar_deuda(db, pedido)
    db.commit()

    assert segunda is primera
    assert _cuantas(db) == 1


# --- Costo de envío (RN03) ---------------------------------------------------------------


def test_hu10_envio_con_1_unidad_se_suma_a_la_deuda(db: Session, almacen, cliente, productos):
    pedido = _pedido(db, cliente, [(productos[0], 1)], estado="despachado", costo_envio=8_000)

    deuda = _cambiar(db, pedido, "entregado")

    assert deuda is not None
    assert (deuda.valor_total, deuda.costo_envio, deuda.saldo) == (25_000, 8_000, 33_000)


def test_hu10_envio_con_2_unidades_lo_asume_la_duena(db: Session, almacen, cliente, productos):
    pedido = _pedido(db, cliente, [(productos[0], 2)], estado="despachado", costo_envio=8_000)

    deuda = _cambiar(db, pedido, "entregado")

    assert deuda is not None
    assert (deuda.costo_envio, deuda.saldo) == (0, 50_000)


def test_hu10_envio_fijado_despues_de_la_cuota_se_carga_a_la_deuda(db: Session, almacen, cliente):
    # Un solo producto de $120.000: la deuda nace con la cuota, antes del despacho (HU08).
    secador = Producto(
        id=uuid.uuid4(),
        nombre="Secador",
        marca="Marca C",
        precio_compra=80_000,
        valor_venta=120_000,
        existencia=1,
        imagen_ruta="secador.png",
    )
    db.add(secador)
    db.commit()
    pedido = _pedido(
        db, cliente, [(secador, 1)], estado="esperando_cuota_inicial", cuota_inicial=20_000
    )
    deuda = _cambiar(db, pedido, "cuota_inicial_abonada")
    assert deuda is not None and deuda.saldo == 100_000

    pedido.costo_envio = 9_000
    cargar_envio_a_deuda(db, pedido)
    cargar_envio_a_deuda(db, pedido)  # repetir no lo suma dos veces
    db.commit()

    assert (deuda.costo_envio, deuda.saldo) == (9_000, 109_000)


# --- Endpoints ---------------------------------------------------------------------------


def test_hu10_lista_de_deudas_abiertas(contador: TestClient, db: Session, cliente, productos):
    pedido = _pedido(db, cliente, [(productos[0], 2)], estado="despachado")
    _cambiar(db, pedido, "entregado")

    respuesta = contador.get("/api/deudas?estado=abierta")

    assert respuesta.status_code == 200
    [deuda] = respuesta.json()
    assert deuda["cliente"]["nombre"] == "Laura Gómez"
    assert deuda["pedido_consecutivo"] == pedido.consecutivo
    assert (deuda["valor_total"], deuda["saldo"], deuda["estado"]) == (50_000, 50_000, "abierta")
    assert contador.get("/api/deudas?estado=cerrada").json() == []


def test_hu10_deudas_exigen_sesion(client: TestClient, cliente):
    assert client.get("/api/deudas").status_code == 401
    assert client.get(f"/api/clientes/{cliente.id}/deudas").status_code == 401


def test_hu10_cliente_inexistente_responde_404(contador: TestClient):
    respuesta = contador.get(f"/api/clientes/{uuid.uuid4()}/deudas")

    assert respuesta.status_code == 404
    assert respuesta.json()["detail"] == "El cliente no existe."
