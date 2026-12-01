"""Datos de demostración del sprint 1: solo el Administrador, con el código real de HU01, HU03 y
HU10, y sin tocar los datos reales al borrar."""

import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.modelos import Cliente, Deuda, Pedido, Producto, User
from backend.security.passwords import hash_password
from backend.servicios.demo import TELEFONOS

ADMIN_PASSWORD = "AdminPassword123"
RUTA = "/api/demo/sprint1"


@pytest.fixture
def admin(client: TestClient, db: Session, almacen) -> TestClient:
    db.add(
        User(
            id=uuid.uuid4(),
            document="5555555",
            name="Administrador Prueba",
            role="admin",
            password_hash=hash_password(ADMIN_PASSWORD),
        )
    )
    db.commit()
    respuesta = client.post(
        "/api/auth/login", json={"document": "5555555", "password": ADMIN_PASSWORD}
    )
    assert respuesta.status_code == 200
    return client


def _contar(db: Session, modelo) -> int:
    return db.scalar(select(func.count()).select_from(modelo))


def _estado_de_cuenta(cliente: TestClient, telefono: str) -> dict:
    encontrado = cliente.get("/api/clientes/buscar", params={"q": telefono}).json()
    assert len(encontrado) == 1
    return cliente.get(f"/api/clientes/{encontrado[0]['id']}/estado-de-cuenta").json()


def test_demo_solo_para_el_administrador(duena: TestClient, db: Session):
    for metodo in ("get", "post", "delete"):
        assert getattr(duena, metodo)(RUTA).status_code == 403
    assert _contar(db, Cliente) == 0


def test_demo_el_contador_tampoco(contador: TestClient):
    assert contador.post(RUTA).status_code == 403


def test_demo_sin_sesion(client: TestClient, almacen):
    assert client.post(RUTA).status_code == 401


def test_demo_carga_clientes_pedidos_y_deudas(admin: TestClient, db: Session, almacen):
    assert admin.get(RUTA).json() == {"cargada": False, "clientes": []}

    respuesta = admin.post(RUTA)

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert [c["telefono"] for c in cuerpo["clientes"]] == list(TELEFONOS)
    assert not any("Demo" in c["nombre"] for c in cuerpo["clientes"])
    assert (cuerpo["pedidos"], cuerpo["deudas"]) == (5, 3)
    assert len(cuerpo["escenarios"]) == 5
    assert _contar(db, Pedido) == 5
    assert _contar(db, Deuda) == 3
    assert len(almacen.archivos) == 3  # una imagen por producto de demostración
    assert admin.get(RUTA).json()["cargada"] is True


def test_demo_deja_cada_escenario_de_hu10_y_hu11(admin: TestClient, db: Session):
    admin.post(RUTA)

    # Laura: E1 (con saldo) con dos deudas abiertas generadas por HU10; el contado no aparece.
    laura = _estado_de_cuenta(admin, "3990000001")
    assert laura["situacion"] == "con_saldo"
    assert laura["saldo_total"] == 33_000 + 118_000
    entregado, con_cuota = laura["compras"]
    assert (entregado["valor_total"], entregado["costo_envio"], entregado["saldo"]) == (
        25_000,
        8_000,
        33_000,
    )
    assert (con_cuota["valor_total"], con_cuota["cuota_inicial"], con_cuota["saldo"]) == (
        148_000,
        30_000,
        118_000,
    )

    # Camila: E3 (al día).
    camila = _estado_de_cuenta(admin, "3990000002")
    assert camila["situacion"] == "al_dia"
    assert [(c["estado"], c["saldo"]) for c in camila["compras"]] == [("cerrada", 0)]

    # Valentina: E4 (sin movimientos), aunque tiene un pedido a crédito registrado.
    valentina = _estado_de_cuenta(admin, "3990000003")
    assert valentina["situacion"] == "sin_movimientos"

    estados = dict(
        db.execute(
            select(Pedido.total, Pedido.estado)
            .join(Cliente)
            .where(Cliente.telefono == "3990000003")
        ).all()
    )
    assert estados == {55_000: "registrado"}


