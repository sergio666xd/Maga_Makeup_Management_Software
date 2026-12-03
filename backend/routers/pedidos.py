"""Pedidos (HU01, HU02, HU03): registrar, listar, calcular el total y verificar el inventario."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.auth import current_user
from backend.db import get_session
from backend.schemas.auth import CurrentUser
from backend.schemas.pedidos import (
    CalculoPedido,
    PedidoEnLista,
    PedidoNuevo,
    PedidoParaCalcular,
    PedidoSalida,
)
from backend.servicios import pedidos as servicio

router = APIRouter(prefix="/pedidos", tags=["pedidos"])

EstadoPedido = Literal[
    "registrado",
    "cuota_inicial_por_fijar",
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
    """Guarda el pedido con su número (HU01 E1) y verifica sus existencias (HU02).

    Queda Registrado, o Esperando cuota inicial si es a crédito desde $100.000 (HU03, RN01).
    """
    return servicio.a_salida(servicio.crear_pedido(session, datos, usuario.document))


@router.post("/calculo", response_model=CalculoPedido, dependencies=[Depends(current_user)])
def calcular_pedido(
    datos: PedidoParaCalcular,
    session: Annotated[Session, Depends(get_session)],
) -> CalculoPedido:
    """Total, cuota inicial (HU03) y existencias (HU02) del pedido en armado. No guarda nada."""
    return servicio.calcular_pedido(session, datos)


@router.get("", response_model=list[PedidoEnLista], dependencies=[Depends(current_user)])
def listar_pedidos(
    session: Annotated[Session, Depends(get_session)],
    estado: Annotated[EstadoPedido | None, Query()] = None,
    requiere_compra: Annotated[bool | None, Query()] = None,
    cliente_id: Annotated[int | None, Query()] = None,
) -> list[PedidoEnLista]:
    """Los pedidos más recientes primero. `requiere_compra` filtra por faltantes (HU02) y
    `cliente_id` deja solo los de un cliente (sección Clientes)."""
    pedidos = servicio.listar_pedidos(
        session, estado=estado, requiere_compra=requiere_compra, cliente_id=cliente_id
    )
    return [servicio.a_lista(p) for p in pedidos]
