"""Ayudas para que los errores 422 lleguen en español y con el campo exacto (CLAUDE.md, Errores)."""

from typing import Any

from pydantic_core import PydanticCustomError


def error(campo: str, mensaje: str) -> PydanticCustomError:
    return PydanticCustomError(campo, mensaje)


def texto_obligatorio(valor: Any, campo: str, mensaje: str) -> str:
    """Quita espacios; vacío o ausente → error con el mensaje dado."""
    if valor is None or (isinstance(valor, str) and not valor.strip()):
        raise error(campo, mensaje)
    if not isinstance(valor, str):
        raise error(campo, mensaje)
    return valor.strip()


def texto_opcional(valor: Any) -> str | None:
    if valor is None:
        return None
    texto = str(valor).strip()
    return texto or None


def entero_obligatorio(valor: Any, campo: str, mensaje_falta: str, mensaje_invalido: str) -> int:
    """Acepta enteros (o texto con solo dígitos); vacío → mensaje_falta, otro valor → inválido."""
    if valor is None or valor == "":
        raise error(campo, mensaje_falta)
    if isinstance(valor, bool):
        raise error(campo, mensaje_invalido)
    if isinstance(valor, int):
        return valor
    if isinstance(valor, float) and valor.is_integer():
        return int(valor)
    if isinstance(valor, str) and valor.strip().lstrip("-").isdigit():
        return int(valor.strip())
    raise error(campo, mensaje_invalido)
