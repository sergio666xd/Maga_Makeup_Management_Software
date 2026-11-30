"""Clientes (HU01): buscar por teléfono y registrar."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.modelos import Cliente
from backend.schemas.clientes import ClienteNuevo
from backend.servicios.errores import Conflicto

TELEFONO_DUPLICADO = "Ya hay un cliente registrado con ese teléfono."
CLIENTE_NO_EXISTE = "No hay un cliente con ese teléfono."


def buscar_por_telefono(session: Session, telefono: str) -> Cliente | None:
    """`telefono` ya viene normalizado (solo dígitos)."""
    return session.scalar(select(Cliente).where(Cliente.telefono == telefono))


def crear_cliente(session: Session, datos: ClienteNuevo) -> Cliente:
    if buscar_por_telefono(session, datos.telefono) is not None:
        raise Conflicto("telefono", TELEFONO_DUPLICADO)
    cliente = Cliente(**datos.model_dump())
    session.add(cliente)
    try:
        session.commit()
    except IntegrityError as causa:  # Dos registros al mismo tiempo con el mismo teléfono.
        session.rollback()
        raise Conflicto("telefono", TELEFONO_DUPLICADO) from causa
    return cliente
