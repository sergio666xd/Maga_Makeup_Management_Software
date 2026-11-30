"""Teléfono del cliente: obligatorio, único y su identificador (HU01)."""

import re

TELEFONO_PATRON = re.compile(r"^3[0-9]{9}$")


def normalizar_telefono(telefono: str) -> str:
    """Quita espacios, puntos, guiones, paréntesis y el prefijo +57 ("+57 300 555 0112")."""
    digitos = re.sub(r"[\s.\-()]", "", telefono)
    if digitos.startswith("+57"):
        digitos = digitos[3:]
    return digitos


def telefono_valido(telefono: str) -> bool:
    """Celular colombiano de 10 dígitos que empieza por 3."""
    return bool(TELEFONO_PATRON.fullmatch(telefono))
