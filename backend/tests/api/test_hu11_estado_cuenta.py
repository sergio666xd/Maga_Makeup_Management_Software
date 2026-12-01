"""HU11 · Consultar estado de cuenta: E1 a E4, más cliente inexistente, sesión y búsqueda.

Las deudas se crean con el punto único de HU10 (`al_cambiar_estado`). Las deudas cerradas (E3)
se insertan a mano porque el cierre automático llega con HU16.
"""

import uuid
from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.modelos import Cliente, DetallePedido, Deuda, Pedido, Producto
from backend.schemas.cartera import EstadoCuenta
from backend.servicios.cartera import al_cambiar_estado
from backend.servicios.estado_cuenta_pdf import (
    formatear_fecha,
    formatear_fecha_hora,
    formatear_pesos,
    formatear_telefono,
    generar_pdf,
)

# En conftest: "Labial mate" (Marca A, 4 g) vale $25.000 y "Polvo compacto" (Marca B) $38.000.
HACE_UNA_SEMANA = datetime(2026, 11, 24, 15, 30, tzinfo=UTC)


def _pedido(
    db: Session,
    cliente: Cliente,
    lineas: list[tuple[Producto, int]],
    creado_en: datetime,
    modalidad_pago: str = "credito",
    estado: str = "despachado",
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
        creado_en=creado_en,
        detalle=[
            DetallePedido(producto_id=p.id, cantidad=c, valor_unitario=p.valor_venta)
            for p, c in lineas
        ],
    )
    db.add(pedido)
    db.commit()
    db.refresh(pedido)
    return pedido


def _con_deuda(db: Session, pedido: Pedido, estado: str) -> Deuda:
    deuda = al_cambiar_estado(db, pedido, estado)
    db.commit()
    assert deuda is not None
    return deuda


def _deudas_de_laura(db: Session, cliente: Cliente, productos: list[Producto]) -> None:
    """Dos compras a crédito, la más reciente creada primero para probar el orden por fecha.

    - Pedido A (24 nov): 1 labial con envío de $8.000 → valor $33.000, saldo $33.000.
    - Pedido B (26 nov): 4 labiales + 1 polvo = $138.000, cuota $30.000 → saldo $108.000.
    """
    labial, polvo = productos
    reciente = _pedido(
        db,
        cliente,
        [(labial, 4), (polvo, 1)],
        creado_en=HACE_UNA_SEMANA + timedelta(days=2),
        estado="esperando_cuota_inicial",
        cuota_inicial=30_000,
    )
    _con_deuda(db, reciente, "cuota_inicial_abonada")
    antigua = _pedido(db, cliente, [(labial, 1)], creado_en=HACE_UNA_SEMANA, costo_envio=8_000)
    _con_deuda(db, antigua, "entregado")


def _otro_cliente(db: Session) -> Cliente:
    otro = Cliente(
        id=uuid.uuid4(),
        nombre="Marta Ríos",
        telefono="3014440000",
        direccion_trabajo="CC Unicentro, local 5",
        direccion_residencia="Calle 10 # 20-30",
    )
    db.add(otro)
    db.commit()
    return otro


# --- E1 · Contenido del estado de cuenta ---------------------------------------------------


def test_hu11_e1_muestra_cliente_compras_abonos_y_saldo(
    contador: TestClient, db: Session, cliente, productos
):
    _deudas_de_laura(db, cliente, productos)

    respuesta = contador.get(f"/api/clientes/{cliente.id}/estado-de-cuenta")

    assert respuesta.status_code == 200
    estado = respuesta.json()
    assert estado["cliente"] == {
        "id": str(cliente.id),
        "nombre": "Laura Gómez",
        "telefono": "3005550112",
    }
    assert estado["fecha_consulta"].endswith("-05:00")  # hora de Colombia
    assert estado["situacion"] == "con_saldo"
    assert estado["saldo_total"] == 33_000 + 108_000

    antigua, reciente = estado["compras"]  # por fecha de compra, la más antigua primero
    assert antigua["fecha_compra"].startswith("2026-11-24")
    assert [(p["nombre"], p["cantidad"], p["subtotal"]) for p in antigua["productos"]] == [
        ("Labial mate", 1, 25_000)
    ]
    assert (antigua["valor_total"], antigua["costo_envio"], antigua["valor_compra"]) == (
        25_000,
        8_000,
        33_000,
    )
    assert (antigua["cuota_inicial"], antigua["abonos"], antigua["saldo"]) == (0, [], 33_000)
    assert antigua["estado"] == "abierta"

    assert reciente["fecha_compra"].startswith("2026-11-26")
    assert reciente["valor_compra"] == 138_000
    assert reciente["cuota_inicial"] == 30_000
    assert reciente["abonos"] == []
    assert reciente["saldo"] == 108_000


