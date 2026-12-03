"""Sección Clientes (sin HU; ver docs/diseno.md, sección 5): listar con saldo, ver y corregir
datos, y ver los pedidos de un cliente.

E1 Lista de clientes con saldo · E2 Lista vacía · E3 Ver un cliente · E4 Corregir datos ·
E5 Datos inválidos · E6 Teléfono de otro cliente · E7 Cliente inexistente · E8 Sin sesión ·
E9 Pedidos del cliente.
"""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.modelos import Cliente, DetallePedido, Deuda, Pedido, Producto

DATOS = {
    "nombre": "Laura Gómez Arango",
    "telefono": "300 555 0199",
    "direccion_trabajo": "CC Monterrey, piso 3",
    "direccion_residencia": "Calle 10 # 43-20, Medellín",
    "numero_local": "",
    "acepta_whatsapp": True,
}


def _campos(respuesta) -> dict[str, str]:
    return {error["loc"][-1]: error["msg"] for error in respuesta.json()["detail"]}


def _otro_cliente(db: Session, nombre: str, telefono: str) -> Cliente:
    otro = Cliente(
        nombre=nombre,
        telefono=telefono,
        direccion_trabajo="CC Unicentro",
        direccion_residencia="Carrera 70 # 1-10",
    )
    db.add(otro)
    db.commit()
    return otro


def _pedido(db: Session, cliente: Cliente, producto: Producto, cantidad: int = 1) -> Pedido:
    pedido = Pedido(
        cliente_id=cliente.id,
        modalidad_pago="credito",
        estado="despachado",
        total=producto.valor_venta * cantidad,
        detalle=[
            DetallePedido(
                producto_id=producto.id, cantidad=cantidad, valor_unitario=producto.valor_venta
            )
        ],
    )
    db.add(pedido)
    db.commit()
    db.refresh(pedido)
    return pedido


def _deuda(db: Session, pedido: Pedido, saldo: int, estado: str = "abierta") -> None:
    db.add(
        Deuda(
            pedido_id=pedido.id,
            cliente_id=pedido.cliente_id,
            valor_total=pedido.total,
            saldo=saldo,
            estado=estado,
        )
    )
    db.commit()


def test_clientes_e1_lista_todos_en_orden_alfabetico_con_saldo_de_deudas_abiertas(
    duena: TestClient, db: Session, cliente: Cliente, productos: list[Producto]
):
    andrea = _otro_cliente(db, "andrea Pérez", "3101112233")
    _deuda(db, _pedido(db, cliente, productos[0]), 25_000)
    _deuda(db, _pedido(db, cliente, productos[0], 2), 30_000)
    _deuda(db, _pedido(db, cliente, productos[0]), 0, estado="cerrada")

    respuesta = duena.get("/api/clientes/lista")

    assert respuesta.status_code == 200
    filas = respuesta.json()
    assert [f["nombre"] for f in filas] == ["andrea Pérez", "Laura Gómez"]
    assert filas[0]["id"] == andrea.id
    assert filas[0]["saldo_pendiente"] == 0
    assert filas[1]["saldo_pendiente"] == 55_000
    assert filas[1]["numero_local"] == "214"
    assert filas[1]["acepta_whatsapp"] is False


def test_clientes_e2_sin_clientes_la_lista_viene_vacia(contador: TestClient):
    respuesta = contador.get("/api/clientes/lista")

    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_clientes_e3_ver_un_cliente_devuelve_sus_datos(duena: TestClient, cliente: Cliente):
    respuesta = duena.get(f"/api/clientes/{cliente.id}")

    assert respuesta.status_code == 200
    assert respuesta.json()["nombre"] == "Laura Gómez"
    assert respuesta.json()["direccion_trabajo"] == "CC Monterrey, piso 2"


