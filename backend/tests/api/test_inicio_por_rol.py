"""GET /api/inicio: indicadores y listas del Inicio por rol (docs/diseno.md, "Paneles por rol").

Los tres roles reciben los mismos datos; el frontend cambia el orden según el rol.
"""

from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.modelos import Cliente, DetallePedido, Deuda, Pedido, Producto
from backend.tests.conftest import ACCOUNTANT_PASSWORD, OWNER_PASSWORD


def _pedido(
    db: Session,
    cliente: Cliente,
    producto: Producto,
    *,
    modalidad_pago: str = "credito",
    estado: str = "registrado",
    estado_pago: str | None = None,
    requiere_compra: bool = False,
) -> Pedido:
    pedido = Pedido(
        cliente_id=cliente.id,
        modalidad_pago=modalidad_pago,
        estado=estado,
        estado_pago=estado_pago,
        total=producto.valor_venta,
        requiere_compra=requiere_compra,
        detalle=[DetallePedido(producto_id=producto.id, cantidad=1, valor_unitario=25_000)],
    )
    db.add(pedido)
    db.commit()
    db.refresh(pedido)
    return pedido


def _deuda(
    db: Session, pedido: Pedido, saldo: int, dias: int = 0, estado: str = "abierta"
) -> Deuda:
    deuda = Deuda(
        pedido_id=pedido.id,
        cliente_id=pedido.cliente_id,
        valor_total=saldo,
        saldo=saldo,
        estado=estado,
        creada_en=datetime.now(UTC) - timedelta(days=dias),
    )
    db.add(deuda)
    db.commit()
    return deuda


def test_inicio_requiere_sesion(client: TestClient) -> None:
    assert client.get("/api/inicio").status_code == 401


def test_inicio_vacio_sin_datos(contador: TestClient) -> None:
    datos = contador.get("/api/inicio").json()
    assert datos["cartera_por_cobrar"] == 0
    assert datos["pedidos_en_curso"] == 0
    assert datos["mayor_saldo"] == []
    assert datos["deudas_antiguas_lista"] == []


def test_inicio_cuenta_pendientes_de_la_duena(
    duena: TestClient, db: Session, cliente, productos
) -> None:
    labial, polvo = productos
    _pedido(db, cliente, labial, estado="cuota_inicial_por_fijar")
    _pedido(db, cliente, labial, estado="esperando_cuota_inicial")
    _pedido(db, cliente, labial, modalidad_pago="contado", estado_pago="pendiente_de_pago")
    _pedido(db, cliente, labial, modalidad_pago="contado", estado_pago="pagado")
    _pedido(db, cliente, polvo, requiere_compra=True)
    _pedido(db, cliente, labial, estado="entregado", requiere_compra=True)

    datos = duena.get("/api/inicio").json()

    assert datos["pedidos_en_curso"] == 5
    assert datos["cuota_inicial_por_fijar"] == 1
    assert datos["esperando_cuota_inicial"] == 1
    assert datos["contado_sin_pagar"] == 1
    assert datos["requieren_compra"] == 1
    assert datos["productos_agotados"] == 1
    assert [p["nombre"] for p in datos["agotados"]] == ["Polvo compacto"]


def test_inicio_no_cuenta_agotados_desactivados(duena: TestClient, db: Session, productos) -> None:
    productos[1].activo = False
    db.commit()
    assert duena.get("/api/inicio").json()["productos_agotados"] == 0


def test_inicio_cartera_del_contador(contador: TestClient, db: Session, cliente, productos) -> None:
    labial = productos[0]
    otra = Cliente(
        nombre="Ana Ruiz",
        telefono="3005550199",
        direccion_trabajo="CC Unicentro, local 5",
        direccion_residencia="Carrera 70 # 10-20, Medellín",
        numero_local="5",
    )
    db.add(otra)
    db.commit()
    _deuda(db, _pedido(db, cliente, labial, estado="entregado"), 40_000, dias=45)
    _deuda(db, _pedido(db, cliente, labial, estado="entregado"), 20_000, dias=5)
    _deuda(db, _pedido(db, otra, labial, estado="entregado"), 90_000, dias=10)
    _deuda(db, _pedido(db, otra, labial, estado="cerrado"), 0, dias=60, estado="cerrada")

    datos = contador.get("/api/inicio").json()

    assert datos["cartera_por_cobrar"] == 150_000
    assert datos["clientes_con_saldo"] == 2
    assert [(c["cliente"]["nombre"], c["saldo"], c["deudas"]) for c in datos["mayor_saldo"]] == [
        ("Ana Ruiz", 90_000, 1),
        ("Laura Gómez", 60_000, 2),
    ]
    assert datos["deudas_antiguas"] == 1
    antigua = datos["deudas_antiguas_lista"][0]
    assert (antigua["cliente"]["nombre"], antigua["saldo"], antigua["dias"]) == (
        "Laura Gómez",
        40_000,
        45,
    )


def test_inicio_mismos_datos_para_duena_y_contador(
    client: TestClient, almacen, db: Session, cliente, productos
) -> None:
    _pedido(db, cliente, productos[0], estado="esperando_cuota_inicial")
    client.post("/api/auth/login", json={"document": "1020304050", "password": OWNER_PASSWORD})
    de_duena = client.get("/api/inicio").json()
    client.post("/api/auth/logout")
    client.post("/api/auth/login", json={"document": "9876543", "password": ACCOUNTANT_PASSWORD})
    assert client.get("/api/inicio").json() == de_duena