def test_hu11_e1_no_incluye_pedidos_de_contado_ni_deudas_de_otros_clientes(
    contador: TestClient, db: Session, cliente, productos
):
    labial, _ = productos
    _pedido(db, cliente, [(labial, 2)], creado_en=HACE_UNA_SEMANA, modalidad_pago="contado")
    otro = _otro_cliente(db)
    _con_deuda(db, _pedido(db, otro, [(labial, 1)], creado_en=HACE_UNA_SEMANA), "entregado")

    estado = contador.get(f"/api/clientes/{cliente.id}/estado-de-cuenta").json()

    assert estado["compras"] == []
    assert estado["situacion"] == "sin_movimientos"


def test_hu11_e1_la_duena_tambien_puede_consultarlo(
    duena: TestClient, db: Session, cliente, productos
):
    _deudas_de_laura(db, cliente, productos)
    assert duena.get(f"/api/clientes/{cliente.id}/estado-de-cuenta").status_code == 200


# --- E2 · Exportar a PDF ---------------------------------------------------------------------


def test_hu11_e2_descarga_el_pdf(contador: TestClient, db: Session, cliente, productos):
    _deudas_de_laura(db, cliente, productos)

    respuesta = contador.get(f"/api/clientes/{cliente.id}/estado-de-cuenta.pdf")

    assert respuesta.status_code == 200
    assert respuesta.headers["content-type"] == "application/pdf"
    disposicion = respuesta.headers["content-disposition"]
    assert disposicion.startswith('attachment; filename="estado-de-cuenta-3005550112-')
    assert disposicion.endswith('.pdf"')
    assert respuesta.headers["cache-control"] == "no-store"
    assert respuesta.content.startswith(b"%PDF-")


def test_hu11_e2_pdf_tiene_la_misma_informacion_que_la_pantalla(
    contador: TestClient, db: Session, cliente, productos
):
    _deudas_de_laura(db, cliente, productos)
    pantalla = contador.get(f"/api/clientes/{cliente.id}/estado-de-cuenta").json()
    estado = EstadoCuenta.model_validate(pantalla)

    contenido = generar_pdf(estado, comprimir=False)

    esperado = [
        "Estado de cuenta",
        "Laura Gómez",
        formatear_telefono("3005550112"),
        formatear_fecha_hora(estado.fecha_consulta),
        "Saldo pendiente",
        formatear_pesos(pantalla["saldo_total"]),
    ]
    for compra in pantalla["compras"]:
        fecha = formatear_fecha(datetime.fromisoformat(compra["fecha_compra"]))
        esperado += [
            f"Pedido #{compra['pedido_consecutivo']}",
            fecha,
            formatear_pesos(compra["valor_compra"]),
            formatear_pesos(compra["saldo"]),
            "Sin abonos",
        ]
        if compra["cuota_inicial"]:
            esperado.append(formatear_pesos(-compra["cuota_inicial"]))
        if compra["costo_envio"]:
            esperado.append(formatear_pesos(compra["costo_envio"]))
        for producto in compra["productos"]:
            esperado += [
                producto["nombre"],
                producto["marca"],
                formatear_pesos(producto["valor_unitario"]),
                formatear_pesos(producto["subtotal"]),
            ]
    faltan = [texto for texto in esperado if texto.encode("latin-1") not in contenido]
    assert faltan == []


# --- E3 · Cliente al día ---------------------------------------------------------------------


