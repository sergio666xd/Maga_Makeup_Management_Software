"""Reglas del pedido: total (HU01, HU03), estado inicial y cuota inicial (RN01)."""

import uuid
from collections.abc import Iterable
from dataclasses import dataclass

from backend.reglas.constantes import CUOTA_INICIAL_MAX, CUOTA_INICIAL_MIN, UMBRAL_CUOTA_INICIAL


@dataclass(frozen=True)
class LineaPedido:
    producto_id: uuid.UUID
    cantidad: int
    valor_unitario: int


def agrupar_lineas(
    lineas: Iterable[tuple[uuid.UUID, int]],
) -> dict[uuid.UUID, int]:
    """Suma las cantidades de un mismo producto pedido más de una vez, en el orden de llegada."""
    agrupadas: dict[uuid.UUID, int] = {}
    for producto_id, cantidad in lineas:
        agrupadas[producto_id] = agrupadas.get(producto_id, 0) + cantidad
    return agrupadas


def calcular_total(lineas: Iterable[LineaPedido]) -> int:
    """Total del pedido = Σ cantidad × valor unitario, en pesos enteros."""
    return sum(linea.cantidad * linea.valor_unitario for linea in lineas)


def requiere_cuota_inicial(modalidad_pago: str, total: int) -> bool:
    """RN01: un pedido a crédito desde $100.000 (inclusive) exige cuota inicial."""
    return modalidad_pago == "credito" and total >= UMBRAL_CUOTA_INICIAL


def estado_inicial(modalidad_pago: str, total: int) -> str:
    """Estado con el que nace un pedido (HU01, HU03).

    Un pedido a crédito desde $100.000 queda esperando la cuota inicial (RN01); el valor y el
    pago de la cuota los registra HU04. Los demás pedidos quedan Registrado.
    """
    if requiere_cuota_inicial(modalidad_pago, total):
        return "esperando_cuota_inicial"
    return "registrado"


def cuota_inicial_valida(cuota: int) -> bool:
    """RN01: la cuota inicial va de $10.000 a $100.000, ambos incluidos."""
    return CUOTA_INICIAL_MIN <= cuota <= CUOTA_INICIAL_MAX


def estado_pago_inicial(modalidad_pago: str) -> str | None:
    """Un pedido de contado queda pendiente de pago hasta que la Dueña lo confirma (HU09)."""
    return "pendiente_de_pago" if modalidad_pago == "contado" else None
