"""Cartera (HU10, HU11, HU12): deudas, estado de cuenta y envío por WhatsApp."""

import uuid
from datetime import UTC, datetime
from typing import Literal

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.modelos import Cliente, Deuda, EnvioEstadoCuenta, Pedido
from backend.reglas.cartera import (
    genera_deuda,
    saldo_cliente,
    saldo_inicial,
    situacion_estado_cuenta,
    valor_compra,
)
from backend.reglas.envio import envio_cargado_al_cliente
from backend.schemas.cartera import (
    CompraEstadoCuenta,
    DeudaEnLista,
    DeudaSalida,
    DeudasCliente,
    EnvioEstadoCuentaSalida,
    EstadoCuenta,
    ResultadoEnvioMasivo,
)
from backend.schemas.pedidos import ClienteResumen, LineaSalida
from backend.servicios.errores import Conflicto, NoEncontrado
from backend.servicios.estado_cuenta_pdf import HORA_COLOMBIA, generar_pdf, nombre_archivo
from backend.whatsapp.cliente import ClienteWhatsApp, ErrorWhatsApp
from backend.whatsapp.plantillas import (
    plantilla_estado_cuenta_actualizado,
    plantilla_estado_cuenta_quincenal,
    telefono_e164,
)

ESTADO_ABIERTA = "abierta"
CLIENTE_NO_EXISTE = "El cliente no existe."
CLIENTE_SIN_SALDO = "El cliente está al día: no tiene saldo pendiente para enviar."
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


def _cliente_y_deudas(session: Session, cliente_id: uuid.UUID) -> tuple[Cliente, list[Deuda]]:
    """El cliente y todas sus deudas (abiertas y cerradas), la más antigua primero."""
    cliente = session.get(Cliente, cliente_id)
    if cliente is None:
        raise NoEncontrado(CLIENTE_NO_EXISTE)
    deudas = list(
        session.scalars(
            select(Deuda).where(Deuda.cliente_id == cliente_id).order_by(Deuda.creada_en)
        ).unique()
    )
    return cliente, deudas


def _saldo_total(deudas: list[Deuda]) -> int:
    return saldo_cliente(d.saldo for d in deudas if d.estado == ESTADO_ABIERTA)


def ultimo_envio_cliente(session: Session, cliente_id: uuid.UUID) -> datetime | None:
    """Fecha del último envío de estado de cuenta registrado para el cliente (HU12 E3)."""
    return session.scalar(
        select(EnvioEstadoCuenta.fecha)
        .where(EnvioEstadoCuenta.cliente_id == cliente_id)
        .order_by(EnvioEstadoCuenta.fecha.desc())
        .limit(1)
    )


def deudas_de_cliente(session: Session, cliente_id: uuid.UUID) -> DeudasCliente:
    """Deudas del cliente, la más antigua primero, con su saldo total (E3, E5)."""
    cliente, deudas = _cliente_y_deudas(session, cliente_id)
    return DeudasCliente(
        cliente=_cliente(cliente),
        saldo_total=_saldo_total(deudas),
        deudas=[a_salida(d) for d in deudas],
    )


def estado_de_cuenta(
    session: Session, cliente_id: uuid.UUID, ahora: datetime | None = None
) -> EstadoCuenta:
    """Estado de cuenta del cliente (HU11, HU12, RN07)."""
    cliente, deudas = _cliente_y_deudas(session, cliente_id)
    compras = sorted((_compra(d) for d in deudas), key=lambda c: _en_utc(c.fecha_compra))
    saldo_total = _saldo_total(deudas)
    return EstadoCuenta(
        cliente=_cliente(cliente),
        fecha_consulta=(ahora or datetime.now(HORA_COLOMBIA)).astimezone(HORA_COLOMBIA),
        situacion=situacion_estado_cuenta(len(deudas), saldo_total),  # type: ignore[arg-type]
        saldo_total=saldo_total,
        ultimo_envio=ultimo_envio_cliente(session, cliente.id),
        compras=compras,
    )


def _envio_a_salida(envio: EnvioEstadoCuenta, cliente: Cliente) -> EnvioEstadoCuentaSalida:
    return EnvioEstadoCuentaSalida(
        id=envio.id,
        cliente_id=cliente.id,
        cliente_nombre=cliente.nombre,
        cliente_telefono=cliente.telefono,
        fecha=envio.fecha,
        saldo_enviado=envio.saldo_enviado,
        whatsapp_message_id=envio.whatsapp_message_id,
        estado_entrega=envio.estado_entrega,  # type: ignore[arg-type]
    )