def test_hu11_e3_cliente_al_dia_saldo_0_y_deudas_cerradas(
    contador: TestClient, db: Session, cliente, productos
):
    labial, _ = productos
    pedido = _pedido(db, cliente, [(labial, 2)], creado_en=HACE_UNA_SEMANA, estado="cerrado")
    db.add(
        Deuda(
            pedido_id=pedido.id,
            cliente_id=cliente.id,
            valor_total=50_000,
            saldo=0,
            estado="cerrada",
            cerrada_en=HACE_UNA_SEMANA + timedelta(days=3),
        )
    )
    db.commit()

    estado = contador.get(f"/api/clientes/{cliente.id}/estado-de-cuenta").json()

    assert estado["situacion"] == "al_dia"
    assert estado["saldo_total"] == 0
    assert [(c["estado"], c["saldo"], c["valor_compra"]) for c in estado["compras"]] == [
        ("cerrada", 0, 50_000)
    ]

    pdf = generar_pdf(EstadoCuenta.model_validate(estado), comprimir=False)
    assert "Al día".encode("latin-1") in pdf
    assert b"Cerrada" in pdf
    assert contador.get(f"/api/clientes/{cliente.id}/estado-de-cuenta.pdf").status_code == 200


def test_hu11_e3_saldo_total_solo_suma_deudas_abiertas(
    contador: TestClient, db: Session, cliente, productos
):
    labial, polvo = productos
    cerrado = _pedido(db, cliente, [(polvo, 1)], creado_en=HACE_UNA_SEMANA, estado="cerrado")
    db.add(
        Deuda(
            pedido_id=cerrado.id,
            cliente_id=cliente.id,
            valor_total=38_000,
            saldo=0,
            estado="cerrada",
        )
    )
    db.commit()
    abierto = _pedido(db, cliente, [(labial, 2)], creado_en=HACE_UNA_SEMANA + timedelta(days=1))
    _con_deuda(db, abierto, "entregado")

    estado = contador.get(f"/api/clientes/{cliente.id}/estado-de-cuenta").json()

    assert estado["situacion"] == "con_saldo"
    assert estado["saldo_total"] == 50_000
    assert [c["estado"] for c in estado["compras"]] == ["cerrada", "abierta"]


# --- E4 · Cliente sin movimientos ------------------------------------------------------------


def test_hu11_e4_cliente_sin_movimientos(contador: TestClient, cliente):
    respuesta = contador.get(f"/api/clientes/{cliente.id}/estado-de-cuenta")

    assert respuesta.status_code == 200
    estado = respuesta.json()
    assert estado["situacion"] == "sin_movimientos"
    assert estado["compras"] == []
    assert estado["saldo_total"] == 0


def test_hu11_e4_cliente_sin_movimientos_no_exporta_pdf(contador: TestClient, cliente):
    respuesta = contador.get(f"/api/clientes/{cliente.id}/estado-de-cuenta.pdf")

    assert respuesta.status_code == 409
    assert respuesta.json() == {
        "detail": "El cliente no tiene movimientos: no hay estado de cuenta para exportar.",
        "campo": "cliente",
    }


# --- Casos límite ------------------------------------------------------------------------------


def test_hu11_cliente_inexistente_responde_404(contador: TestClient):
    for ruta in ("estado-de-cuenta", "estado-de-cuenta.pdf"):
        respuesta = contador.get(f"/api/clientes/{uuid.uuid4()}/{ruta}")
        assert respuesta.status_code == 404
        assert respuesta.json() == {"detail": "El cliente no existe."}


def test_hu11_sin_sesion_responde_401(client: TestClient, almacen, cliente):
    for ruta in ("estado-de-cuenta", "estado-de-cuenta.pdf"):
        assert client.get(f"/api/clientes/{cliente.id}/{ruta}").status_code == 401
    assert client.get("/api/clientes/buscar", params={"q": "Laura"}).status_code == 401


