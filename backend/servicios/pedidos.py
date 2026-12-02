"""Pedidos (HU01, HU03): registrar, listar y calcular el total.

`crear_pedido` guarda el pedido y su detalle en una sola transacción: o queda todo o nada.
`calcular_pedido` usa los mismos precios y reglas, pero no guarda nada (HU03).
"""

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.modelos import Cliente, DetallePedido, Pedido, Producto, User
from backend.reglas.pedido import (
    LineaPedido,
    agrupar_lineas,
    calcular_total,
    estado_inicial,
    estado_pago_inicial,
    requiere_cuota_inicial,
)
from backend.schemas.pedidos import (
    CalculoPedido,
    ClienteResumen,
    LineaCalculada,
    LineaNueva,
    LineaSalida,
    PedidoEnLista,
    PedidoNuevo,
    PedidoParaCalcular,
    PedidoSalida,
)
from backend.servicios.errores import ErrorCampo

LIMITE_LISTA = 200

CLIENTE_NO_EXISTE = "El cliente no existe. Búscalo de nuevo por su teléfono."
PRODUCTO_NO_EXISTE = "Uno de los productos ya no existe. Quítalo y búscalo de nuevo."


def _lineas_con_precio(session: Session, lineas_nuevas: list[LineaNueva]) -> list[LineaPedido]:
    """Agrupa los productos repetidos y les pone el precio de venta actual del catálogo."""
    cantidades = agrupar_lineas((linea.producto_id, linea.cantidad) for linea in lineas_nuevas)
    productos = {
        producto.id: producto
        for producto in session.scalars(
            select(Producto).where(Producto.id.in_(cantidades.keys()))
        ).unique()
    }
    if len(productos) != len(cantidades):
        raise ErrorCampo("lineas", PRODUCTO_NO_EXISTE)
    return [
        LineaPedido(producto_id, cantidad, productos[producto_id].valor_venta)
        for producto_id, cantidad in cantidades.items()
    ]


def calcular_pedido(session: Session, datos: PedidoParaCalcular) -> CalculoPedido:
    """Total y cuota inicial de un pedido en armado (HU03, E1 a E4). No guarda nada."""
    lineas = _lineas_con_precio(session, datos.lineas)
    total = calcular_total(lineas)
    return CalculoPedido(
        lineas=[
            LineaCalculada(
                producto_id=linea.producto_id,
                cantidad=linea.cantidad,
                valor_unitario=linea.valor_unitario,
                subtotal=linea.cantidad * linea.valor_unitario,
            )
            for linea in lineas
        ],
        total=total,
        requiere_cuota_inicial=(
            None
            if datos.modalidad_pago is None
            else requiere_cuota_inicial(datos.modalidad_pago, total)
        ),
    )


def crear_pedido(session: Session, datos: PedidoNuevo, documento_usuario: str) -> Pedido:
    cliente = session.get(Cliente, datos.cliente_id)
    if cliente is None:
        raise ErrorCampo("cliente_id", CLIENTE_NO_EXISTE)

    # El precio de venta del catálogo queda congelado en el detalle del pedido.
    lineas = _lineas_con_precio(session, datos.lineas)
    total = calcular_total(lineas)

    direccion = None
    if datos.modalidad_entrega == "domicilio":
        direccion = datos.direccion_entrega or cliente.direccion_trabajo

    pedido = Pedido(
        cliente_id=cliente.id,
        modalidad_pago=datos.modalidad_pago,
        # Crédito desde $100.000: Esperando cuota inicial (HU03, RN01); si no, Registrado.
        estado=estado_inicial(datos.modalidad_pago, total),
        estado_pago=estado_pago_inicial(datos.modalidad_pago),
        total=total,
        modalidad_entrega=datos.modalidad_entrega,
        direccion_entrega=direccion,
        fecha_entrega_acordada=datos.fecha_entrega_acordada,
        creado_por=session.scalar(select(User.id).where(User.document == documento_usuario)),
        detalle=[
            DetallePedido(
                producto_id=linea.producto_id,
                cantidad=linea.cantidad,
                valor_unitario=linea.valor_unitario,
            )
            for linea in lineas
        ],
    )
    session.add(pedido)
    session.commit()
    session.refresh(pedido)  # Trae el consecutivo que puso la base de datos.
    return pedido


def listar_pedidos(session: Session, estado: str | None = None) -> list[Pedido]:
    consulta = select(Pedido).order_by(Pedido.consecutivo.desc()).limit(LIMITE_LISTA)
    if estado:
        consulta = consulta.where(Pedido.estado == estado)
    return list(session.scalars(consulta).unique())


def _cliente(pedido: Pedido) -> ClienteResumen:
    return ClienteResumen(
        id=pedido.cliente.id, nombre=pedido.cliente.nombre, telefono=pedido.cliente.telefono
    )


def a_salida(pedido: Pedido) -> PedidoSalida:
    return PedidoSalida(
        id=pedido.id,
        consecutivo=pedido.consecutivo,
        cliente=_cliente(pedido),
        modalidad_pago=pedido.modalidad_pago,  # type: ignore[arg-type]
        estado=pedido.estado,
        estado_pago=pedido.estado_pago,
        total=pedido.total,
        requiere_cuota_inicial=requiere_cuota_inicial(pedido.modalidad_pago, pedido.total),
        modalidad_entrega=pedido.modalidad_entrega,  # type: ignore[arg-type]
        direccion_entrega=pedido.direccion_entrega,
        fecha_entrega_acordada=pedido.fecha_entrega_acordada,
        creado_en=pedido.creado_en,
        lineas=[
            LineaSalida(
                producto_id=linea.producto_id,
                nombre=linea.producto.nombre,
                marca=linea.producto.marca,
                peso=linea.producto.peso,
                cantidad=linea.cantidad,
                valor_unitario=linea.valor_unitario,
                subtotal=linea.cantidad * linea.valor_unitario,
            )
            # Orden estable: por nombre de producto.
            for linea in sorted(pedido.detalle, key=lambda d: d.producto.nombre.lower())
        ],
    )


def a_lista(pedido: Pedido) -> PedidoEnLista:
    return PedidoEnLista(
        id=pedido.id,
        consecutivo=pedido.consecutivo,
        cliente=_cliente(pedido),
        modalidad_pago=pedido.modalidad_pago,  # type: ignore[arg-type]
        estado=pedido.estado,
        estado_pago=pedido.estado_pago,
        total=pedido.total,
        cantidad_productos=sum(linea.cantidad for linea in pedido.detalle),
        creado_en=pedido.creado_en,
    )


def obtener_pedido(session: Session, pedido_id: uuid.UUID) -> Pedido | None:
    return session.get(Pedido, pedido_id)
