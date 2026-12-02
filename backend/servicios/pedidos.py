"""Pedidos (HU01, HU02, HU03, HU09): registrar, listar, calcular, verificar stock y pagar.

`crear_pedido` guarda el pedido y su detalle en una sola transacción: o queda todo o nada.
`calcular_pedido` usa los mismos precios y reglas, pero no guarda nada (HU02, HU03).
`registrar_pago_contado` guarda el pago y marca el pedido como pagado en una transacción (HU09).
"""

import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.modelos import Cliente, DetallePedido, Pago, Pedido, Producto, User
from backend.reglas.inventario import ItemInventario, verificar_inventario, verificar_linea
from backend.reglas.pago import puede_registrar_pago_contado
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
    PagoContadoNuevo,
    PagoSalida,
    PedidoEnLista,
    PedidoNuevo,
    PedidoParaCalcular,
    PedidoSalida,
)
from backend.servicios.errores import ErrorCampo

LIMITE_LISTA = 200

CLIENTE_NO_EXISTE = "El cliente no existe. Búscalo de nuevo por su teléfono."
PRODUCTO_NO_EXISTE = "Uno de los productos ya no existe. Quítalo y búscalo de nuevo."
PEDIDO_NO_EXISTE = "El pedido no existe."
PEDIDO_NO_ES_CONTADO = "Solo los pedidos de contado admiten registrar pago aquí."
PEDIDO_YA_PAGADO = "Este pedido ya está marcado como pagado."


def _lineas_con_precio_e_inventario(
    session: Session, lineas_nuevas: list[LineaNueva]
) -> tuple[list[LineaPedido], list[ItemInventario]]:
    """Agrupa productos repetidos y trae su precio de venta y existencia actual del catálogo."""
    cantidades = agrupar_lineas((linea.producto_id, linea.cantidad) for linea in lineas_nuevas)
    productos = {
        producto.id: producto
        for producto in session.scalars(
            select(Producto).where(Producto.id.in_(cantidades.keys()))
        ).unique()
    }
    if len(productos) != len(cantidades):
        raise ErrorCampo("lineas", PRODUCTO_NO_EXISTE)

    lineas = [
        LineaPedido(producto_id, cantidad, productos[producto_id].valor_venta)
        for producto_id, cantidad in cantidades.items()
    ]
    items_inventario = [
        ItemInventario(producto_id, cantidad, productos[producto_id].existencia)
        for producto_id, cantidad in cantidades.items()
    ]
    return lineas, items_inventario


def calcular_pedido(session: Session, datos: PedidoParaCalcular) -> CalculoPedido:
    """Total, cuota inicial (HU03) y disponibilidad de inventario (HU02). No guarda nada."""
    lineas, items_inventario = _lineas_con_precio_e_inventario(session, datos.lineas)
    total = calcular_total(lineas)
    requiere_compra, detalle_inventario = verificar_inventario(items_inventario)
    disponibilidad_por_id = {d.producto_id: d for d in detalle_inventario}

    return CalculoPedido(
        lineas=[
            LineaCalculada(
                producto_id=linea.producto_id,
                cantidad=linea.cantidad,
                valor_unitario=linea.valor_unitario,
                subtotal=linea.cantidad * linea.valor_unitario,
                existencia=disponibilidad_por_id[linea.producto_id].existencia,
                disponible=disponibilidad_por_id[linea.producto_id].disponible,
                faltantes=disponibilidad_por_id[linea.producto_id].faltantes,
            )
            for linea in lineas
        ],
        total=total,
        requiere_cuota_inicial=(
            None
            if datos.modalidad_pago is None
            else requiere_cuota_inicial(datos.modalidad_pago, total)
        ),
        requiere_compra=requiere_compra,
    )


def crear_pedido(session: Session, datos: PedidoNuevo, documento_usuario: str) -> Pedido:
    cliente = session.get(Cliente, datos.cliente_id)
    if cliente is None:
        raise ErrorCampo("cliente_id", CLIENTE_NO_EXISTE)

    # El precio de venta del catálogo queda congelado en el detalle del pedido.
    lineas, items_inventario = _lineas_con_precio_e_inventario(session, datos.lineas)
    total = calcular_total(lineas)
    requiere_compra, _ = verificar_inventario(items_inventario)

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
        requiere_compra=requiere_compra,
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


