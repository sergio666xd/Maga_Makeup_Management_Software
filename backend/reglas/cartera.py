"""Reglas de cartera: cuándo nace una deuda y con qué saldo (HU10, RN01, RN07).

Momentos (docs/CONTEXTO.md, "Cuándo nace la deuda"):
- Contado, cualquier valor: nunca.
- Crédito con total < $100.000: cuando el pedido pasa a Entregado.
- Crédito con total ≥ $100.000: cuando se paga completa la cuota inicial (Cuota Inicial Abonada).
"""

from collections.abc import Iterable

from backend.reglas.pedido import requiere_cuota_inicial

ESTADO_ENTREGADO = "entregado"
ESTADO_CUOTA_INICIAL_ABONADA = "cuota_inicial_abonada"


def momento_de_deuda(modalidad_pago: str, total: int) -> str | None:
    """Estado del pedido en el que nace su deuda, o None si nunca la genera (contado)."""
    if modalidad_pago != "credito":
        return None
    if requiere_cuota_inicial(modalidad_pago, total):
        return ESTADO_CUOTA_INICIAL_ABONADA
    return ESTADO_ENTREGADO


def genera_deuda(modalidad_pago: str, total: int, estado_nuevo: str) -> bool:
    """True si al pasar a `estado_nuevo` el pedido debe generar su deuda."""
    momento = momento_de_deuda(modalidad_pago, total)
    return momento is not None and momento == estado_nuevo


def saldo_inicial(total: int, cuota_inicial: int = 0, envio_cargado: int = 0) -> int:
    """Saldo con el que nace la deuda: total + envío cargado − cuota inicial (E2)."""
    return total + envio_cargado - cuota_inicial


def saldo_cliente(saldos_abiertos: Iterable[int]) -> int:
    """Saldo total del cliente: suma de los saldos de sus deudas abiertas (E5, RN07)."""
    return sum(saldos_abiertos)
