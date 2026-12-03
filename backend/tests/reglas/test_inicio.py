"""Reglas del Inicio por rol: qué pide atención en el panel de la Dueña y del Contador."""

from datetime import UTC, datetime, timedelta

from backend.reglas.inicio import (
    contado_sin_pagar,
    cuota_inicial_por_fijar,
    deuda_antigua,
    dias_desde,
    esperando_cuota_inicial,
    necesita_compra,
    pedido_en_curso,
)

AHORA = datetime(2026, 12, 2, 15, 0, tzinfo=UTC)


def test_inicio_pedido_en_curso_hasta_entregar_o_cerrar() -> None:
    assert pedido_en_curso("registrado")
    assert pedido_en_curso("despachado")
    assert not pedido_en_curso("entregado")
    assert not pedido_en_curso("cerrado")


def test_inicio_duena_ve_pedidos_esperando_cuota_inicial() -> None:
    assert esperando_cuota_inicial("esperando_cuota_inicial")
    assert not esperando_cuota_inicial("cuota_inicial_por_fijar")
    assert not esperando_cuota_inicial("cuota_inicial_abonada")


def test_inicio_duena_ve_pedidos_con_cuota_inicial_por_fijar() -> None:
    assert cuota_inicial_por_fijar("cuota_inicial_por_fijar")
    assert not cuota_inicial_por_fijar("esperando_cuota_inicial")


def test_inicio_duena_ve_contado_sin_pagar_solo_si_sigue_en_curso() -> None:
    assert contado_sin_pagar("contado", "pendiente_de_pago", "registrado")
    assert not contado_sin_pagar("contado", "pagado", "registrado")
    assert not contado_sin_pagar("contado", "pendiente_de_pago", "cerrado")
    assert not contado_sin_pagar("credito", None, "registrado")


def test_inicio_duena_ve_pedidos_con_faltantes_en_curso() -> None:
    assert necesita_compra(True, "registrado")
    assert not necesita_compra(False, "registrado")
    assert not necesita_compra(True, "entregado")


def test_inicio_contador_ve_deudas_de_mas_de_30_dias() -> None:
    assert not deuda_antigua(AHORA - timedelta(days=30), AHORA)
    assert deuda_antigua(AHORA - timedelta(days=31), AHORA)


def test_inicio_dias_desde_acepta_fechas_sin_zona_y_no_da_negativos() -> None:
    sin_zona = (AHORA - timedelta(days=3)).replace(tzinfo=None)
    assert dias_desde(sin_zona, AHORA) == 3
    assert dias_desde(AHORA + timedelta(days=1), AHORA) == 0
