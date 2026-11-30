"""Pedidos (HU01): registrar y listar."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.auth import current_user
from backend.db import get_session
from backend.schemas.auth import CurrentUser
from backend.schemas.pedidos import PedidoEnLista, PedidoNuevo, PedidoSalida
from backend.servicios import pedidos as servicio

router = APIRouter(prefix="/pedidos", tags=["pedidos"])

EstadoPedido = Literal[
    "registrado",
    "esperando_cuota_inicial",
    "cuota_inicial_abonada",
    "autorizado",
    "listo_para_recoger",
    "despachado",
    "entregado",
    "cerrado",
]


@router.post("", response_model=PedidoSalida, status_code=status.HTTP_201_CREATED)
def registrar_pedido(
    datos: PedidoNuevo,
    session: Annotated[Session, Depends(get_session)],
    usuario: Annotated[CurrentUser, Depends(current_user)],
) -> PedidoSalida:
    """Guarda el pedido con número consecutivo y estado Registrado (E1)."""
    return servicio.a_salida(servicio.crear_pedido(session, datos, usuario.document))


@router.get("", response_model=list[PedidoEnLista], dependencies=[Depends(current_user)])
def listar_pedidos(
    session: Annotated[Session, Depends(get_session)],
    estado: Annotated[EstadoPedido | None, Query()] = None,
) -> list[PedidoEnLista]:
    """Los pedidos más recientes primero."""
    return [servicio.a_lista(p) for p in servicio.listar_pedidos(session, estado)]
