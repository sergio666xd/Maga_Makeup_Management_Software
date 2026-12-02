"""Salidas de cartera (HU10, HU11, HU12). Dinero en pesos enteros."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from backend.schemas.pedidos import ClienteResumen, LineaSalida

EstadoDeuda = Literal["abierta", "cerrada"]
SituacionEstadoCuenta = Literal["sin_movimientos", "al_dia", "con_saldo"]
EstadoEntregaWhatsApp = Literal["sent", "delivered", "read", "failed"]


class DeudaSalida(BaseModel):
    """Una deuda con su pedido y productos (E1, E2): saldo = valor_total + envío − cuota."""

    id: uuid.UUID
    pedido_id: uuid.UUID
    pedido_consecutivo: int
    pedido_estado: str
    creada_en: datetime
    valor_total: int
    cuota_inicial: int
    costo_envio: int
    saldo: int
    estado: EstadoDeuda
    productos: list[LineaSalida]


class DeudasCliente(BaseModel):
    """Deudas de un cliente, la más antigua primero, y su saldo total (E3, E5)."""

    cliente: ClienteResumen
    saldo_total: int
    deudas: list[DeudaSalida]


class DeudaEnLista(BaseModel):
    id: uuid.UUID
    cliente: ClienteResumen
    pedido_id: uuid.UUID
    pedido_consecutivo: int
    pedido_estado: str
    creada_en: datetime
    valor_total: int
    saldo: int
    estado: EstadoDeuda


class AbonoSalida(BaseModel):
    """Un abono a una deuda. La tabla llega con HU14; mientras tanto la lista va vacía."""

    id: uuid.UUID
    valor: int
    fecha: datetime
    medio: str


class CompraEstadoCuenta(BaseModel):
    """Una compra a crédito en el estado de cuenta (HU11, E1): su valor, lo pagado y su saldo.

    valor_compra = valor_total + costo_envio; saldo = valor_compra − cuota_inicial − abonos.
    """

    deuda_id: uuid.UUID
    pedido_id: uuid.UUID
    pedido_consecutivo: int
    fecha_compra: datetime
    productos: list[LineaSalida]
    valor_total: int
    costo_envio: int
    valor_compra: int
    cuota_inicial: int
    abonos: list[AbonoSalida]
    saldo: int
    estado: EstadoDeuda


class EstadoCuenta(BaseModel):
    """Estado de cuenta de un cliente (HU11, HU12, RN07): compras por fecha y saldo."""

    cliente: ClienteResumen
    fecha_consulta: datetime
    situacion: SituacionEstadoCuenta
    saldo_total: int
    ultimo_envio: datetime | None = None
    compras: list[CompraEstadoCuenta]


class EnvioEstadoCuentaSalida(BaseModel):
    """Registro de un envío de estado de cuenta en PDF por WhatsApp (HU12)."""

    id: uuid.UUID
    cliente_id: uuid.UUID
    cliente_nombre: str
    cliente_telefono: str
    fecha: datetime
    saldo_enviado: int
    whatsapp_message_id: str | None
    estado_entrega: EstadoEntregaWhatsApp


class ResultadoEnvioMasivo(BaseModel):
    """Resultado del envío quincenal de estados de cuenta por WhatsApp (HU12 E1, E4)."""

    fecha_envio: datetime
    enviados: int
    omitidos_al_dia: int
    fallidos: int
    detalles: list[EnvioEstadoCuentaSalida]
