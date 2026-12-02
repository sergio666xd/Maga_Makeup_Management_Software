"""Plantillas de WhatsApp Cloud API y formateo E.164 (ADR 0002, HU12)."""

from datetime import datetime
from typing import Any

from backend.servicios.estado_cuenta_pdf import formatear_fecha, formatear_pesos

IDIOMA_PLANTILLA = "es_CO"
PLANTILLA_ESTADO_QUINCENAL = "estado_cuenta_quincenal"
PLANTILLA_ESTADO_ACTUALIZADO = "estado_cuenta_actualizado"


def telefono_e164(telefono_colombia: str) -> str:
    """Convierte un celular colombiano de 10 dígitos ('3005550112') a E.164 ('573005550112')."""
    digitos = "".join(c for c in telefono_colombia if c.isdigit())
    if digitos.startswith("57") and len(digitos) == 12:
        return digitos
    return f"57{digitos}"


def plantilla_estado_cuenta_quincenal(
    nombre_cliente: str,
    saldo_total: int,
    fecha_corte: datetime,
    nombre_pdf: str,
) -> dict[str, Any]:
    """Plantilla `estado_cuenta_quincenal`: PDF en encabezado; nombre, saldo y fecha en cuerpo."""
    return {
        "name": PLANTILLA_ESTADO_QUINCENAL,
        "language": {"code": IDIOMA_PLANTILLA},
        "components": [
            {
                "type": "header",
                "parameters": [{"type": "document", "document": {"filename": nombre_pdf}}],
            },
            {
                "type": "body",
                "parameters": [
                    {"type": "text", "text": nombre_cliente},
                    {"type": "text", "text": formatear_pesos(saldo_total)},
                    {"type": "text", "text": formatear_fecha(fecha_corte)},
                ],
            },
        ],
    }


def plantilla_estado_cuenta_actualizado(
    nombre_cliente: str,
    saldo_total: int,
    nombre_pdf: str,
) -> dict[str, Any]:
    """Plantilla `estado_cuenta_actualizado`: PDF en encabezado; nombre y saldo en cuerpo."""
    return {
        "name": PLANTILLA_ESTADO_ACTUALIZADO,
        "language": {"code": IDIOMA_PLANTILLA},
        "components": [
            {
                "type": "header",
                "parameters": [{"type": "document", "document": {"filename": nombre_pdf}}],
            },
            {
                "type": "body",
                "parameters": [
                    {"type": "text", "text": nombre_cliente},
                    {"type": "text", "text": formatear_pesos(saldo_total)},
                ],
            },
        ],
    }
    
