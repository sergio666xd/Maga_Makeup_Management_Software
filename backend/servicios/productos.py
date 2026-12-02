"""Productos (HU01, HU02 y sección Inventario): buscar y consultar existencias, registrar y editar
con imagen y proveedores, ajustar la existencia con motivo, desactivar y reactivar."""

import hashlib
import uuid
from typing import Literal

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.modelos import AjusteInventario, Producto, ProductoProveedor, Proveedor, User
from backend.reglas.inventario import MOTIVOS_AJUSTE, error_en_ajuste, esta_agotado
from backend.reglas.producto import precio_compra_de_referencia, tipo_real_de_imagen
from backend.schemas.productos import (
    AjusteNuevo,
    AjusteSalida,
    PrecioProveedorSalida,
    ProductoEditado,
    ProductoNuevo,
    ProductoSalida,
)
from backend.servicios.errores import Conflicto, ErrorCampo, NoEncontrado
from backend.servicios.imagenes import AlmacenImagenes

LIMITE_BUSQUEDA = 20
LIMITE_INVENTARIO = 500
PRODUCTO_DUPLICADO = "Ya existe un producto con ese nombre, marca y peso."
PRODUCTO_NO_EXISTE = "El producto no existe."
PROVEEDOR_NO_EXISTE = "El proveedor no existe."
EXTENSIONES = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}

Activos = Literal["si", "no", "todos"]


def a_salida(producto: Producto) -> ProductoSalida:
    # La versión en la ruta de la imagen cambia cuando se reemplaza: el navegador no muestra la
    # anterior desde su caché.
    version = hashlib.sha1(producto.imagen_ruta.encode()).hexdigest()[:8]
    return ProductoSalida(
        id=producto.id,
        nombre=producto.nombre,
        marca=producto.marca,
        peso=producto.peso,
        precio_compra=producto.precio_compra,
        valor_venta=producto.valor_venta,
        existencia=producto.existencia,
        agotado=esta_agotado(producto.existencia),
        activo=producto.activo,
        proveedores=[
            PrecioProveedorSalida(
                proveedor_id=p.proveedor_id,
                proveedor_nombre=p.proveedor.nombre if p.proveedor else None,
                precio_compra=p.precio_compra,
            )
            for p in producto.proveedores
        ],
        imagen_url=f"/api/productos/{producto.id}/imagen?v={version}",
    )


def buscar_productos(
    session: Session,
    texto: str = "",
    solo_agotados: bool = False,
    limite: int = LIMITE_BUSQUEDA,
    activos: Activos = "si",
) -> list[Producto]:
    """Por nombre, marca o peso, sin importar mayúsculas (HU01; HU02 E3). Sin texto: los primeros
    por nombre. `solo_agotados` deja los productos con existencia 0 (sección Inventario).

    `activos`: "si" (Nuevo pedido: nunca ofrece un producto desactivado), "no" o "todos"
    (sección Inventario).
    """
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
    if activos != "todos":
        consulta = consulta.where(Producto.activo.is_(activos == "si"))
    return list(session.scalars(consulta.limit(limite)).unique())


def obtener_producto(session: Session, producto_id: uuid.UUID, bloquear: bool = False) -> Producto:
    """El producto o 404. `bloquear` lo reserva hasta el commit (editar o ajustar existencia)."""
    consulta = select(Producto).where(Producto.id == producto_id)
    if bloquear:
        consulta = consulta.with_for_update()
    producto = session.scalars(consulta).unique().one_or_none()
    if producto is None:
        raise NoEncontrado(PRODUCTO_NO_EXISTE)
    return producto


def _existente(
    session: Session,
    nombre: str,
    marca: str,
    peso: str | None,
    excepto: uuid.UUID | None = None,
) -> uuid.UUID | None:
    """El producto con el mismo nombre, marca y peso (sin importar mayúsculas), si hay."""
    consulta = select(Producto.id).where(
        func.lower(Producto.nombre) == nombre.lower(),
        func.lower(Producto.marca) == marca.lower(),
        func.lower(func.coalesce(Producto.peso, "")) == (peso or "").lower(),
    )
    if excepto is not None:
        consulta = consulta.where(Producto.id != excepto)
    return session.scalar(consulta)


def _duplicado(existente_id: uuid.UUID) -> Conflicto:
    return Conflicto("nombre", PRODUCTO_DUPLICADO, existente_id=str(existente_id))


def _ruta_imagen(producto_id: uuid.UUID, contenido: bytes, carpeta: str = "") -> tuple[str, str]:
    """Un nombre nuevo en cada cambio (la imagen anterior se borra después del commit), en la
    misma carpeta que la anterior (los productos de la demostración viven en la suya)."""
    tipo = tipo_real_de_imagen(contenido) or "image/jpeg"
    return f"{carpeta}{producto_id}-{uuid.uuid4().hex[:8]}.{EXTENSIONES[tipo]}", tipo


