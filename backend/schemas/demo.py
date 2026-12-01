"""Respuestas de los datos de demostración del sprint 1 (backend/servicios/demo.py)."""

from pydantic import BaseModel

from backend.schemas.pedidos import ClienteResumen


class DemoCargada(BaseModel):
    clientes: list[ClienteResumen]
    pedidos: int
    deudas: int
    escenarios: list[str]


class DemoBorrada(BaseModel):
    clientes: int
    pedidos: int
    deudas: int
    productos: int


class EstadoDemo(BaseModel):
    cargada: bool
    clientes: list[ClienteResumen]
