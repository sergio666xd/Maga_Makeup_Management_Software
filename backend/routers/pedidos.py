"""Pedidos (HU01, HU02, HU03, HU09): registrar, listar, consultar, calcular y pagar de contado."""

import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.auth import current_user
from backend.db import get_session
from backend.schemas.auth import CurrentUser
from backend.schemas.pedidos import (
    CalculoPedido,
    PagoContadoNuevo,
    PedidoEnLista,
    PedidoNuevo,
    PedidoParaCalcular,
    PedidoSalida,
)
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
    """Guarda el pedido con número consecutivo (HU01 E1) y verifica inventario (HU02).

    Queda Registrado, o Esperando cuota inicial si es a crédito desde $100.000 (HU03, RN01).
    """
    return servicio.a_salida(servicio.crear_pedido(session, datos, usuario.document))


@router.post("/calculo", response_model=CalculoPedido, dependencies=[Depends(current_user)])
def calcular_pedido(
    datos: PedidoParaCalcular,
    session: Annotated[Session, Depends(get_session)],
) -> CalculoPedido:
    """Total del pedido en armado, cuota inicial (HU03) y disponibilidad (HU02). No guarda nada."""
    return servicio.calcular_pedido(session, datos)


@router.get("", response_model=list[PedidoEnLista], dependencies=[Depends(current_user)])
def listar_pedidos(
    session: Annotated[Session, Depends(get_session)],
    estado: Annotated[EstadoPedido | None, Query()] = None,
    requiere_compra: Annotated[bool | None, Query()] = None,
) -> list[PedidoEnLista]:
    """Los pedidos más recientes primero."""
    return [
        servicio.a_lista(p)
        for p in servicio.listar_pedidos(session, estado=estado, requiere_compra=requiere_compra)
    ]


@router.get("/{pedido_id}", response_model=PedidoSalida, dependencies=[Depends(current_user)])
def obtener_pedido(
    pedido_id: uuid.UUID,
    session: Annotated[Session, Depends(get_session)],
) -> PedidoSalida:
    """Detalle de un pedido por su identificador."""
    pedido = servicio.obtener_pedido(session, pedido_id)
    if pedido is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=servicio.PEDIDO_NO_EXISTE
        )
    return servicio.a_salida(pedido)


@router.post("/{pedido_id}/pago-contado", response_model=PedidoSalida)
def registrar_pago_contado(
    pedido_id: uuid.UUID,
    datos: PagoContadoNuevo,
    session: Annotated[Session, Depends(get_session)],
    usuario: Annotated[CurrentUser, Depends(current_user)],
) -> PedidoSalida:
    """Registra el pago de un pedido de contado y cambia su estado de pago a Pagado (HU09)."""
    pedido = servicio.registrar_pago_contado(session, pedido_id, datos, usuario.document)
    return servicio.a_salida(pedido)
