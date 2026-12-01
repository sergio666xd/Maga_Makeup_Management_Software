"""Reglas de cartera: cuándo nace una deuda, con qué saldo y cómo se lee el estado de cuenta
(HU10, HU11, RN01, RN07).

Momentos (docs/CONTEXTO.md, "Cuándo nace la deuda"):
- Contado, cualquier valor: nunca.
- Crédito con total < $100.000: cuando el pedido pasa a Entregado.
- Crédito con total ≥ $100.000: cuando se paga completa la cuota inicial (Cuota Inicial Abonada).
"""

from collections.abc import Iterable

from backend.reglas.pedido import requiere_cuota_inicial

ESTADO_ENTREGADO = "entregado"
ESTADO_CUOTA_INICIAL_ABONADA = "cuota_inicial_abonada"

# Situación del estado de cuenta de un cliente (HU11).
SIN_MOVIMIENTOS = "sin_movimientos"  # E4: nunca ha tenido deudas
AL_DIA = "al_dia"  # E3: tuvo deudas y todas quedaron en $0
CON_SALDO = "con_saldo"  # E1: debe algo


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


def valor_compra(valor_total: int, costo_envio: int = 0) -> int:
    """Lo que se le cobró al cliente por una compra a crédito: productos más el envío que le
    tocó pagar (RN03). Es el cargo con el que aparece la compra en el estado de cuenta (HU11)."""
    return valor_total + costo_envio


def situacion_estado_cuenta(cantidad_deudas: int, saldo_total: int) -> str:
    """Cómo está el cliente según su estado de cuenta (HU11, E1, E3, E4)."""
    if cantidad_deudas == 0:
        return SIN_MOVIMIENTOS
    if saldo_total == 0:
        return AL_DIA
    return CON_SALDO
