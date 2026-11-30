"""Cartera (HU10): generar la deuda de un pedido a crédito y consultarla.

Las funciones que escriben (`al_cambiar_estado`, `generar_deuda`, `cargar_envio_a_deuda`) no
hacen commit: las llama el servicio que cambia el estado del pedido (HU04, HU08) dentro de su
propia transacción, para que el cambio de estado y la deuda queden juntos o no quede ninguno.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.modelos import Cliente, Deuda, Pedido
from backend.reglas.cartera import genera_deuda, saldo_cliente, saldo_inicial
from backend.reglas.envio import envio_cargado_al_cliente
from backend.schemas.cartera import DeudaEnLista, DeudaSalida, DeudasCliente
from backend.schemas.pedidos import ClienteResumen, LineaSalida
from backend.servicios.errores import NoEncontrado

ESTADO_ABIERTA = "abierta"
CLIENTE_NO_EXISTE = "El cliente no existe."
LIMITE_LISTA = 500


def _unidades(pedido: Pedido) -> int:
    return sum(linea.cantidad for linea in pedido.detalle)


def _deuda_del_pedido(session: Session, pedido_id: uuid.UUID) -> Deuda | None:
    return session.scalar(select(Deuda).where(Deuda.pedido_id == pedido_id))


def al_cambiar_estado(session: Session, pedido: Pedido, estado_nuevo: str) -> Deuda | None:
    """Punto único para cambiar el estado de un pedido. HU04 lo llama al registrar la cuota
    inicial completa (`cuota_inicial_abonada`) y HU08 al registrar la entrega (`entregado`).

    Cambia el estado y, si corresponde, genera la deuda. Devuelve la deuda creada o None.
    """
    pedido.estado = estado_nuevo
    if not genera_deuda(pedido.modalidad_pago, pedido.total, estado_nuevo):
        return None
    return generar_deuda(session, pedido)


def generar_deuda(session: Session, pedido: Pedido) -> Deuda | None:
    """Crea la deuda del pedido (E1, E2). Una sola por pedido: si ya existe, la devuelve sin
    crear otra. Si el saldo da $0 (cuota igual al total), no crea deuda y devuelve None."""
    existente = _deuda_del_pedido(session, pedido.id)
    if existente is not None:
        return existente

    cuota = pedido.cuota_inicial or 0
    envio = envio_cargado_al_cliente(pedido.costo_envio, _unidades(pedido))
    saldo = saldo_inicial(pedido.total, cuota, envio)
    if saldo <= 0:
        return None

    deuda = Deuda(
        pedido_id=pedido.id,
        cliente_id=pedido.cliente_id,
        valor_total=pedido.total,
        cuota_inicial=cuota,
        costo_envio=envio,
        saldo=saldo,
        estado=ESTADO_ABIERTA,
    )
    session.add(deuda)
    session.flush()
    return deuda


def cargar_envio_a_deuda(session: Session, pedido: Pedido) -> Deuda | None:
    """Para HU08: cuando se fija `pedido.costo_envio` de un pedido cuya deuda ya existe (crédito
    desde $100.000, que nace al pagar la cuota), suma al saldo el envío que le toca al cliente.
    Se puede llamar más de una vez: solo suma la diferencia."""
    deuda = _deuda_del_pedido(session, pedido.id)
    if deuda is None or deuda.estado != ESTADO_ABIERTA:
        return deuda
    nuevo = envio_cargado_al_cliente(pedido.costo_envio, _unidades(pedido))
    deuda.saldo += nuevo - deuda.costo_envio
    deuda.costo_envio = nuevo
    session.flush()
    return deuda


def listar_deudas(session: Session, estado: str | None = None) -> list[Deuda]:
    consulta = select(Deuda).order_by(Deuda.creada_en.desc()).limit(LIMITE_LISTA)
    if estado:
        consulta = consulta.where(Deuda.estado == estado)
    return list(session.scalars(consulta).unique())


def deudas_de_cliente(session: Session, cliente_id: uuid.UUID) -> DeudasCliente:
    """Deudas del cliente, la más antigua primero, con su saldo total (E3, E5)."""
    cliente = session.get(Cliente, cliente_id)
    if cliente is None:
        raise NoEncontrado(CLIENTE_NO_EXISTE)
    deudas = list(
        session.scalars(
            select(Deuda).where(Deuda.cliente_id == cliente_id).order_by(Deuda.creada_en)
        ).unique()
    )
    return DeudasCliente(
        cliente=_cliente(cliente),
        saldo_total=saldo_cliente(d.saldo for d in deudas if d.estado == ESTADO_ABIERTA),
        deudas=[a_salida(d) for d in deudas],
    )


def _cliente(cliente: Cliente) -> ClienteResumen:
    return ClienteResumen(id=cliente.id, nombre=cliente.nombre, telefono=cliente.telefono)


def a_salida(deuda: Deuda) -> DeudaSalida:
    pedido = deuda.pedido
    return DeudaSalida(
        id=deuda.id,
        pedido_id=pedido.id,
        pedido_consecutivo=pedido.consecutivo,
        pedido_estado=pedido.estado,
        creada_en=deuda.creada_en,
        valor_total=deuda.valor_total,
        cuota_inicial=deuda.cuota_inicial,
        costo_envio=deuda.costo_envio,
        saldo=deuda.saldo,
        estado=deuda.estado,  # type: ignore[arg-type]
        productos=[
            LineaSalida(
                producto_id=linea.producto_id,
                nombre=linea.producto.nombre,
                marca=linea.producto.marca,
                peso=linea.producto.peso,
                cantidad=linea.cantidad,
                valor_unitario=linea.valor_unitario,
                subtotal=linea.cantidad * linea.valor_unitario,
            )
            for linea in sorted(pedido.detalle, key=lambda d: d.producto.nombre.lower())
        ],
    )


def a_lista(deuda: Deuda) -> DeudaEnLista:
    return DeudaEnLista(
        id=deuda.id,
        cliente=_cliente(deuda.cliente),
        pedido_id=deuda.pedido_id,
        pedido_consecutivo=deuda.pedido.consecutivo,
        pedido_estado=deuda.pedido.estado,
        creada_en=deuda.creada_en,
        valor_total=deuda.valor_total,
        saldo=deuda.saldo,
        estado=deuda.estado,  # type: ignore[arg-type]
    )
