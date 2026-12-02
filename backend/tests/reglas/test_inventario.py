"""Pruebas unitarias de las reglas de inventario (HU02)."""

import uuid

from backend.reglas.inventario import (
    EXISTENCIA_IGUAL,
    EXISTENCIA_NEGATIVA,
    MOTIVO_INVALIDO,
    NOTA_OBLIGATORIA,
    DisponibilidadLinea,
    ItemInventario,
    error_en_ajuste,
    esta_agotado,
    esta_disponible,
    unidades_faltantes,
    verificar_inventario,
    verificar_linea,
)


def test_hu02_e1_no_faltan_unidades_si_la_existencia_alcanza_o_sobra() -> None:
    assert unidades_faltantes(cantidad=3, existencia=3) == 0
    assert unidades_faltantes(cantidad=3, existencia=10) == 0


def test_hu02_e2_faltan_unidades_si_la_existencia_no_alcanza_o_es_0() -> None:
    assert unidades_faltantes(cantidad=5, existencia=2) == 3
    assert unidades_faltantes(cantidad=4, existencia=0) == 4
    assert unidades_faltantes(cantidad=2, existencia=-3) == 2


def test_hu02_e1_e2_disponible_solo_si_la_existencia_cubre_la_cantidad() -> None:
    assert esta_disponible(cantidad=2, existencia=2) is True
    assert esta_disponible(cantidad=2, existencia=5) is True
    assert esta_disponible(cantidad=3, existencia=2) is False
    assert esta_disponible(cantidad=1, existencia=0) is False


def test_hu02_e1_linea_con_existencia_suficiente_queda_disponible() -> None:
    producto_id = uuid.uuid4()
    resultado = verificar_linea(producto_id=producto_id, cantidad=2, existencia=5)

    assert resultado == DisponibilidadLinea(
        producto_id=producto_id,
        cantidad=2,
        existencia=5,
        disponible=True,
        faltantes=0,
    )


def test_hu02_e2_linea_insuficiente_o_agotada_muestra_existencia_y_faltantes() -> None:
    prod_parcial = uuid.uuid4()
    prod_agotado = uuid.uuid4()

    parcial = verificar_linea(producto_id=prod_parcial, cantidad=5, existencia=2)
    agotado = verificar_linea(producto_id=prod_agotado, cantidad=3, existencia=0)

    assert parcial == DisponibilidadLinea(
        producto_id=prod_parcial,
        cantidad=5,
        existencia=2,
        disponible=False,
        faltantes=3,
    )
    assert agotado == DisponibilidadLinea(
        producto_id=prod_agotado,
        cantidad=3,
        existencia=0,
        disponible=False,
        faltantes=3,
    )


def test_hu02_e1_pedido_sin_faltantes_no_requiere_compra() -> None:
    p1 = uuid.uuid4()
    p2 = uuid.uuid4()

    requiere_compra, detalle = verificar_inventario(
        [
            ItemInventario(producto_id=p1, cantidad=2, existencia=2),
            ItemInventario(producto_id=p2, cantidad=1, existencia=4),
        ]
    )

    assert requiere_compra is False
    assert len(detalle) == 2
    assert all(linea.disponible and linea.faltantes == 0 for linea in detalle)


def test_hu02_e2_pedido_con_un_faltante_requiere_compra() -> None:
    p_ok = uuid.uuid4()
    p_bajo = uuid.uuid4()
    p_cero = uuid.uuid4()

    requiere_compra, detalle = verificar_inventario(
        [
            ItemInventario(producto_id=p_ok, cantidad=1, existencia=3),
            ItemInventario(producto_id=p_bajo, cantidad=4, existencia=1),
            ItemInventario(producto_id=p_cero, cantidad=2, existencia=0),
        ]
    )

    assert requiere_compra is True
    assert detalle == [
        DisponibilidadLinea(
            producto_id=p_ok,
            cantidad=1,
            existencia=3,
            disponible=True,
            faltantes=0,
        ),
        DisponibilidadLinea(
            producto_id=p_bajo,
            cantidad=4,
            existencia=1,
            disponible=False,
            faltantes=3,
        ),
        DisponibilidadLinea(
            producto_id=p_cero,
            cantidad=2,
            existencia=0,
            disponible=False,
            faltantes=2,
        ),
    ]


def test_hu02_pedido_sin_productos_no_requiere_compra() -> None:
    requiere_compra, detalle = verificar_inventario([])

    assert requiere_compra is False
    assert detalle == []


def test_hu02_e3_producto_con_existencia_0_esta_agotado() -> None:
    assert esta_agotado(0) is True
    assert esta_agotado(-1) is True
    assert esta_agotado(1) is False


# --- Ajustes manuales de existencia (sección Inventario; no es HU del backlog) -------------


def test_inventario_e5_ajuste_valido() -> None:

    assert error_en_ajuste(10, 8, "conteo", None) is None
    assert error_en_ajuste(3, 0, "danado", "Se rompieron") is None
    assert error_en_ajuste(0, 5, "otro", "Devolución de un cliente") is None


def test_inventario_e5_ajuste_debe_cambiar_la_existencia() -> None:

    assert error_en_ajuste(10, 10, "conteo", None) == ("existencia", EXISTENCIA_IGUAL)


def test_inventario_e5_ajuste_no_deja_existencia_negativa() -> None:

    assert error_en_ajuste(10, -1, "conteo", None) == ("existencia", EXISTENCIA_NEGATIVA)


def test_inventario_e5_ajuste_exige_motivo_valido_y_nota_si_es_otro() -> None:

    assert error_en_ajuste(10, 8, "robo", None) == ("motivo", MOTIVO_INVALIDO)
    assert error_en_ajuste(10, 8, "otro", "  ") == ("nota", NOTA_OBLIGATORIA)
