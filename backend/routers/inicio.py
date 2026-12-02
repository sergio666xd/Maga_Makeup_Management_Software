"""Inicio por rol (docs/diseno.md, "Paneles por rol"). Los tres roles reciben los mismos datos;
el frontend decide el orden según `role` de /api/me."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.auth import current_user
from backend.db import get_session
from backend.schemas.inicio import Inicio
from backend.servicios import inicio as servicio

router = APIRouter(tags=["inicio"], dependencies=[Depends(current_user)])


@router.get("/inicio", response_model=Inicio)
def inicio(session: Annotated[Session, Depends(get_session)]) -> Inicio:
    """Indicadores y listas cortas del Inicio: pedidos pendientes, agotados y cartera."""
    return servicio.resumen(session)
