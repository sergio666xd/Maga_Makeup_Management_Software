"""Clientes (HU01): buscar por teléfono y registrar. HU11: buscar por nombre o teléfono."""

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.modelos import Cliente
from backend.reglas.cliente import normalizar_telefono
from backend.schemas.clientes import ClienteNuevo
from backend.servicios.errores import Conflicto

TELEFONO_DUPLICADO = "Ya hay un cliente registrado con ese teléfono."
CLIENTE_NO_EXISTE = "No hay un cliente con ese teléfono."
LIMITE_BUSQUEDA = 20


def buscar_por_telefono(session: Session, telefono: str) -> Cliente | None:
    """`telefono` ya viene normalizado (solo dígitos)."""
    return session.scalar(select(Cliente).where(Cliente.telefono == telefono))


def buscar(session: Session, texto: str) -> list[Cliente]:
    """Clientes cuyo nombre contiene `texto` o cuyo teléfono empieza por esos dígitos (HU11).

    Sin distinguir mayúsculas. Máximo `LIMITE_BUSQUEDA`, ordenados por nombre.
    """
    digitos = normalizar_telefono(texto)
    if digitos.isdigit():
        condicion = Cliente.telefono.startswith(digitos, autoescape=True)
    else:
        condicion = func.lower(Cliente.nombre).contains(texto.lower(), autoescape=True)
    consulta = select(Cliente).where(condicion).order_by(Cliente.nombre).limit(LIMITE_BUSQUEDA)
    return list(session.scalars(consulta))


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