def crear_producto(session: Session, almacen: AlmacenImagenes, datos: ProductoNuevo) -> Producto:
    existente = _existente(session, datos.nombre, datos.marca, datos.peso)
    if existente is not None:
        raise _duplicado(existente)
    if datos.proveedor_id and session.get(Proveedor, datos.proveedor_id) is None:
        raise ErrorCampo("proveedor_id", PROVEEDOR_NO_EXISTE)

    producto_id = uuid.uuid4()
    ruta, tipo = _ruta_imagen(producto_id, datos.imagen)
    # Primero la imagen: si falla, no queda un producto sin imagen.
    almacen.subir(ruta, datos.imagen, tipo)

    producto = Producto(
        id=producto_id,
        nombre=datos.nombre,
        marca=datos.marca,
        peso=datos.peso,
        precio_compra=datos.precio_compra,
        valor_venta=datos.valor_venta,
        existencia=datos.existencia,
        activo=True,
        imagen_ruta=ruta,
        proveedores=[
            ProductoProveedor(proveedor_id=datos.proveedor_id, precio_compra=datos.precio_compra)
        ],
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


def editar_producto(
    session: Session,
    almacen: AlmacenImagenes,
    producto_id: uuid.UUID,
    datos: ProductoEditado,
) -> Producto:
    """Cambia los datos, los proveedores con su precio y, si llega, la imagen. La existencia no
    cambia aquí. Los pedidos ya guardados conservan su precio (guardan su valor unitario)."""
    producto = obtener_producto(session, producto_id, bloquear=True)
    existente = _existente(session, datos.nombre, datos.marca, datos.peso, excepto=producto.id)
    if existente is not None:
        raise _duplicado(existente)

    conocidos = {p.proveedor_id for p in datos.proveedores if p.proveedor_id is not None}
    if conocidos:
        encontrados = set(session.scalars(select(Proveedor.id).where(Proveedor.id.in_(conocidos))))
        if encontrados != conocidos:
            raise ErrorCampo("proveedores", PROVEEDOR_NO_EXISTE)

    ruta_anterior = producto.imagen_ruta
    ruta_nueva = None
    if datos.imagen is not None:
        carpeta = ruta_anterior.rsplit("/", 1)[0] + "/" if "/" in ruta_anterior else ""
        ruta_nueva, tipo = _ruta_imagen(producto.id, datos.imagen, carpeta)
        almacen.subir(ruta_nueva, datos.imagen, tipo)
        producto.imagen_ruta = ruta_nueva

    producto.nombre = datos.nombre
    producto.marca = datos.marca
    producto.peso = datos.peso
    producto.valor_venta = datos.valor_venta

    # Se actualiza el precio de los proveedores que siguen, se agregan los nuevos y se quitan
    # los que ya no están.
    actuales = {p.proveedor_id: p for p in producto.proveedores}
    nuevos = []
    for precio in datos.proveedores:
        fila = actuales.get(precio.proveedor_id)
        if fila is None:
            fila = ProductoProveedor(proveedor_id=precio.proveedor_id)
        fila.precio_compra = precio.precio_compra
        nuevos.append(fila)
    producto.proveedores = nuevos
    producto.precio_compra = precio_compra_de_referencia(p.precio_compra for p in nuevos)

    try:
        session.commit()
    except IntegrityError as causa:
        session.rollback()
        if ruta_nueva:
            almacen.borrar(ruta_nueva)
        raise Conflicto("nombre", PRODUCTO_DUPLICADO) from causa
    if ruta_nueva:
        almacen.borrar(ruta_anterior)
    session.refresh(producto)
    return producto


def cambiar_activo(session: Session, producto_id: uuid.UUID, activo: bool) -> Producto:
    """Desactivar en lugar de borrar: deja de salir en Nuevo pedido; los pedidos guardados no
    cambian. Reactivar lo devuelve."""
    producto = obtener_producto(session, producto_id, bloquear=True)
    producto.activo = activo
    session.commit()
    session.refresh(producto)
    return producto


def _ajuste_a_salida(ajuste: AjusteInventario, usuario_nombre: str | None) -> AjusteSalida:
    return AjusteSalida(
        id=ajuste.id,
        existencia_anterior=ajuste.existencia_anterior,
        existencia_nueva=ajuste.existencia_nueva,
        motivo=ajuste.motivo,
        motivo_texto=MOTIVOS_AJUSTE.get(ajuste.motivo, ajuste.motivo),
        nota=ajuste.nota,
        usuario_nombre=usuario_nombre,
        creado_en=ajuste.creado_en,
    )


def ajustar_existencia(
    session: Session, producto_id: uuid.UUID, datos: AjusteNuevo, usuario_id: uuid.UUID
) -> Producto:
    """Deja la existencia en la cantidad contada y guarda el ajuste en el historial, en la misma
    transacción."""
    producto = obtener_producto(session, producto_id, bloquear=True)
    problema = error_en_ajuste(producto.existencia, datos.existencia, datos.motivo, datos.nota)
    if problema:
        raise ErrorCampo(*problema)
    session.add(
        AjusteInventario(
            producto_id=producto.id,
            existencia_anterior=producto.existencia,
            existencia_nueva=datos.existencia,
            motivo=datos.motivo,
            nota=datos.nota,
            usuario_id=usuario_id,
        )
    )
    producto.existencia = datos.existencia
    session.commit()
    session.refresh(producto)
    return producto


def listar_ajustes(session: Session, producto_id: uuid.UUID) -> list[AjusteSalida]:
    """Historial de ajustes del producto, del más reciente al más antiguo."""
    obtener_producto(session, producto_id)
    filas = session.execute(
        select(AjusteInventario, User.name)
        .outerjoin(User, User.id == AjusteInventario.usuario_id)
        .where(AjusteInventario.producto_id == producto_id)
        .order_by(AjusteInventario.creado_en.desc(), AjusteInventario.id)
    ).all()
    return [_ajuste_a_salida(ajuste, nombre) for ajuste, nombre in filas]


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
