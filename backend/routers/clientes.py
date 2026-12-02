"""Clientes (HU01, HU11, HU12). Los tres roles tienen acceso (docs/arquitectura.md, Permisos)."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.auth import current_user
from backend.db import get_session
from backend.modelos import Cliente
from backend.schemas.clientes import ClienteNuevo, ClienteSalida, validar_telefono
from backend.schemas.pedidos import ClienteResumen
from backend.servicios import cartera as servicio_cartera
from backend.servicios import clientes as servicio
from backend.servicios.errores import ErrorCampo, NoEncontrado

router = APIRouter(prefix="/clientes", tags=["clientes"], dependencies=[Depends(current_user)])

MIN_BUSQUEDA = 2
BUSQUEDA_CORTA = "Escribe al menos 2 letras o números."


def _a_salida(session: Session, cliente: Cliente) -> ClienteSalida:
    salida = ClienteSalida.model_validate(cliente)
    salida.ultimo_envio_estado_cuenta = servicio_cartera.ultimo_envio_cliente(session, cliente.id)
    return salida


@router.get("", response_model=ClienteSalida)
def buscar_cliente(
    session: Annotated[Session, Depends(get_session)],
    telefono: Annotated[str, Query()] = "",
) -> ClienteSalida:
    """Busca un cliente por su teléfono (E3). 404 si no existe."""
    try:
        telefono = validar_telefono(telefono)
    except ValueError as causa:  # PydanticCustomError hereda de ValueError
        raise ErrorCampo("telefono", str(causa)) from causa
    cliente = servicio.buscar_por_telefono(session, telefono)
    if cliente is None:
        raise NoEncontrado(servicio.CLIENTE_NO_EXISTE)
    return _a_salida(session, cliente)


@router.get("/buscar", response_model=list[ClienteResumen])
def buscar_clientes(
    session: Annotated[Session, Depends(get_session)],
    q: Annotated[str, Query()] = "",
) -> list[ClienteResumen]:
    """Clientes por nombre o por el comienzo del teléfono, máximo 20 (HU11)."""
    texto = q.strip()
    if len(texto) < MIN_BUSQUEDA:
        raise ErrorCampo("q", BUSQUEDA_CORTA)
    return [
        ClienteResumen(id=c.id, nombre=c.nombre, telefono=c.telefono)
        for c in servicio.buscar(session, texto)
    ]


@router.get("/{cliente_id}", response_model=ClienteSalida)
def obtener_cliente(
    cliente_id: uuid.UUID, session: Annotated[Session, Depends(get_session)]
) -> ClienteSalida:
    """Consulta un cliente por ID incluyendo la fecha del último estado de cuenta enviado."""
    cliente = session.get(Cliente, cliente_id)
    if cliente is None:
        raise NoEncontrado(servicio.CLIENTE_NO_EXISTE)
    return _a_salida(session, cliente)


@router.post("", response_model=ClienteSalida, status_code=status.HTTP_201_CREATED)
def registrar_cliente(
    datos: ClienteNuevo, session: Annotated[Session, Depends(get_session)]
) -> ClienteSalida:
    """Registra un cliente nuevo (E3, E4). 409 si el teléfono ya existe."""
    return _a_salida(session, servicio.crear_cliente(session, datos))
