"""Sección Inventario: editar productos, varios proveedores por producto, ajustar existencia y
desactivar. No es una HU del backlog (pedido de Sergio, 2 dic 2026); escenarios en el PR:

E1 editar los datos · E2 edición repetida · E3 proveedores y precios · E4 registrar uno que ya
existe · E5 ajustar existencia con motivo e historial · E6 desactivar y reactivar · E7 el precio
de venta nuevo no cambia pedidos guardados.

Fixture `productos`: Labial mate (existencia 10, Distribuidora Ejemplo a $12.000) y
Polvo compacto (existencia 0, sin proveedor a $20.000).
"""

import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.modelos import AjusteInventario, Producto, Proveedor
from backend.tests.api.conftest import PNG_BASE64, AlmacenEnMemoria

JPG = b"\xff\xd8\xff" + b"\x00" * 32


def _campos(respuesta) -> dict[str, str]:
    return {error["loc"][-1]: error["msg"] for error in respuesta.json()["detail"]}


def _edicion(producto: Producto, **cambios) -> dict:
    datos = {
        "nombre": producto.nombre,
        "marca": producto.marca,
        "peso": producto.peso,
        "valor_venta": producto.valor_venta,
        "proveedores": [
            {
                "proveedor_id": str(p.proveedor_id) if p.proveedor_id else None,
                "precio_compra": p.precio_compra,
            }
            for p in producto.proveedores
        ],
    }
    datos.update(cambios)
    return datos


@pytest.fixture
def otro_proveedor(db: Session) -> Proveedor:
    proveedor = Proveedor(id=uuid.uuid4(), nombre="Importadora Norte", telefono="3120000000")
    db.add(proveedor)
    db.commit()
    return proveedor


# E1 · Editar los datos del producto


def test_inventario_e1_edita_nombre_marca_peso_y_precio_de_venta(duena: TestClient, productos):
    labial = productos[0]

    respuesta = duena.put(
        f"/api/productos/{labial.id}",
        json=_edicion(
            labial, nombre="Labial mate larga duración", peso="4,5 g", valor_venta=27_000
        ),
    )

    assert respuesta.status_code == 200
    producto = respuesta.json()
    assert producto["nombre"] == "Labial mate larga duración"
    assert producto["peso"] == "4,5 g"
    assert producto["valor_venta"] == 27_000
    # La existencia no se edita aquí.
    assert producto["existencia"] == 10


def test_inventario_e1_editar_valida_igual_que_registrar(duena: TestClient, productos):
    respuesta = duena.put(
        f"/api/productos/{productos[0].id}",
        json=_edicion(productos[0], nombre=" ", valor_venta=0),
    )

    assert respuesta.status_code == 422
    assert _campos(respuesta) == {
        "nombre": "Escribe el nombre del producto.",
        "valor_venta": "El precio de venta debe ser mayor a $0.",
    }


def test_inventario_e1_sin_imagen_conserva_la_actual_y_con_imagen_la_reemplaza(
    duena: TestClient, productos, almacen: AlmacenEnMemoria
):
    labial = productos[0]
    almacen.archivos["labial.png"] = b"anterior"
    sin_imagen = duena.put(f"/api/productos/{labial.id}", json=_edicion(labial)).json()

    con_imagen = duena.put(
        f"/api/productos/{labial.id}",
        json=_edicion(labial, imagen=f"data:image/png;base64,{PNG_BASE64}"),
    ).json()

    assert "labial.png" not in almacen.archivos
    assert len(almacen.archivos) == 1
    assert con_imagen["imagen_url"] != sin_imagen["imagen_url"]
    assert duena.get(con_imagen["imagen_url"]).headers["content-type"] == "image/png"


def test_inventario_e1_producto_que_no_existe_responde_404(duena: TestClient, productos):
    respuesta = duena.put(f"/api/productos/{uuid.uuid4()}", json=_edicion(productos[0]))

    assert respuesta.status_code == 404


# E2 · La edición deja un producto repetido


def test_inventario_e2_editar_a_un_producto_que_ya_existe_responde_409(
    duena: TestClient, productos
):
    labial, polvo = productos

    respuesta = duena.put(
        f"/api/productos/{polvo.id}",
        json=_edicion(polvo, nombre="LABIAL MATE", marca="marca a", peso="4 g"),
    )

    assert respuesta.status_code == 409
    assert respuesta.json()["detail"] == "Ya existe un producto con ese nombre, marca y peso."
    assert respuesta.json()["existente_id"] == str(labial.id)


# E3 · Un producto, varios proveedores con su precio


