"""Datos de demostración del sprint 1. Solo el Administrador (no es una HU; ver
backend/servicios/demo.py y docs/arquitectura.md, "Demostración del sprint 1")."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.auth import require_role
from backend.db import get_session
from backend.modelos import Cliente
from backend.schemas.auth import CurrentUser
from backend.schemas.demo import DemoBorrada, DemoCargada, EstadoDemo
from backend.schemas.pedidos import ClienteResumen
from backend.servicios import demo as servicio
from backend.servicios.imagenes import AlmacenImagenes, get_almacen_imagenes

# require_role() sin roles: solo el Administrador.
solo_admin = require_role()
router = APIRouter(prefix="/demo", tags=["demo"], dependencies=[Depends(solo_admin)])


def _resumen(cliente: Cliente) -> ClienteResumen:
    return ClienteResumen(id=cliente.id, nombre=cliente.nombre, telefono=cliente.telefono)


@router.get("/sprint1", response_model=EstadoDemo)
def estado_demo(session: Annotated[Session, Depends(get_session)]) -> EstadoDemo:
    """Si los datos de demostración están cargados, con sus clientes."""
    clientes = session.scalars(
        select(Cliente)
        .where(
            Cliente.telefono.in_(servicio.TELEFONOS), Cliente.nombre.startswith(servicio.PREFIJO)
        )
        .order_by(Cliente.telefono)
    ).all()
    return EstadoDemo(cargada=bool(clientes), clientes=[_resumen(c) for c in clientes])


@router.post("/sprint1", response_model=DemoCargada)
def cargar_demo(
    session: Annotated[Session, Depends(get_session)],
    almacen: Annotated[AlmacenImagenes, Depends(get_almacen_imagenes)],
    usuario: Annotated[CurrentUser, Depends(solo_admin)],
) -> DemoCargada:
    """Crea clientes, productos, pedidos y deudas de demostración. 409 si ya están cargados."""
    resultado = servicio.cargar_demo(session, almacen, usuario.document)
    return DemoCargada(
        clientes=[
            ClienteResumen(id=c.id, nombre=c.nombre, telefono=c.telefono)
            for c in resultado.clientes
        ],
        pedidos=resultado.pedidos,
        deudas=resultado.deudas,
        escenarios=resultado.escenarios,
    )


@router.delete("/sprint1", response_model=DemoBorrada)
def borrar_demo(
    session: Annotated[Session, Depends(get_session)],
    almacen: Annotated[AlmacenImagenes, Depends(get_almacen_imagenes)],
) -> DemoBorrada:
    """Borra solo lo marcado como demostración. Sin datos de demostración, no hace nada."""
    r = servicio.borrar_demo(session, almacen)
    return DemoBorrada(
        clientes=r.clientes, pedidos=r.pedidos, deudas=r.deudas, productos=r.productos
    )
