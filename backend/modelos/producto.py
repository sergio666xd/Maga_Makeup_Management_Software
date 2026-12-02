import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base
from backend.modelos.proveedor import Proveedor


class Producto(Base):
    """Tabla `productos` (migraciones 20261130020000_hu01_pedidos.sql y
    20261202144427_inventario_editar_productos.sql)."""

    __tablename__ = "productos"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    nombre: Mapped[str] = mapped_column(String)
    marca: Mapped[str] = mapped_column(String)
    peso: Mapped[str | None] = mapped_column(String)
    # Precio de referencia: el más alto de `proveedores` (regla `precio_compra_de_referencia`).
    precio_compra: Mapped[int] = mapped_column(BigInteger)
    valor_venta: Mapped[int] = mapped_column(BigInteger)
    existencia: Mapped[int] = mapped_column(Integer, default=0)
    activo: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")
    imagen_ruta: Mapped[str] = mapped_column(String)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    proveedores: Mapped[list["ProductoProveedor"]] = relationship(
        back_populates="producto",
        lazy="selectin",
        cascade="all, delete-orphan",
        order_by="ProductoProveedor.precio_compra.desc()",
    )


class ProductoProveedor(Base):
    """Tabla `producto_proveedores`: precio de compra del producto según el proveedor.

    `proveedor_id` null es un precio sin proveedor conocido (máximo uno por producto).
    HU06 (registrar proveedor con sus productos) usa esta tabla.
    """

    __tablename__ = "producto_proveedores"
    __table_args__ = (UniqueConstraint("producto_id", "proveedor_id"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    producto_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("productos.id", ondelete="CASCADE")
    )
    proveedor_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("proveedores.id"))
    precio_compra: Mapped[int] = mapped_column(BigInteger)
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    producto: Mapped[Producto] = relationship(back_populates="proveedores")
    proveedor: Mapped[Proveedor | None] = relationship(lazy="joined")


class AjusteInventario(Base):
    """Tabla `ajustes_inventario`: cambio manual de existencia con motivo, quién y cuándo."""

    __tablename__ = "ajustes_inventario"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    producto_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("productos.id", ondelete="CASCADE")
    )
    existencia_anterior: Mapped[int] = mapped_column(Integer)
    existencia_nueva: Mapped[int] = mapped_column(Integer)
    motivo: Mapped[str] = mapped_column(String)
    nota: Mapped[str | None] = mapped_column(String)
    usuario_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("users.id"))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