def registrar_pago_contado(
    session: Session, pedido_id: uuid.UUID, datos: PagoContadoNuevo, documento_usuario: str
) -> Pedido:
    """Registra el pago de un pedido de contado y lo marca como pagado (HU09)."""
    pedido = session.get(Pedido, pedido_id)
    if pedido is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=PEDIDO_NO_EXISTE)
    if pedido.modalidad_pago != "contado":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=PEDIDO_NO_ES_CONTADO)
    if not puede_registrar_pago_contado(pedido.modalidad_pago, pedido.estado_pago):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=PEDIDO_YA_PAGADO)

    usuario_id = session.scalar(select(User.id).where(User.document == documento_usuario))
    pago = Pago(
        pedido_id=pedido.id,
        tipo="contado",
        valor=datos.valor,
        fecha=datos.fecha,
        medio=datos.medio,
        comprobante=datos.comprobante,
        registrado_por=usuario_id,
    )
    pedido.estado_pago = "pagado"
    session.add(pago)
    session.commit()
    session.refresh(pedido)
    return pedido


def listar_pedidos(
    session: Session,
    estado: str | None = None,
    requiere_compra: bool | None = None,
) -> list[Pedido]:
    consulta = select(Pedido).order_by(Pedido.consecutivo.desc()).limit(LIMITE_LISTA)
    if estado:
        consulta = consulta.where(Pedido.estado == estado)
    if requiere_compra is not None:
        consulta = consulta.where(Pedido.requiere_compra == requiere_compra)
    return list(session.scalars(consulta).unique())


def _cliente(pedido: Pedido) -> ClienteResumen:
    return ClienteResumen(
        id=pedido.cliente.id, nombre=pedido.cliente.nombre, telefono=pedido.cliente.telefono
    )


def _pago_contado(pedido: Pedido) -> PagoSalida | None:
    pago = next((p for p in pedido.pagos if p.tipo == "contado"), None)
    if pago is None:
        return None
    return PagoSalida(
        id=pago.id,
        tipo="contado",
        valor=pago.valor,
        fecha=pago.fecha,
        medio=pago.medio,  # type: ignore[arg-type]
        comprobante=pago.comprobante,
    )


def a_salida(pedido: Pedido) -> PedidoSalida:
    lineas_salida: list[LineaSalida] = []
    # Orden estable: por nombre de producto.
    for linea in sorted(pedido.detalle, key=lambda d: d.producto.nombre.lower()):
        disp = verificar_linea(linea.producto_id, linea.cantidad, linea.producto.existencia)
        lineas_salida.append(
            LineaSalida(
                producto_id=linea.producto_id,
                nombre=linea.producto.nombre,
                marca=linea.producto.marca,
                peso=linea.producto.peso,
                cantidad=linea.cantidad,
                valor_unitario=linea.valor_unitario,
                subtotal=linea.cantidad * linea.valor_unitario,
                existencia=disp.existencia,
                disponible=disp.disponible,
                faltantes=disp.faltantes,
            )
        )

    return PedidoSalida(
        id=pedido.id,
        consecutivo=pedido.consecutivo,
        cliente=_cliente(pedido),
        modalidad_pago=pedido.modalidad_pago,  # type: ignore[arg-type]
        estado=pedido.estado,
        estado_pago=pedido.estado_pago,
        pago_contado=_pago_contado(pedido),
        total=pedido.total,
        requiere_cuota_inicial=requiere_cuota_inicial(pedido.modalidad_pago, pedido.total),
        requiere_compra=pedido.requiere_compra,
        modalidad_entrega=pedido.modalidad_entrega,  # type: ignore[arg-type]
        direccion_entrega=pedido.direccion_entrega,
        fecha_entrega_acordada=pedido.fecha_entrega_acordada,
        creado_en=pedido.creado_en,
        lineas=lineas_salida,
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
        requiere_compra=pedido.requiere_compra,
        cantidad_productos=sum(linea.cantidad for linea in pedido.detalle),
        creado_en=pedido.creado_en,
    )


def obtener_pedido(session: Session, pedido_id: uuid.UUID) -> Pedido | None:
    return session.get(Pedido, pedido_id)