def test_inventario_e3_agrega_otro_proveedor_con_su_precio(
    duena: TestClient, productos, otro_proveedor: Proveedor
):
    labial = productos[0]
    proveedores = _edicion(labial)["proveedores"] + [
        {"proveedor_id": str(otro_proveedor.id), "precio_compra": 14_000}
    ]

    producto = duena.put(
        f"/api/productos/{labial.id}", json=_edicion(labial, proveedores=proveedores)
    ).json()

    assert [(p["proveedor_nombre"], p["precio_compra"]) for p in producto["proveedores"]] == [
        ("Importadora Norte", 14_000),
        ("Distribuidora Ejemplo", 12_000),
    ]
    # Referencia: el precio más alto.
    assert producto["precio_compra"] == 14_000


def test_inventario_e3_cambia_precio_y_quita_proveedor(
    duena: TestClient, productos, otro_proveedor: Proveedor
):
    labial = productos[0]
    solo_el_nuevo = [{"proveedor_id": str(otro_proveedor.id), "precio_compra": 11_000}]

    producto = duena.put(
        f"/api/productos/{labial.id}", json=_edicion(labial, proveedores=solo_el_nuevo)
    ).json()

    assert [p["proveedor_nombre"] for p in producto["proveedores"]] == ["Importadora Norte"]
    assert producto["precio_compra"] == 11_000


def test_inventario_e3_exige_un_precio_y_no_repite_proveedores(duena: TestClient, productos):
    labial = productos[0]
    repetido = _edicion(labial)["proveedores"] * 2
    dos_sin_proveedor = [{"proveedor_id": None, "precio_compra": 1_000}] * 2

    sin_precios = duena.put(f"/api/productos/{labial.id}", json=_edicion(labial, proveedores=[]))
    con_repetido = duena.put(
        f"/api/productos/{labial.id}", json=_edicion(labial, proveedores=repetido)
    )
    con_dos_sin = duena.put(
        f"/api/productos/{labial.id}", json=_edicion(labial, proveedores=dos_sin_proveedor)
    )

    assert _campos(sin_precios) == {
        "proveedores": "Agrega al menos un proveedor con su precio de compra."
    }
    assert _campos(con_repetido) == {
        "proveedores": "Ese proveedor ya está en la lista. Cambia su precio en lugar de repetirlo."
    }
    assert _campos(con_dos_sin) == {"proveedores": "Solo puede haber un precio sin proveedor."}


def test_inventario_e3_precio_de_cada_proveedor_mayor_a_cero_y_proveedor_existente(
    duena: TestClient, productos
):
    labial = productos[0]
    precio_cero = [{"proveedor_id": None, "precio_compra": 0}]
    proveedor_falso = [{"proveedor_id": str(uuid.uuid4()), "precio_compra": 5_000}]

    con_cero = duena.put(
        f"/api/productos/{labial.id}", json=_edicion(labial, proveedores=precio_cero)
    )
    con_falso = duena.put(
        f"/api/productos/{labial.id}", json=_edicion(labial, proveedores=proveedor_falso)
    )

    assert con_cero.status_code == 422
    assert _campos(con_cero) == {"precio_compra": "El precio de compra debe ser mayor a $0."}
    assert _campos(con_falso) == {"proveedores": "El proveedor no existe."}


# E4 · Registrar un producto que ya existe (para otro proveedor)


def test_inventario_e4_registrar_uno_existente_trae_el_producto_para_abrirlo(
    duena: TestClient, productos, otro_proveedor: Proveedor, db: Session
):
    labial = productos[0]
    repetido = {
        "nombre": "Labial mate",
        "marca": "Marca A",
        "peso": "4 g",
        "precio_compra": 14_000,
        "valor_venta": 25_000,
        "existencia": 3,
        "proveedor_id": str(otro_proveedor.id),
        "imagen": PNG_BASE64,
    }

    respuesta = duena.post("/api/productos", json=repetido)

    assert respuesta.status_code == 409
    assert respuesta.json()["existente_id"] == str(labial.id)
    assert duena.get(f"/api/productos/{labial.id}").json()["nombre"] == "Labial mate"
    assert db.scalar(select(func.count()).select_from(Producto)) == 2


# E5 · Ajustar existencia con motivo, y su historial


