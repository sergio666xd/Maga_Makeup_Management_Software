"""Productos (HU01, HU02 y sección Inventario): buscar y consultar existencias, registrar, editar,
ajustar la existencia, desactivar o reactivar y ver la imagen.

Proveedores: solo la lista (HU06 agrega su registro).
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from backend.auth import current_user, logged_in_user
from backend.db import get_session
from backend.modelos import User
from backend.schemas.productos import (
    AjusteNuevo,
    AjusteSalida,
    ProductoEditado,
    ProductoNuevo,
    ProductoSalida,
    ProveedorSalida,
)
from backend.servicios import productos as servicio
from backend.servicios.imagenes import AlmacenImagenes, get_almacen_imagenes

router = APIRouter(tags=["productos"], dependencies=[Depends(current_user)])


@router.get("/productos", response_model=list[ProductoSalida])
def buscar_productos(
    session: Annotated[Session, Depends(get_session)],
    q: Annotated[str, Query(max_length=100)] = "",
    agotados: Annotated[bool, Query()] = False,
    limite: Annotated[int, Query(ge=1, le=servicio.LIMITE_INVENTARIO)] = servicio.LIMITE_BUSQUEDA,
    activos: Annotated[servicio.Activos, Query()] = "si",
) -> list[ProductoSalida]:
    """Productos con su existencia (HU01; HU02 E3). Lista vacía si ninguno coincide (HU02 E4).

    Nuevo pedido usa el límite de 20 y solo ve los activos; la sección Inventario pide hasta 500,
    activos e inactivos (`activos=todos`).
    """
    productos = servicio.buscar_productos(
        session, q, solo_agotados=agotados, limite=limite, activos=activos
    )
    return [servicio.a_salida(p) for p in productos]


@router.post("/productos", response_model=ProductoSalida, status_code=status.HTTP_201_CREATED)
def registrar_producto(
    datos: ProductoNuevo,
    session: Annotated[Session, Depends(get_session)],
    almacen: Annotated[AlmacenImagenes, Depends(get_almacen_imagenes)],
) -> ProductoSalida:
    """Registra un producto con sus dos precios y su imagen (E5). 409 si ya existe (E6)."""
    return servicio.a_salida(servicio.crear_producto(session, almacen, datos))


@router.get("/productos/{producto_id}", response_model=ProductoSalida)
def ver_producto(
    producto_id: uuid.UUID, session: Annotated[Session, Depends(get_session)]
) -> ProductoSalida:
    return servicio.a_salida(servicio.obtener_producto(session, producto_id))


@router.put("/productos/{producto_id}", response_model=ProductoSalida)
def editar_producto(
    producto_id: uuid.UUID,
    datos: ProductoEditado,
    session: Annotated[Session, Depends(get_session)],
    almacen: Annotated[AlmacenImagenes, Depends(get_almacen_imagenes)],
) -> ProductoSalida:
    """Edita datos, proveedores con su precio e imagen (opcional). 409 si queda repetido."""
    return servicio.a_salida(servicio.editar_producto(session, almacen, producto_id, datos))


@router.post("/productos/{producto_id}/desactivar", response_model=ProductoSalida)
def desactivar_producto(
    producto_id: uuid.UUID, session: Annotated[Session, Depends(get_session)]
) -> ProductoSalida:
    return servicio.a_salida(servicio.cambiar_activo(session, producto_id, activo=False))


@router.post("/productos/{producto_id}/activar", response_model=ProductoSalida)
def activar_producto(
    producto_id: uuid.UUID, session: Annotated[Session, Depends(get_session)]
) -> ProductoSalida:
    return servicio.a_salida(servicio.cambiar_activo(session, producto_id, activo=True))


@router.get("/productos/{producto_id}/ajustes", response_model=list[AjusteSalida])
def historial_de_ajustes(
    producto_id: uuid.UUID, session: Annotated[Session, Depends(get_session)]
) -> list[AjusteSalida]:
    return servicio.listar_ajustes(session, producto_id)


@router.post("/productos/{producto_id}/ajustes", response_model=ProductoSalida)
def ajustar_existencia(
    producto_id: uuid.UUID,
    datos: AjusteNuevo,
    session: Annotated[Session, Depends(get_session)],
    usuario: Annotated[User, Depends(logged_in_user)],
) -> ProductoSalida:
    """Deja la existencia en la cantidad contada y guarda el ajuste con motivo y quién lo hizo."""
    return servicio.a_salida(servicio.ajustar_existencia(session, producto_id, datos, usuario.id))


@router.get("/productos/{producto_id}/imagen")
def imagen_producto(
    producto_id: uuid.UUID,
    session: Annotated[Session, Depends(get_session)],
    almacen: Annotated[AlmacenImagenes, Depends(get_almacen_imagenes)],
) -> Response:
    contenido, tipo = servicio.leer_imagen(session, almacen, producto_id)
    # Privada: solo la guarda el navegador de quien inició sesión.
    return Response(contenido, media_type=tipo, headers={"Cache-Control": "private, max-age=3600"})


@router.get("/proveedores", response_model=list[ProveedorSalida])
def listar_proveedores(session: Annotated[Session, Depends(get_session)]) -> list[ProveedorSalida]:
    return [ProveedorSalida.model_validate(p) for p in servicio.listar_proveedores(session)]
