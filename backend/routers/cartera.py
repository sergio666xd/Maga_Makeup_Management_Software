"""Cartera (HU10, HU11): deudas y estado de cuenta. Los tres roles tienen acceso
(docs/arquitectura.md, Permisos).

La deuda no se crea desde un endpoint: la genera el servicio al cambiar el estado del pedido
(`backend.servicios.cartera.al_cambiar_estado`).
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from backend.auth import current_user
from backend.db import get_session
from backend.reglas.cartera import SIN_MOVIMIENTOS
from backend.schemas.cartera import DeudaEnLista, DeudasCliente, EstadoCuenta, EstadoDeuda
from backend.servicios import cartera as servicio
from backend.servicios.errores import Conflicto
from backend.servicios.estado_cuenta_pdf import generar_pdf, nombre_archivo

SIN_MOVIMIENTOS_PDF = "El cliente no tiene movimientos: no hay estado de cuenta para exportar."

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


@router.get("/clientes/{cliente_id}/estado-de-cuenta", response_model=EstadoCuenta)
def estado_de_cuenta(
    cliente_id: uuid.UUID, session: Annotated[Session, Depends(get_session)]
) -> EstadoCuenta:
    """Estado de cuenta del cliente (HU11, E1, E3, E4). 404 si el cliente no existe."""
    return servicio.estado_de_cuenta(session, cliente_id)


@router.get(
    "/clientes/{cliente_id}/estado-de-cuenta.pdf",
    response_class=Response,
    responses={200: {"content": {"application/pdf": {}}}},
)
def estado_de_cuenta_pdf(
    cliente_id: uuid.UUID, session: Annotated[Session, Depends(get_session)]
) -> Response:
    """El estado de cuenta en PDF, con la misma información de la pantalla (HU11, E2).
    409 si el cliente no tiene movimientos; 404 si no existe."""
    estado = servicio.estado_de_cuenta(session, cliente_id)
    if estado.situacion == SIN_MOVIMIENTOS:
        raise Conflicto("cliente", SIN_MOVIMIENTOS_PDF)
    return Response(
        content=generar_pdf(estado),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{nombre_archivo(estado)}"',
            "Cache-Control": "no-store",
        },
    )
