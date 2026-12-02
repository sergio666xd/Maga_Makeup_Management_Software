"""Salida de GET /api/inicio: lo que necesita el Inicio de cada rol. Dinero en pesos enteros."""

import uuid
from datetime import datetime

from pydantic import BaseModel

from backend.schemas.pedidos import ClienteResumen


class ProductoAgotado(BaseModel):
    id: uuid.UUID
    nombre: str
    marca: str


class ClienteConSaldo(BaseModel):
    cliente: ClienteResumen
    saldo: int
    deudas: int


class DeudaAntigua(BaseModel):
    id: uuid.UUID
    cliente: ClienteResumen
    pedido_consecutivo: int
    saldo: int
    creada_en: datetime
    dias: int


class Inicio(BaseModel):
    """Indicadores comunes y las listas cortas que cada rol ve primero (docs/diseno.md)."""

    # Indicadores, iguales para los tres roles.
    cartera_por_cobrar: int
    clientes_con_saldo: int
    pedidos_en_curso: int
    productos_agotados: int
    # Dueña: pedidos que esperan algo de ella.
    esperando_cuota_inicial: int
    contado_sin_pagar: int
    requieren_compra: int
    agotados: list[ProductoAgotado]
    # Contador: cartera.
    mayor_saldo: list[ClienteConSaldo]
    deudas_antiguas: int
    deudas_antiguas_lista: list[DeudaAntigua]
