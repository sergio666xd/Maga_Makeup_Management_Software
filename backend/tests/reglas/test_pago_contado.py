"""Pruebas unitarias de las reglas de pago de contado (HU09, RN04)."""

from backend.reglas.pago import (
    comprobante_valido,
    es_transferencia,
    medio_pago_valido,
    puede_registrar_pago_contado,
)
from backend.reglas.pedido import estado_pago_inicial


def test_pedido_contado_inicia_pendiente_de_pago_e1() -> None:
    assert estado_pago_inicial("contado") == "pendiente_de_pago"
    assert estado_pago_inicial("credito") is None


def test_medios_pago_validos_rn04() -> None:
    assert medio_pago_valido("efectivo") is True
    assert medio_pago_valido("transferencia_bancolombia") is True
    assert medio_pago_valido("transferencia_nequi") is True
    assert medio_pago_valido("tarjeta") is False
    assert medio_pago_valido("") is False


def test_es_transferencia() -> None:
    assert es_transferencia("efectivo") is False
    assert es_transferencia("transferencia_bancolombia") is True
    assert es_transferencia("transferencia_nequi") is True


def test_comprobante_obligatorio_en_transferencia_e3() -> None:
    assert comprobante_valido("efectivo", None) is True
    assert comprobante_valido("efectivo", "") is True

    assert comprobante_valido("transferencia_bancolombia", None) is False
    assert comprobante_valido("transferencia_bancolombia", "   ") is False
    assert comprobante_valido("transferencia_bancolombia", "987654") is True

    assert comprobante_valido("transferencia_nequi", None) is False
    assert comprobante_valido("transferencia_nequi", "") is False
    assert comprobante_valido("transferencia_nequi", "N-12345") is True


def test_puede_registrar_pago_contado_e2() -> None:
    assert puede_registrar_pago_contado("contado", "pendiente_de_pago") is True
    assert puede_registrar_pago_contado("contado", "pagado") is False
    assert puede_registrar_pago_contado("credito", None) is False
