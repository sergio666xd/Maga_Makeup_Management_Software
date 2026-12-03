from backend.reglas.cliente import normalizar_telefono, telefono_valido
from backend.reglas.pedido import (
    LineaPedido,
    agrupar_lineas,
    calcular_total,
    cuota_inicial_valida,
    estado_inicial,
    estado_pago_inicial,
    requiere_cuota_inicial,
)
from backend.reglas.producto import tipo_real_de_imagen, vende_por_debajo_del_costo

A = 900001
B = 900002


def test_hu01_e1_total_es_suma_de_cantidad_por_valor_unitario():
    lineas = [LineaPedido(A, 2, 25_000), LineaPedido(B, 1, 38_000)]

    assert calcular_total(lineas) == 88_000


def test_hu01_e1_producto_repetido_suma_cantidades():
    assert agrupar_lineas([(A, 2), (B, 1), (A, 3)]) == {A: 5, B: 1}


def test_hu01_e1_contado_queda_pendiente_de_pago_y_credito_sin_estado_de_pago():
    assert estado_pago_inicial("contado") == "pendiente_de_pago"
    assert estado_pago_inicial("credito") is None


def test_rn01_credito_desde_100000_inclusive_requiere_cuota():
    assert requiere_cuota_inicial("credito", 100_000)
    assert not requiere_cuota_inicial("credito", 99_999)
    assert not requiere_cuota_inicial("contado", 500_000)


def test_hu03_e1_total_es_suma_de_cantidad_por_valor_unitario():
    lineas = [LineaPedido(A, 1, 62_000), LineaPedido(B, 2, 18_000)]

    assert calcular_total(lineas) == 98_000


def test_hu03_e2_total_se_recalcula_al_cambiar_el_pedido():
    lineas = [LineaPedido(A, 1, 62_000), LineaPedido(B, 2, 18_000)]

    con_mas_cantidad = [LineaPedido(A, 1, 62_000), LineaPedido(B, 3, 18_000)]
    sin_un_producto = [LineaPedido(A, 1, 62_000)]

    assert calcular_total(lineas) == 98_000
    assert calcular_total(con_mas_cantidad) == 116_000
    assert calcular_total(sin_un_producto) == 62_000


def test_hu03_e3_credito_desde_100000_requiere_cuota():
    assert requiere_cuota_inicial("credito", 100_000)  # exactamente $100.000 (inclusive)
    assert requiere_cuota_inicial("credito", 116_000)
    # Sin cuota fijada queda por fijar; con la cuota fijada al registrar, esperando su pago.
    assert estado_inicial("credito", 100_000) == "cuota_inicial_por_fijar"
    assert estado_inicial("credito", 100_000, cuota_inicial=30_000) == "esperando_cuota_inicial"


def test_hu03_e4_contado_o_credito_menor_a_100000_no_requiere_cuota():
    assert not requiere_cuota_inicial("contado", 500_000)
    assert not requiere_cuota_inicial("credito", 99_999)
    assert estado_inicial("contado", 500_000) == "registrado"
    assert estado_inicial("credito", 99_999) == "registrado"


def test_rn01_cuota_inicial_entre_10000_y_100000():
    assert cuota_inicial_valida(10_000)
    assert cuota_inicial_valida(100_000)
    assert not cuota_inicial_valida(9_999)
    assert not cuota_inicial_valida(100_001)


def test_hu01_e4_telefono_se_normaliza_y_valida():
    assert normalizar_telefono("+57 300 555-0112") == "3005550112"
    assert telefono_valido("3005550112")
    assert not telefono_valido("6045550112")  # fijo
    assert not telefono_valido("300555011")  # 9 dígitos


def test_hu01_e5_aviso_cuando_se_vende_por_debajo_del_costo():
    assert vende_por_debajo_del_costo(precio_compra=20_000, valor_venta=18_000)
    assert not vende_por_debajo_del_costo(precio_compra=20_000, valor_venta=20_000)


def test_hu01_e5_reconoce_tipos_de_imagen():
    assert tipo_real_de_imagen(b"\xff\xd8\xff\xe0rest") == "image/jpeg"
    assert tipo_real_de_imagen(b"\x89PNG\r\n\x1a\nrest") == "image/png"
    assert tipo_real_de_imagen(b"RIFF\x00\x00\x00\x00WEBPrest") == "image/webp"
    assert tipo_real_de_imagen(b"GIF89a") is None
