"""Reglas de pagos de pedidos (HU09, RN04)."""

from backend.reglas.constantes import MEDIOS_PAGO


def medio_pago_valido(medio: str) -> bool:
    """RN04: admite efectivo, transferencia_bancolombia o transferencia_nequi."""
    return medio in MEDIOS_PAGO


def es_transferencia(medio: str) -> bool:
    """Indica si el medio de pago corresponde a una transferencia bancaria."""
    return medio in ("transferencia_bancolombia", "transferencia_nequi")


def comprobante_valido(medio: str, comprobante: str | None) -> bool:
    """RN04: si el pago es por transferencia, el número de comprobante es obligatorio."""
    if not es_transferencia(medio):
        return True
    return comprobante is not None and comprobante.strip() != ""


def puede_registrar_pago_contado(modalidad_pago: str, estado_pago: str | None) -> bool:
    """HU09: solo un pedido de contado en 'pendiente_de_pago' puede registrarse como pagado."""
    return modalidad_pago == "contado" and estado_pago == "pendiente_de_pago"
