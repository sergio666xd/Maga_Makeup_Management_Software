"""HU11 · Formatos del PDF del estado de cuenta: iguales a los de src/lib/formato.ts."""

from datetime import UTC, datetime, timedelta, timezone

import pytest

from backend.servicios.estado_cuenta_pdf import (
    formatear_fecha,
    formatear_fecha_hora,
    formatear_pesos,
    formatear_telefono,
)

COT = timezone(timedelta(hours=-5))


@pytest.mark.parametrize(
    ("valor", "texto"),
    [
        (0, "$ 0"),
        (900, "$ 900"),
        (25_000, "$ 25.000"),
        (1_234_567, "$ 1.234.567"),
        (-30_000, "-$ 30.000"),
    ],
)
def test_hu11_pesos_sin_decimales_y_con_punto_de_miles(valor, texto):
    assert formatear_pesos(valor) == texto


def test_hu11_telefono_en_grupos_3_3_4():
    assert formatear_telefono("3005550112") == "300 555 0112"
    assert formatear_telefono("12345") == "12345"


def test_hu11_fecha_en_espanol():
    assert formatear_fecha(datetime(2026, 12, 1, 8, 0, tzinfo=COT)) == "1 de diciembre de 2026"


@pytest.mark.parametrize(
    ("hora", "minuto", "texto"),
    [(0, 5, "12:05 a. m."), (9, 45, "9:45 a. m."), (12, 0, "12:00 p. m."), (21, 7, "9:07 p. m.")],
)
def test_hu11_fecha_y_hora_de_consulta(hora, minuto, texto):
    fecha = datetime(2026, 11, 27, hora, minuto, tzinfo=COT)
    assert formatear_fecha_hora(fecha) == f"27 de noviembre de 2026, {texto}"


def test_hu11_fechas_de_la_base_de_datos_en_utc_se_muestran_en_hora_de_colombia():
    # 25 nov 2:00 a. m. UTC = 24 nov 9:00 p. m. en Colombia.
    fecha = datetime(2026, 11, 25, 2, 0, tzinfo=UTC)
    assert formatear_fecha(fecha) == "24 de noviembre de 2026"
    assert formatear_fecha_hora(fecha) == "24 de noviembre de 2026, 9:00 p. m."
    assert formatear_fecha(datetime(2026, 11, 25, 2, 0)) == "24 de noviembre de 2026"
