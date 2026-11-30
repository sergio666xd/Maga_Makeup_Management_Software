"""Salidas de cartera (HU10). Dinero en pesos enteros."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from backend.schemas.pedidos import ClienteResumen, LineaSalida

EstadoDeuda = Literal["abierta", "cerrada"]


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
