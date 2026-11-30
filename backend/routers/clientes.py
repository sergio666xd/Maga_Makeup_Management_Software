"""Clientes (HU01). Los tres roles tienen acceso (docs/arquitectura.md, Permisos)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.auth import current_user
from backend.db import get_session
from backend.schemas.clientes import ClienteNuevo, ClienteSalida, validar_telefono
from backend.servicios import clientes as servicio
from backend.servicios.errores import ErrorCampo, NoEncontrado

router = APIRouter(prefix="/clientes", tags=["clientes"], dependencies=[Depends(current_user)])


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
    return ClienteSalida.model_validate(cliente)


@router.post("", response_model=ClienteSalida, status_code=status.HTTP_201_CREATED)
def registrar_cliente(
    datos: ClienteNuevo, session: Annotated[Session, Depends(get_session)]
) -> ClienteSalida:
    """Registra un cliente nuevo (E3, E4). 409 si el teléfono ya existe."""
    return ClienteSalida.model_validate(servicio.crear_cliente(session, datos))
