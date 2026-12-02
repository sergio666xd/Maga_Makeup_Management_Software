"""Ayudas para las pruebas de HU01: sesión iniciada, almacenamiento de imágenes en memoria y
datos de ejemplo. Ninguna prueba toca Supabase."""

import base64
import uuid
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.main import app
from backend.modelos import Cliente, Producto, ProductoProveedor, Proveedor
from backend.servicios.imagenes import get_almacen_imagenes
from backend.tests.conftest import ACCOUNTANT_PASSWORD, OWNER_PASSWORD

# Un PNG mínimo: el backend reconoce el tipo por sus primeros bytes.
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
PNG_BASE64 = base64.b64encode(PNG).decode()


class AlmacenEnMemoria:
    def __init__(self) -> None:
        self.archivos: dict[str, bytes] = {}

    def subir(self, ruta: str, contenido: bytes, tipo: str) -> None:
        self.archivos[ruta] = contenido

    def descargar(self, ruta: str) -> bytes:
        return self.archivos[ruta]

    def borrar(self, ruta: str) -> None:
        self.archivos.pop(ruta, None)


@pytest.fixture
def almacen(db: Session) -> Iterator[AlmacenEnMemoria]:
    # SQLite no tiene columnas identity: este disparador imita el consecutivo de Postgres.
    db.execute(
        text(
            """
            CREATE TRIGGER pedidos_consecutivo AFTER INSERT ON pedidos
            WHEN NEW.consecutivo IS NULL
            BEGIN
              UPDATE pedidos
              SET consecutivo = (SELECT COALESCE(MAX(consecutivo), 0) + 1 FROM pedidos)
              WHERE id = NEW.id;
            END
            """
        )
    )
    db.commit()
    doble = AlmacenEnMemoria()
    app.dependency_overrides[get_almacen_imagenes] = lambda: doble
    yield doble
    app.dependency_overrides.pop(get_almacen_imagenes, None)


@pytest.fixture
def duena(client: TestClient, almacen: AlmacenEnMemoria) -> TestClient:
    respuesta = client.post(
        "/api/auth/login", json={"document": "1020304050", "password": OWNER_PASSWORD}
    )
    assert respuesta.status_code == 200
    return client


@pytest.fixture
def contador(client: TestClient, almacen: AlmacenEnMemoria) -> TestClient:
    respuesta = client.post(
        "/api/auth/login", json={"document": "9876543", "password": ACCOUNTANT_PASSWORD}
    )
    assert respuesta.status_code == 200
    return client


@pytest.fixture
def cliente(db: Session) -> Cliente:
    cliente = Cliente(
        id=uuid.uuid4(),
        nombre="Laura Gómez",
        telefono="3005550112",
        direccion_trabajo="CC Monterrey, piso 2",
        direccion_residencia="Calle 10 # 43-20, Medellín",
        numero_local="214",
    )
    db.add(cliente)
    db.commit()
    return cliente


@pytest.fixture
def productos(db: Session) -> list[Producto]:
    proveedor = Proveedor(id=uuid.uuid4(), nombre="Distribuidora Ejemplo", telefono="3110000000")
    lista = [
        Producto(
            id=uuid.uuid4(),
            nombre="Labial mate",
            marca="Marca A",
            peso="4 g",
            precio_compra=12_000,
            valor_venta=25_000,
            existencia=10,
            imagen_ruta="labial.png",
            proveedores=[ProductoProveedor(proveedor_id=proveedor.id, precio_compra=12_000)],
        ),
        Producto(
            id=uuid.uuid4(),
            nombre="Polvo compacto",
            marca="Marca B",
            precio_compra=20_000,
            valor_venta=38_000,
            existencia=0,
            imagen_ruta="polvo.png",
            proveedores=[ProductoProveedor(precio_compra=20_000)],
        ),
    ]
    db.add(proveedor)
    db.add_all(lista)
    db.commit()
    return lista
