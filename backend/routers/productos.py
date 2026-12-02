"""Productos (HU01, HU02): buscar y consultar existencias, registrar y ver la imagen.

Proveedores: solo la lista (HU06).
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from backend.auth import current_user
from backend.db import get_session
from backend.schemas.productos import ProductoNuevo, ProductoSalida, ProveedorSalida
from backend.servicios import productos as servicio
from backend.servicios.imagenes import AlmacenImagenes, get_almacen_imagenes

router = APIRouter(tags=["productos"], dependencies=[Depends(current_user)])


@router.get("/productos", response_model=list[ProductoSalida])
def buscar_productos(
    session: Annotated[Session, Depends(get_session)],
    q: Annotated[str, Query(max_length=100)] = "",
    agotados: Annotated[bool, Query()] = False,
    limite: Annotated[int, Query(ge=1, le=servicio.LIMITE_INVENTARIO)] = servicio.LIMITE_BUSQUEDA,
) -> list[ProductoSalida]:
    """Productos con su existencia (HU01; HU02 E3). Lista vacía si ninguno coincide (HU02 E4).

    Nuevo pedido usa el límite de 20; la sección Inventario pide hasta 500.
    """
    return [
        servicio.a_salida(p)
        for p in servicio.buscar_productos(session, q, solo_agotados=agotados, limite=limite)
    ]


@router.post("/productos", response_model=ProductoSalida, status_code=status.HTTP_201_CREATED)
def registrar_producto(
    datos: ProductoNuevo,
    session: Annotated[Session, Depends(get_session)],
    almacen: Annotated[AlmacenImagenes, Depends(get_almacen_imagenes)],
) -> ProductoSalida:
    """Registra un producto con sus dos precios y su imagen (E5). 409 si ya existe (E6)."""
    return servicio.a_salida(servicio.crear_producto(session, almacen, datos))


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
