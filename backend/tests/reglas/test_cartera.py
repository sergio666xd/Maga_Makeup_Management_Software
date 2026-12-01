"""HU10 · Reglas de cartera y de envío: cuándo nace la deuda y con qué saldo.
HU11 · Cómo se lee el estado de cuenta del cliente."""

import pytest

from backend.reglas.cartera import (
    AL_DIA,
    CON_SALDO,
    SIN_MOVIMIENTOS,
    genera_deuda,
    momento_de_deuda,
    saldo_cliente,
    saldo_inicial,
    situacion_estado_cuenta,
    valor_compra,
)
from backend.reglas.envio import envio_a_cargo_del_cliente, envio_cargado_al_cliente


def test_hu10_e1_credito_menor_100000_genera_deuda_al_entregar():
    assert momento_de_deuda("credito", 99_999) == "entregado"
    assert genera_deuda("credito", 99_999, "entregado")
    assert not genera_deuda("credito", 99_999, "despachado")
    assert not genera_deuda("credito", 99_999, "cuota_inicial_abonada")


def test_hu10_e2_credito_desde_100000_genera_deuda_al_pagar_cuota():
    # RN01: el umbral es inclusive.
    assert momento_de_deuda("credito", 100_000) == "cuota_inicial_abonada"
    assert genera_deuda("credito", 100_000, "cuota_inicial_abonada")
    assert not genera_deuda("credito", 150_000, "entregado")


def test_hu10_e2_saldo_es_total_menos_cuota():
    assert saldo_inicial(146_000, cuota_inicial=30_000) == 116_000


def test_hu10_e2_cuota_igual_al_total_deja_saldo_cero():
    assert saldo_inicial(100_000, cuota_inicial=100_000) == 0


@pytest.mark.parametrize("total", [5_000, 99_999, 100_000, 500_000])
def test_hu10_e4_pedido_de_contado_nunca_genera_deuda(total):
    assert momento_de_deuda("contado", total) is None
    for estado in ("entregado", "cuota_inicial_abonada", "cerrado"):
        assert not genera_deuda("contado", total, estado)


def test_hu10_e5_saldo_del_cliente_suma_sus_deudas_abiertas():
    assert saldo_cliente([50_000, 116_000]) == 166_000
    assert saldo_cliente([]) == 0


def test_hu10_envio_con_menos_de_2_unidades_lo_paga_el_cliente():
    assert envio_a_cargo_del_cliente(1)
    assert envio_cargado_al_cliente(8_000, 1) == 8_000
    assert saldo_inicial(60_000, envio_cargado=8_000) == 68_000


def test_hu10_envio_con_2_o_mas_unidades_lo_asume_la_duena():
    assert not envio_a_cargo_del_cliente(2)
    assert envio_cargado_al_cliente(8_000, 2) == 0
    assert envio_cargado_al_cliente(8_000, 5) == 0


def test_hu10_sin_costo_de_envio_no_se_carga_nada():
    assert envio_cargado_al_cliente(None, 1) == 0
    assert envio_cargado_al_cliente(0, 1) == 0


# --- HU11 · Estado de cuenta -----------------------------------------------------------------


def test_hu11_e1_valor_de_la_compra_incluye_el_envio_cargado():
    assert valor_compra(25_000, 8_000) == 33_000
    assert valor_compra(138_000) == 138_000


def test_hu11_e1_cliente_con_saldo():
    assert situacion_estado_cuenta(cantidad_deudas=2, saldo_total=141_000) == CON_SALDO


def test_hu11_e3_cliente_al_dia_cuando_todas_sus_deudas_estan_en_cero():
    assert situacion_estado_cuenta(cantidad_deudas=3, saldo_total=0) == AL_DIA


def test_hu11_e4_cliente_sin_movimientos_cuando_nunca_tuvo_deudas():
    assert situacion_estado_cuenta(cantidad_deudas=0, saldo_total=0) == SIN_MOVIMIENTOS
