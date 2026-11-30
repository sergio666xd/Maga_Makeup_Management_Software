"""Reglas del costo de envío (RN02, RN03)."""

from backend.reglas.constantes import MIN_PRODUCTOS_ENVIO_EMPRESA


def envio_a_cargo_del_cliente(unidades: int) -> bool:
    """RN03 (decisión de Sergio, 30 nov 2026): con 2 o más unidades la Dueña asume el envío;
    con menos, el envío se carga al pedido del cliente."""
    return unidades < MIN_PRODUCTOS_ENVIO_EMPRESA


def envio_cargado_al_cliente(costo_envio: int | None, unidades: int) -> int:
    """Lo que el cliente paga de envío: el costo completo o $0 si lo asume la Dueña."""
    if not costo_envio or not envio_a_cargo_del_cliente(unidades):
        return 0
    return costo_envio
