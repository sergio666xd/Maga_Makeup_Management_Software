"""Reglas del pedido: total (HU01, HU03), estado inicial y cuota inicial (RN01, HU04)."""

from collections.abc import Iterable
from dataclasses import dataclass

from backend.reglas.constantes import CUOTA_INICIAL_MAX, CUOTA_INICIAL_MIN, UMBRAL_CUOTA_INICIAL

ESTADO_REGISTRADO = "registrado"
ESTADO_CUOTA_POR_FIJAR = "cuota_inicial_por_fijar"  # crédito ≥ $100.000 sin valor de cuota
ESTADO_ESPERANDO_CUOTA = "esperando_cuota_inicial"  # cuota fijada, falta su pago


@dataclass(frozen=True)
class LineaPedido:
    producto_id: int
    cantidad: int
    valor_unitario: int


def agrupar_lineas(
    lineas: Iterable[tuple[int, int]],
) -> dict[int, int]:
    """Suma las cantidades de un mismo producto pedido más de una vez, en el orden de llegada."""
    agrupadas: dict[int, int] = {}
    for producto_id, cantidad in lineas:
        agrupadas[producto_id] = agrupadas.get(producto_id, 0) + cantidad
    return agrupadas


def calcular_total(lineas: Iterable[LineaPedido]) -> int:
    """Total del pedido = Σ cantidad × valor unitario, en pesos enteros."""
    return sum(linea.cantidad * linea.valor_unitario for linea in lineas)


def requiere_cuota_inicial(modalidad_pago: str, total: int) -> bool:
    """RN01: un pedido a crédito desde $100.000 (inclusive) exige cuota inicial."""
    return modalidad_pago == "credito" and total >= UMBRAL_CUOTA_INICIAL


def estado_inicial(modalidad_pago: str, total: int, cuota_inicial: int | None = None) -> str:
    """Estado con el que nace un pedido (HU01, HU03, HU04).

    Un pedido a crédito desde $100.000 requiere cuota inicial (RN01). Si se guarda sin fijarla
    queda en Cuota inicial por fijar; si ya trae la cuota, queda Esperando cuota inicial (su
    pago). La Dueña puede fijar la cuota al registrar el pedido o después (HU04, decisión del
    3 dic 2026). Los demás pedidos quedan Registrado.
    """
    if requiere_cuota_inicial(modalidad_pago, total):
        if cuota_inicial is None:
            return ESTADO_CUOTA_POR_FIJAR
        return ESTADO_ESPERANDO_CUOTA
    return ESTADO_REGISTRADO


def cuota_inicial_valida(cuota: int) -> bool:
    """RN01: la cuota inicial va de $10.000 a $100.000, ambos incluidos."""
    return CUOTA_INICIAL_MIN <= cuota <= CUOTA_INICIAL_MAX


def estado_pago_inicial(modalidad_pago: str) -> str | None:
    """Un pedido de contado queda pendiente de pago hasta que la Dueña lo confirma (HU09)."""
    return "pendiente_de_pago" if modalidad_pago == "contado" else None
