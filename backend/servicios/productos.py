"""Productos (HU01, HU02): buscar y consultar existencias, registrar con imagen y leer la imagen."""

import uuid

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.modelos import Producto, Proveedor
from backend.reglas.inventario import esta_agotado
from backend.reglas.producto import tipo_real_de_imagen
from backend.schemas.productos import ProductoNuevo, ProductoSalida
from backend.servicios.errores import Conflicto, ErrorCampo, NoEncontrado
from backend.servicios.imagenes import AlmacenImagenes

LIMITE_BUSQUEDA = 20
LIMITE_INVENTARIO = 500
PRODUCTO_DUPLICADO = "Ya existe un producto con ese nombre, marca y peso."
PRODUCTO_NO_EXISTE = "El producto no existe."
PROVEEDOR_NO_EXISTE = "El proveedor no existe."
EXTENSIONES = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}


def a_salida(producto: Producto) -> ProductoSalida:
    return ProductoSalida(
        id=producto.id,
        nombre=producto.nombre,
        marca=producto.marca,
        peso=producto.peso,
        precio_compra=producto.precio_compra,
        valor_venta=producto.valor_venta,
        existencia=producto.existencia,
        agotado=esta_agotado(producto.existencia),
        proveedor_id=producto.proveedor_id,
        proveedor_nombre=producto.proveedor.nombre if producto.proveedor else None,
        imagen_url=f"/api/productos/{producto.id}/imagen",
    )


def buscar_productos(
    session: Session,
    texto: str = "",
    solo_agotados: bool = False,
    limite: int = LIMITE_BUSQUEDA,
) -> list[Producto]:
    """Por nombre, marca o peso, sin importar mayúsculas (HU01; HU02 E3). Sin texto: los primeros
    por nombre. `solo_agotados` deja los productos con existencia 0 (sección Inventario)."""
    consulta = select(Producto).order_by(func.lower(Producto.nombre), func.lower(Producto.marca))
    texto = texto.strip()
    if texto:
        patron = f"%{texto.lower()}%"
        consulta = consulta.where(
            or_(
                func.lower(Producto.nombre).like(patron),
                func.lower(Producto.marca).like(patron),
                func.lower(func.coalesce(Producto.peso, "")).like(patron),
            )
        )
    if solo_agotados:
        consulta = consulta.where(Producto.existencia <= 0)
    return list(session.scalars(consulta.limit(limite)).unique())


def _ya_existe(session: Session, datos: ProductoNuevo) -> bool:
    peso = (datos.peso or "").lower()
    consulta = select(Producto.id).where(
        func.lower(Producto.nombre) == datos.nombre.lower(),
        func.lower(Producto.marca) == datos.marca.lower(),
        func.lower(func.coalesce(Producto.peso, "")) == peso,
    )
    return session.scalar(consulta) is not None


def crear_producto(session: Session, almacen: AlmacenImagenes, datos: ProductoNuevo) -> Producto:
    if _ya_existe(session, datos):
        raise Conflicto("nombre", PRODUCTO_DUPLICADO)
    if datos.proveedor_id and session.get(Proveedor, datos.proveedor_id) is None:
        raise ErrorCampo("proveedor_id", PROVEEDOR_NO_EXISTE)

    tipo = tipo_real_de_imagen(datos.imagen) or "image/jpeg"
    producto_id = uuid.uuid4()
    ruta = f"{producto_id}.{EXTENSIONES[tipo]}"
    # Primero la imagen: si falla, no queda un producto sin imagen.
    almacen.subir(ruta, datos.imagen, tipo)

    producto = Producto(
        id=producto_id,
        imagen_ruta=ruta,
        **datos.model_dump(exclude={"imagen"}),
    )
    session.add(producto)
    try:
        session.commit()
    except IntegrityError as causa:
        session.rollback()
        almacen.borrar(ruta)
        raise Conflicto("nombre", PRODUCTO_DUPLICADO) from causa
    session.refresh(producto)
    return producto


def leer_imagen(
    session: Session, almacen: AlmacenImagenes, producto_id: uuid.UUID
) -> tuple[bytes, str]:
    producto = session.get(Producto, producto_id)
    if producto is None:
        raise NoEncontrado(PRODUCTO_NO_EXISTE)
    contenido = almacen.descargar(producto.imagen_ruta)
    return contenido, tipo_real_de_imagen(contenido) or "application/octet-stream"


def listar_proveedores(session: Session) -> list[Proveedor]:
    return list(session.scalars(select(Proveedor).order_by(func.lower(Proveedor.nombre))))
