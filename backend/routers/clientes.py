"""Clientes (HU01, HU11 y la sección Clientes). Los tres roles tienen acceso
(docs/arquitectura.md, Permisos)."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.auth import current_user
from backend.db import get_session
from backend.schemas.clientes import (
    ClienteEnLista,
    ClienteNuevo,
    ClienteSalida,
    validar_telefono,
)
from backend.schemas.pedidos import ClienteResumen
from backend.servicios import clientes as servicio
from backend.servicios.errores import ErrorCampo, NoEncontrado

router = APIRouter(prefix="/clientes", tags=["clientes"], dependencies=[Depends(current_user)])

MIN_BUSQUEDA = 2
BUSQUEDA_CORTA = "Escribe al menos 2 letras o números."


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


@router.get("/buscar", response_model=list[ClienteResumen])
def buscar_clientes(
    session: Annotated[Session, Depends(get_session)],
    q: Annotated[str, Query()] = "",
) -> list[ClienteResumen]:
    """Clientes por nombre o por el comienzo del teléfono, máximo 20 (HU11: abrir el estado de
    cuenta de cualquier cliente, tenga o no deudas)."""
    texto = q.strip()
    if len(texto) < MIN_BUSQUEDA:
        raise ErrorCampo("q", BUSQUEDA_CORTA)
    return [
        ClienteResumen(id=c.id, nombre=c.nombre, telefono=c.telefono)
        for c in servicio.buscar(session, texto)
    ]


@router.get("/lista", response_model=list[ClienteEnLista])
def listar_clientes(session: Annotated[Session, Depends(get_session)]) -> list[ClienteEnLista]:
    """Todos los clientes en orden alfabético, con su saldo pendiente (sección Clientes)."""
    return servicio.listar_con_saldo(session)


@router.get("/{cliente_id}", response_model=ClienteSalida)
def ver_cliente(
    cliente_id: uuid.UUID, session: Annotated[Session, Depends(get_session)]
) -> ClienteSalida:
    """Datos de un cliente (sección Clientes). 404 si no existe."""
    return ClienteSalida.model_validate(servicio.obtener(session, cliente_id))


@router.put("/{cliente_id}", response_model=ClienteSalida)
def actualizar_cliente(
    cliente_id: uuid.UUID, datos: ClienteNuevo, session: Annotated[Session, Depends(get_session)]
) -> ClienteSalida:
    """Corrige los datos de un cliente con las validaciones del registro. 409 si el teléfono
    es de otro cliente, 404 si el cliente no existe."""
    return ClienteSalida.model_validate(servicio.actualizar_cliente(session, cliente_id, datos))


@router.post("", response_model=ClienteSalida, status_code=status.HTTP_201_CREATED)
def registrar_cliente(
    datos: ClienteNuevo, session: Annotated[Session, Depends(get_session)]
) -> ClienteSalida:
    """Registra un cliente nuevo (E3, E4). 409 si el teléfono ya existe."""
    return ClienteSalida.model_validate(servicio.crear_cliente(session, datos))
