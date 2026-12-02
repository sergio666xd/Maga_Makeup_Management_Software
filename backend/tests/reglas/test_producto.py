"""Reglas de los proveedores del producto (sección Inventario; no es HU del backlog)."""

import uuid

from backend.reglas.producto import (
    PROVEEDOR_REPETIDO,
    SIN_PROVEEDORES,
    VARIOS_SIN_PROVEEDOR,
    error_en_proveedores,
    precio_compra_de_referencia,
    vende_por_debajo_del_costo,
)


def test_inventario_e3_precio_de_referencia_es_el_mas_alto_de_los_proveedores() -> None:
    assert precio_compra_de_referencia([12_000, 15_000, 11_000]) == 15_000
    assert precio_compra_de_referencia([9_000]) == 9_000


def test_inventario_e3_aviso_de_venta_bajo_costo_usa_el_precio_mas_alto() -> None:
    referencia = precio_compra_de_referencia([12_000, 15_000])

    assert vende_por_debajo_del_costo(referencia, 14_000)
    assert not vende_por_debajo_del_costo(referencia, 15_000)


def test_inventario_e3_proveedores_validos() -> None:
    uno, otro = uuid.uuid4(), uuid.uuid4()

    assert error_en_proveedores([uno]) is None
    assert error_en_proveedores([uno, otro, None]) is None
    assert error_en_proveedores([None]) is None


def test_inventario_e3_al_menos_un_precio() -> None:
    assert error_en_proveedores([]) == SIN_PROVEEDORES


def test_inventario_e3_sin_proveedores_repetidos_y_un_solo_precio_sin_proveedor() -> None:
    uno = uuid.uuid4()

    assert error_en_proveedores([uno, uno]) == PROVEEDOR_REPETIDO
    assert error_en_proveedores([None, uno, None]) == VARIOS_SIN_PROVEEDOR
