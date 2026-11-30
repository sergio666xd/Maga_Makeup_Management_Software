import uuid
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base
from backend.modelos.proveedor import Proveedor


class Producto(Base):
    """Tabla `productos` (migración 20261130020000_hu01_pedidos.sql)."""

    __tablename__ = "productos"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    nombre: Mapped[str] = mapped_column(String)
    marca: Mapped[str] = mapped_column(String)
    peso: Mapped[str | None] = mapped_column(String)
    precio_compra: Mapped[int] = mapped_column(BigInteger)
    valor_venta: Mapped[int] = mapped_column(BigInteger)
    existencia: Mapped[int] = mapped_column(Integer, default=0)
    proveedor_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("proveedores.id"))
    imagen_ruta: Mapped[str] = mapped_column(String)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    proveedor: Mapped[Proveedor | None] = relationship(lazy="joined")