def test_demo_usa_las_reglas_de_hu03_para_el_estado_inicial(admin: TestClient, db: Session):
    admin.post(RUTA)
    contado = db.scalar(select(Pedido).where(Pedido.modalidad_pago == "contado"))
    assert (contado.estado, contado.estado_pago) == ("registrado", "pendiente_de_pago")
    assert (
        db.scalar(select(func.count()).select_from(Deuda).where(Deuda.pedido_id == contado.id)) == 0
    )


def test_demo_no_se_carga_dos_veces(admin: TestClient, db: Session):
    admin.post(RUTA)

    respuesta = admin.post(RUTA)

    assert respuesta.status_code == 409
    assert respuesta.json()["detail"].startswith("Los datos de demostración ya están cargados.")
    assert _contar(db, Pedido) == 5


def test_demo_no_pisa_un_cliente_real_con_el_mismo_telefono(
    admin: TestClient, db: Session, almacen
):
    db.add(
        Cliente(
            nombre="Cliente real",
            telefono="3990000002",
            direccion_trabajo="CC Oviedo",
            direccion_residencia="Calle 1",
        )
    )
    db.commit()

    assert admin.post(RUTA).status_code == 409
    assert _contar(db, Pedido) == 0
    assert almacen.archivos == {}


def test_demo_borrar_quita_solo_lo_de_demostracion(
    admin: TestClient, db: Session, almacen, cliente, productos
):
    real = Pedido(
        cliente_id=cliente.id,
        modalidad_pago="credito",
        estado="registrado",
        total=25_000,
    )
    db.add(real)
    db.commit()
    admin.post(RUTA)

    respuesta = admin.delete(RUTA)

    assert respuesta.status_code == 200
    # «Labial mate» ya existía como producto real: la demo lo usa y no lo borra.
    assert respuesta.json() == {"clientes": 3, "pedidos": 5, "deudas": 3, "productos": 2}
    assert db.scalars(select(Cliente.nombre)).all() == ["Laura Gómez"]
    assert db.scalars(select(Pedido.id)).all() == [real.id]
    assert {p.nombre for p in db.scalars(select(Producto)).unique()} == {
        "Labial mate",
        "Polvo compacto",
    }
    assert almacen.archivos == {}
    assert admin.get(RUTA).json() == {"cargada": False, "clientes": []}
    # Se puede volver a cargar después de borrar.
    assert admin.post(RUTA).status_code == 200


def test_demo_borrar_sin_datos_no_hace_nada(admin: TestClient):
    assert admin.delete(RUTA).json() == {"clientes": 0, "pedidos": 0, "deudas": 0, "productos": 0}


def test_demo_borra_tambien_la_version_con_etiqueta(admin: TestClient, db: Session):
    """Una demo cargada antes de quitar la etiqueta «Demo ·» se reconoce y se borra."""
    admin.post(RUTA)
    for cliente in db.scalars(select(Cliente).where(Cliente.telefono.in_(TELEFONOS))):
        cliente.nombre = "Demo · " + cliente.nombre
    db.commit()

    assert admin.get(RUTA).json()["cargada"] is True
    assert admin.delete(RUTA).json()["clientes"] == 3


def test_demo_usa_el_producto_real_que_se_llama_igual(admin: TestClient, db: Session, almacen):
    """Un producto real con el mismo nombre, marca y peso no impide cargar la demo ni se borra."""
    real = Producto(
        nombre="labial mate",
        marca="MARCA A",
        peso="4 g",
        precio_compra=10_000,
        valor_venta=20_000,
        existencia=3,
        imagen_ruta="productos/real.png",
    )
    db.add(real)
    db.commit()

    assert admin.post(RUTA).status_code == 200
    assert len(almacen.archivos) == 2  # solo se suben las imágenes de los otros dos productos

    admin.delete(RUTA)
    db.expire_all()
    assert db.get(Producto, real.id) is not None