def test_inventario_e5_ajusta_existencia_y_guarda_motivo_quien_y_cuando(
    duena: TestClient, productos
):
    labial = productos[0]

    respuesta = duena.post(
        f"/api/productos/{labial.id}/ajustes", json={"existencia": 7, "motivo": "conteo"}
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["existencia"] == 7
    historial = duena.get(f"/api/productos/{labial.id}/ajustes").json()
    assert len(historial) == 1
    assert historial[0]["existencia_anterior"] == 10
    assert historial[0]["existencia_nueva"] == 7
    assert historial[0]["motivo_texto"] == "Conteo físico"
    assert historial[0]["usuario_nombre"] == "Dueña Prueba"
    assert historial[0]["creado_en"]


def test_inventario_e5_ajuste_a_cero_lo_deja_agotado(duena: TestClient, productos):
    respuesta = duena.post(
        f"/api/productos/{productos[0].id}/ajustes",
        json={"existencia": 0, "motivo": "danado", "nota": "Se partieron en el envío"},
    )

    assert respuesta.json()["agotado"] is True


def test_inventario_e5_ajuste_invalido_no_cambia_nada(duena: TestClient, productos, db: Session):
    labial = productos[0]

    igual = duena.post(
        f"/api/productos/{labial.id}/ajustes", json={"existencia": 10, "motivo": "conteo"}
    )
    sin_motivo = duena.post(f"/api/productos/{labial.id}/ajustes", json={"existencia": 3})
    otro_sin_nota = duena.post(
        f"/api/productos/{labial.id}/ajustes", json={"existencia": 3, "motivo": "otro"}
    )
    negativa = duena.post(
        f"/api/productos/{labial.id}/ajustes", json={"existencia": -2, "motivo": "conteo"}
    )

    assert _campos(igual) == {
        "existencia": "La existencia nueva es igual a la actual. Escribe la cantidad que hay ahora."
    }
    assert _campos(sin_motivo) == {"motivo": "Elige el motivo del ajuste."}
    assert _campos(otro_sin_nota) == {
        "nota": "Cuenta en pocas palabras por qué cambia la existencia."
    }
    assert _campos(negativa) == {"existencia": "La existencia no puede ser negativa."}
    assert db.scalar(select(func.count()).select_from(AjusteInventario)) == 0
    assert duena.get(f"/api/productos/{labial.id}").json()["existencia"] == 10


def test_inventario_e5_el_contador_tambien_ajusta(contador: TestClient, productos):
    respuesta = contador.post(
        f"/api/productos/{productos[1].id}/ajustes", json={"existencia": 4, "motivo": "correccion"}
    )

    assert respuesta.status_code == 200
    historial = contador.get(f"/api/productos/{productos[1].id}/ajustes").json()
    assert historial[0]["usuario_nombre"] == "Contador Prueba"


def test_inventario_e5_sin_sesion_no_ajusta(client: TestClient, productos):
    respuesta = client.post(
        f"/api/productos/{productos[0].id}/ajustes", json={"existencia": 3, "motivo": "conteo"}
    )

    assert respuesta.status_code == 401


# E6 · Desactivar y reactivar


def test_inventario_e6_desactivado_no_sale_en_nuevo_pedido_y_si_en_inventario(
    duena: TestClient, productos
):
    labial = productos[0]

    desactivado = duena.post(f"/api/productos/{labial.id}/desactivar").json()

    assert desactivado["activo"] is False
    assert duena.get("/api/productos", params={"q": "labial"}).json() == []
    inactivos = duena.get("/api/productos", params={"activos": "no"}).json()
    todos = duena.get("/api/productos", params={"activos": "todos"}).json()
    assert [p["nombre"] for p in inactivos] == ["Labial mate"]
    assert len(todos) == 2


def test_inventario_e6_producto_desactivado_no_entra_a_un_pedido(
    duena: TestClient, productos, cliente
):
    labial = productos[0]
    duena.post(f"/api/productos/{labial.id}/desactivar")

    respuesta = duena.post(
        "/api/pedidos",
        json={
            "cliente_id": str(cliente.id),
            "modalidad_pago": "contado",
            "lineas": [{"producto_id": str(labial.id), "cantidad": 1}],
        },
    )

    assert respuesta.status_code == 422
    assert _campos(respuesta) == {
        "lineas": "Labial mate está desactivado. Quítalo del pedido o reactívalo en Inventario."
    }


def test_inventario_e6_reactivar_lo_devuelve_a_nuevo_pedido(duena: TestClient, productos):
    labial = productos[0]
    duena.post(f"/api/productos/{labial.id}/desactivar")

    reactivado = duena.post(f"/api/productos/{labial.id}/activar").json()

    assert reactivado["activo"] is True
    assert [p["nombre"] for p in duena.get("/api/productos", params={"q": "labial"}).json()] == [
        "Labial mate"
    ]


# E7 · El precio de venta nuevo no cambia los pedidos guardados


def test_inventario_e7_cambiar_precio_de_venta_no_cambia_pedidos_guardados(
    duena: TestClient, productos, cliente
):
    labial = productos[0]
    pedido = duena.post(
        "/api/pedidos",
        json={
            "cliente_id": str(cliente.id),
            "modalidad_pago": "contado",
            "lineas": [{"producto_id": str(labial.id), "cantidad": 2}],
        },
    ).json()

    duena.put(f"/api/productos/{labial.id}", json=_edicion(labial, valor_venta=30_000))

    lista = duena.get("/api/pedidos").json()
    assert pedido["total"] == 50_000
    assert next(p for p in lista if p["id"] == pedido["id"])["total"] == 50_000
