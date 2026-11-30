"""Cartera (HU10): deudas. Los tres roles tienen acceso (docs/arquitectura.md, Permisos).

La deuda no se crea desde un endpoint: la genera el servicio al cambiar el estado del pedido
(`backend.servicios.cartera.al_cambiar_estado`).
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.auth import current_user
from backend.db import get_session
from backend.schemas.cartera import DeudaEnLista, DeudasCliente, EstadoDeuda
from backend.servicios import cartera as servicio

router = APIRouter(tags=["cartera"], dependencies=[Depends(current_user)])


@router.get("/deudas", response_model=list[DeudaEnLista])
def listar_deudas(
    session: Annotated[Session, Depends(get_session)],
    estado: Annotated[EstadoDeuda | None, Query()] = None,
) -> list[DeudaEnLista]:
    """Deudas, las más recientes primero. `estado=abierta` para la tabla de Cartera."""
    return [servicio.a_lista(d) for d in servicio.listar_deudas(session, estado)]


@router.get("/clientes/{cliente_id}/deudas", response_model=DeudasCliente)
def deudas_de_cliente(
    cliente_id: uuid.UUID, session: Annotated[Session, Depends(get_session)]
) -> DeudasCliente:
    """Deudas del cliente con sus productos y su saldo total (E3, E5). Lo usa HU11."""
    return servicio.deudas_de_cliente(session, cliente_id)