def test_clientes_e4_corregir_datos_guarda_todo_incluido_el_telefono(
    duena: TestClient, db: Session, cliente: Cliente
):
    respuesta = duena.put(f"/api/clientes/{cliente.id}", json=DATOS)

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["telefono"] == "3005550199"
    assert cuerpo["numero_local"] is None
    assert cuerpo["acepta_whatsapp"] is True
    db.refresh(cliente)
    assert cliente.nombre == "Laura Gómez Arango"
    assert cliente.telefono == "3005550199"


def test_clientes_e4_conservar_el_mismo_telefono_no_es_conflicto(
    duena: TestClient, cliente: Cliente
):
    respuesta = duena.put(
        f"/api/clientes/{cliente.id}", json={**DATOS, "telefono": cliente.telefono}
    )

    assert respuesta.status_code == 200


def test_clientes_e5_datos_vacios_o_telefono_invalido_responden_422_por_campo(
    duena: TestClient, db: Session, cliente: Cliente
):
    respuesta = duena.put(
        f"/api/clientes/{cliente.id}",
        json={**DATOS, "nombre": "  ", "telefono": "12345", "direccion_trabajo": ""},
    )

    assert respuesta.status_code == 422
    assert _campos(respuesta) == {
        "nombre": "Escribe el nombre del cliente.",
        "telefono": "Escribe un celular de 10 dígitos que empiece por 3.",
        "direccion_trabajo": "Escribe la dirección de trabajo.",
    }
    db.refresh(cliente)
    assert cliente.nombre == "Laura Gómez"


def test_clientes_e6_telefono_de_otro_cliente_responde_409(
    duena: TestClient, db: Session, cliente: Cliente
):
    _otro_cliente(db, "Andrea Pérez", "3101112233")

    respuesta = duena.put(f"/api/clientes/{cliente.id}", json={**DATOS, "telefono": "3101112233"})

    assert respuesta.status_code == 409
    assert respuesta.json() == {
        "detail": "Ya hay un cliente registrado con ese teléfono.",
        "campo": "telefono",
    }
    db.refresh(cliente)
    assert cliente.telefono == "3005550112"


def test_clientes_e7_cliente_inexistente_responde_404(duena: TestClient):
    falso = 900001

    assert duena.get(f"/api/clientes/{falso}").status_code == 404
    respuesta = duena.put(f"/api/clientes/{falso}", json=DATOS)
    assert respuesta.status_code == 404
    assert respuesta.json()["detail"] == "El cliente no existe."


def test_clientes_e8_sin_sesion_responde_401(client: TestClient, cliente: Cliente):
    assert client.get("/api/clientes/lista").status_code == 401
    assert client.get(f"/api/clientes/{cliente.id}").status_code == 401
    assert client.put(f"/api/clientes/{cliente.id}", json=DATOS).status_code == 401


def test_clientes_e9_pedidos_filtrados_por_cliente_mas_reciente_primero(
    duena: TestClient, db: Session, cliente: Cliente, productos: list[Producto]
):
    otro = _otro_cliente(db, "Andrea Pérez", "3101112233")
    primero = _pedido(db, cliente, productos[0])
    _pedido(db, otro, productos[0])
    segundo = _pedido(db, cliente, productos[0], 2)

    respuesta = duena.get("/api/pedidos", params={"cliente_id": cliente.id})

    assert respuesta.status_code == 200
    assert [p["id"] for p in respuesta.json()] == [segundo.id, primero.id]
    assert {p["cliente"]["telefono"] for p in respuesta.json()} == {"3005550112"}


def test_clientes_e9_cliente_sin_pedidos_recibe_lista_vacia(duena: TestClient, cliente: Cliente):
    respuesta = duena.get("/api/pedidos", params={"cliente_id": cliente.id})

    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_ids_cliente_con_id_que_no_es_entero_responde_422(duena: TestClient):
    respuesta = duena.get("/api/clientes/11111111-1111-1111-1111-111111111111")

    assert respuesta.status_code == 422