def test_hu11_pdf_no_falla_con_caracteres_fuera_de_la_fuente(
    contador: TestClient, db: Session, cliente, productos
):
    labial, _ = productos
    labial.nombre = "Labial ✨ edición especial"
    db.commit()
    _con_deuda(db, _pedido(db, cliente, [(labial, 1)], creado_en=HACE_UNA_SEMANA), "entregado")

    respuesta = contador.get(f"/api/clientes/{cliente.id}/estado-de-cuenta.pdf")

    assert respuesta.status_code == 200
    assert respuesta.content.startswith(b"%PDF-")


def test_hu11_pdf_con_muchas_compras_ocupa_varias_paginas(
    contador: TestClient, db: Session, cliente, productos
):
    labial, polvo = productos
    for dia in range(12):
        pedido = _pedido(
            db,
            cliente,
            [(labial, 1), (polvo, 1)],
            creado_en=HACE_UNA_SEMANA + timedelta(days=dia),
        )
        _con_deuda(db, pedido, "entregado")
    estado = EstadoCuenta.model_validate(
        contador.get(f"/api/clientes/{cliente.id}/estado-de-cuenta").json()
    )

    contenido = generar_pdf(estado, comprimir=False)

    assert b"/Count 1" not in contenido  # más de una página
    assert "Página 1 de".encode("latin-1") in contenido


# --- Buscar cliente (entrada al estado de cuenta) -----------------------------------------------


def test_hu11_buscar_cliente_por_nombre_sin_distinguir_mayusculas(
    contador: TestClient, db: Session, cliente
):
    _otro_cliente(db)

    respuesta = contador.get("/api/clientes/buscar", params={"q": "laura"})

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        {"id": str(cliente.id), "nombre": "Laura Gómez", "telefono": "3005550112"}
    ]


def test_hu11_buscar_cliente_por_comienzo_del_telefono(contador: TestClient, db: Session, cliente):
    _otro_cliente(db)

    nombres = [c["nombre"] for c in contador.get("/api/clientes/buscar?q=300 555").json()]
    assert nombres == ["Laura Gómez"]
    nombres = [c["nombre"] for c in contador.get("/api/clientes/buscar?q=30").json()]
    assert nombres == ["Laura Gómez", "Marta Ríos"]


def test_hu11_buscar_cliente_incluye_clientes_sin_deudas(contador: TestClient, cliente):
    assert len(contador.get("/api/clientes/buscar", params={"q": "Gómez"}).json()) == 1


def test_hu11_buscar_cliente_sin_resultados(contador: TestClient, cliente):
    assert contador.get("/api/clientes/buscar", params={"q": "Zoila"}).json() == []


def test_hu11_buscar_cliente_pide_al_menos_2_caracteres(contador: TestClient):
    for texto in ("", " ", "a"):
        respuesta = contador.get("/api/clientes/buscar", params={"q": texto})
        assert respuesta.status_code == 422
        assert respuesta.json()["detail"][0]["msg"] == "Escribe al menos 2 letras o números."


def test_hu11_buscar_cliente_no_interpreta_comodines(contador: TestClient, cliente):
    assert contador.get("/api/clientes/buscar", params={"q": "%%"}).json() == []


def test_hu11_ordena_compras_con_fechas_con_y_sin_zona_horaria(
    contador: TestClient, db: Session, cliente, productos
):
    labial, _ = productos
    con_zona = _pedido(db, cliente, [(labial, 1)], creado_en=HACE_UNA_SEMANA)
    sin_zona = _pedido(
        db,
        cliente,
        [(labial, 2)],
        creado_en=datetime(2026, 11, 20, 12, 0),  # sin tzinfo
    )
    _con_deuda(db, con_zona, "entregado")
    _con_deuda(db, sin_zona, "entregado")
    # SQLite devuelve las fechas sin zona; en la sesión, una queda con zona y la otra sin ella.
    con_zona.creado_en = HACE_UNA_SEMANA
    db.flush()
    assert con_zona.creado_en.tzinfo is not None and sin_zona.creado_en.tzinfo is None

    estado = contador.get(f"/api/clientes/{cliente.id}/estado-de-cuenta").json()

    assert [c["valor_total"] for c in estado["compras"]] == [50_000, 25_000]