def enviar_estado_cuenta_cliente(
    session: Session,
    cliente_id: uuid.UUID,
    whatsapp: ClienteWhatsApp,
    modalidad: Literal["individual", "quincenal"] = "individual",
) -> EnvioEstadoCuentaSalida:
    """Genera el PDF y envía por WhatsApp el estado de cuenta de un cliente con saldo (HU12)."""
    cliente = session.get(Cliente, cliente_id)
    if cliente is None:
        raise NoEncontrado(CLIENTE_NO_EXISTE)

    estado = estado_de_cuenta(session, cliente_id)
    if estado.saldo_total <= 0:
        raise Conflicto("cliente", CLIENTE_SIN_SALDO)

    pdf_bytes = generar_pdf(estado)
    archivo = nombre_archivo(estado)
    if modalidad == "quincenal":
        plantilla = plantilla_estado_cuenta_quincenal(
            cliente.nombre, estado.saldo_total, estado.fecha_consulta, archivo
        )
    else:
        plantilla = plantilla_estado_cuenta_actualizado(
            cliente.nombre, estado.saldo_total, archivo
        )

    try:
        resultado = whatsapp.enviar_documento_plantilla(
            telefono_e164(cliente.telefono), pdf_bytes, archivo, plantilla
        )
    except ErrorWhatsApp as err:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"No se pudo enviar el estado de cuenta por WhatsApp: {err}",
        ) from err

    envio = EnvioEstadoCuenta(
        cliente_id=cliente.id,
        fecha=datetime.now(HORA_COLOMBIA),
        saldo_enviado=estado.saldo_total,
        whatsapp_message_id=resultado.message_id,
        estado_entrega=resultado.estado_entrega,
    )
    session.add(envio)
    session.commit()
    session.refresh(envio)
    return _envio_a_salida(envio, cliente)


def enviar_estados_cuenta_quincenal(
    session: Session, whatsapp: ClienteWhatsApp
) -> ResultadoEnvioMasivo:
    """Envía por WhatsApp el estado de cuenta en PDF a todos los clientes con saldo > $0."""
    ahora = datetime.now(HORA_COLOMBIA)
    clientes = list(session.scalars(select(Cliente).order_by(Cliente.nombre)).unique())

    detalles: list[EnvioEstadoCuentaSalida] = []
    omitidos_al_dia = 0
    fallidos = 0

    for cliente in clientes:
        estado = estado_de_cuenta(session, cliente.id, ahora=ahora)
        if estado.saldo_total <= 0:
            omitidos_al_dia += 1
            continue

        pdf_bytes = generar_pdf(estado)
        archivo = nombre_archivo(estado)
        plantilla = plantilla_estado_cuenta_quincenal(
            cliente.nombre, estado.saldo_total, estado.fecha_consulta, archivo
        )
        try:
            resultado = whatsapp.enviar_documento_plantilla(
                telefono_e164(cliente.telefono), pdf_bytes, archivo, plantilla
            )
            envio = EnvioEstadoCuenta(
                cliente_id=cliente.id,
                fecha=datetime.now(HORA_COLOMBIA),
                saldo_enviado=estado.saldo_total,
                whatsapp_message_id=resultado.message_id,
                estado_entrega=resultado.estado_entrega,
            )
            session.add(envio)
            session.commit()
            session.refresh(envio)
            detalles.append(_envio_a_salida(envio, cliente))
        except ErrorWhatsApp:
            fallidos += 1

    return ResultadoEnvioMasivo(
        fecha_envio=ahora,
        enviados=len(detalles),
        omitidos_al_dia=omitidos_al_dia,
        fallidos=fallidos,
        detalles=detalles,
    )


def _en_utc(fecha: datetime) -> datetime:
    """Para ordenar: una fecha sin zona horaria (SQLite en las pruebas) se toma como UTC."""
    return fecha if fecha.tzinfo else fecha.replace(tzinfo=UTC)


def _compra(deuda: Deuda) -> CompraEstadoCuenta:
    pedido = deuda.pedido
    return CompraEstadoCuenta(
        deuda_id=deuda.id,
        pedido_id=pedido.id,
        pedido_consecutivo=pedido.consecutivo,
        fecha_compra=pedido.creado_en,
        productos=_lineas(pedido),
        valor_total=deuda.valor_total,
        costo_envio=deuda.costo_envio,
        valor_compra=valor_compra(deuda.valor_total, deuda.costo_envio),
        cuota_inicial=deuda.cuota_inicial,
        abonos=[],
        saldo=deuda.saldo,
        estado=deuda.estado,  # type: ignore[arg-type]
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
        productos=_lineas(pedido),
    )


def _lineas(pedido: Pedido) -> list[LineaSalida]:
    return [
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
    ]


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
