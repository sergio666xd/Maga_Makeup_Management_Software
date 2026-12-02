"""HU01 · E5 Registrar producto y E6 Producto repetido (escenarios agregados en HU01)."""

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.modelos import Producto
from backend.tests.api.conftest import PNG, PNG_BASE64, AlmacenEnMemoria

NUEVO = {
    "nombre": "Base líquida",
    "marca": "Marca C",
    "peso": "30 ml",
    "precio_compra": 30_000,
    "valor_venta": 55_000,
    "existencia": 6,
    "imagen": f"data:image/png;base64,{PNG_BASE64}",
}


def _campos(respuesta) -> dict[str, str]:
    return {error["loc"][-1]: error["msg"] for error in respuesta.json()["detail"]}


def test_hu01_e5_registra_producto_con_precios_e_imagen(
    duena: TestClient, almacen: AlmacenEnMemoria
):
    respuesta = duena.post("/api/productos", json=NUEVO)

    assert respuesta.status_code == 201
    producto = respuesta.json()
    assert producto["precio_compra"] == 30_000
    assert producto["valor_venta"] == 55_000
    assert producto["existencia"] == 6
    assert len(almacen.archivos) == 1
    imagen = duena.get(producto["imagen_url"])
    assert imagen.status_code == 200
    assert imagen.headers["content-type"] == "image/png"
    assert imagen.content == PNG


def test_hu01_e5_producto_exige_precio_de_compra_y_de_venta(duena: TestClient, db: Session):
    sin_precios = {k: v for k, v in NUEVO.items() if k not in ("precio_compra", "valor_venta")}

    respuesta = duena.post("/api/productos", json=sin_precios)

    assert respuesta.status_code == 422
    assert _campos(respuesta) == {
        "precio_compra": "Escribe a qué precio se compró.",
        "valor_venta": "Escribe a qué precio se va a vender.",
    }
    assert db.scalar(select(func.count()).select_from(Producto)) == 0


def test_hu01_e5_producto_sin_imagen_no_se_guarda(duena: TestClient, almacen: AlmacenEnMemoria):
    respuesta = duena.post("/api/productos", json={**NUEVO, "imagen": None})

    assert respuesta.status_code == 422
    assert _campos(respuesta) == {"imagen": "Agrega una imagen del producto."}
    assert almacen.archivos == {}


def test_hu01_e5_imagen_que_no_es_jpg_png_ni_webp_se_rechaza(duena: TestClient):
    respuesta = duena.post("/api/productos", json={**NUEVO, "imagen": "R0lGODlhAQABAAAAACw="})

    assert respuesta.status_code == 422
    assert _campos(respuesta) == {"imagen": "La imagen debe ser JPG, PNG o WebP."}


def test_hu01_e5_precios_deben_ser_mayores_a_cero(duena: TestClient):
    respuesta = duena.post("/api/productos", json={**NUEVO, "precio_compra": 0, "existencia": -1})

    assert respuesta.status_code == 422
    assert _campos(respuesta) == {
        "precio_compra": "El precio de compra debe ser mayor a $0.",
        "existencia": "La cantidad en inventario no puede ser negativa.",
    }


def test_hu01_e5_se_puede_vender_por_debajo_del_costo(duena: TestClient):
    respuesta = duena.post("/api/productos", json={**NUEVO, "valor_venta": 20_000})

    assert respuesta.status_code == 201


def test_hu01_e5_proveedor_es_opcional_pero_debe_existir(duena: TestClient, productos):
    con_proveedor = {**NUEVO, "proveedor_id": str(productos[0].proveedores[0].proveedor_id)}
    proveedor_falso = {
        **NUEVO,
        "nombre": "Otro",
        "proveedor_id": "00000000-0000-0000-0000-000000000000",
    }

    registrado = duena.post("/api/productos", json=con_proveedor).json()
    assert registrado["proveedores"] == [
        {
            "proveedor_id": con_proveedor["proveedor_id"],
            "proveedor_nombre": "Distribuidora Ejemplo",
            "precio_compra": 30_000,
        }
    ]
    respuesta = duena.post("/api/productos", json=proveedor_falso)
    assert respuesta.status_code == 422
    assert _campos(respuesta) == {"proveedor_id": "El proveedor no existe."}


def test_hu01_e6_producto_repetido_responde_409(duena: TestClient, almacen: AlmacenEnMemoria):
    assert duena.post("/api/productos", json=NUEVO).status_code == 201

    repetido = {**NUEVO, "nombre": "BASE LÍQUIDA", "marca": "marca c"}
    respuesta = duena.post("/api/productos", json=repetido)

    assert respuesta.status_code == 409
    assert respuesta.json()["detail"] == "Ya existe un producto con ese nombre, marca y peso."
    assert len(almacen.archivos) == 1


def test_hu01_e6_mismo_producto_con_otro_peso_no_es_repetido(duena: TestClient):
    assert duena.post("/api/productos", json=NUEVO).status_code == 201

    assert duena.post("/api/productos", json={**NUEVO, "peso": "50 ml"}).status_code == 201


def test_hu01_busca_productos_por_nombre_o_marca(duena: TestClient, productos):
    por_nombre = duena.get("/api/productos", params={"q": "labial"}).json()
    por_marca = duena.get("/api/productos", params={"q": "marca b"}).json()

    assert [p["nombre"] for p in por_nombre] == ["Labial mate"]
    assert [p["nombre"] for p in por_marca] == ["Polvo compacto"]


def test_hu01_lista_proveedores_para_el_producto(duena: TestClient, productos):
    respuesta = duena.get("/api/proveedores")

    assert [p["nombre"] for p in respuesta.json()] == ["Distribuidora Ejemplo"]
