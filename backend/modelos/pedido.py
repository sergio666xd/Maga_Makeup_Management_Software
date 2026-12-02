import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    FetchedValue,
    ForeignKey,
    Integer,
    String,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base
from backend.modelos.cliente import Cliente
from backend.modelos.producto import Producto

if TYPE_CHECKING:
    from backend.modelos.pago import Pago


class Pedido(Base):
    """Tabla `pedidos`. `consecutivo` lo pone Postgres (identity); ver docs/arquitectura.md."""

    __tablename__ = "pedidos"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    # En Postgres nunca es nulo (identity); nullable solo para que SQLAlchemy no lo envíe.
    consecutivo: Mapped[int] = mapped_column(
        BigInteger, unique=True, nullable=True, server_default=FetchedValue()
    )
    cliente_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("clientes.id"))
    modalidad_pago: Mapped[str] = mapped_column(String)
    estado: Mapped[str] = mapped_column(String, default="registrado")
    estado_pago: Mapped[str | None] = mapped_column(String)
    total: Mapped[int] = mapped_column(BigInteger)
    cuota_inicial: Mapped[int | None] = mapped_column(BigInteger)
    requiere_compra: Mapped[bool] = mapped_column(Boolean, default=False)
    modalidad_entrega: Mapped[str | None] = mapped_column(String)
    direccion_entrega: Mapped[str | None] = mapped_column(String)
    fecha_entrega_acordada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    costo_envio: Mapped[int | None] = mapped_column(BigInteger)
    creado_por: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("users.id"))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    cliente: Mapped[Cliente] = relationship(lazy="joined")
    detalle: Mapped[list["DetallePedido"]] = relationship(
        back_populates="pedido", cascade="all, delete-orphan", lazy="selectin"
    )
    pagos: Mapped[list["Pago"]] = relationship(
        back_populates="pedido", cascade="all, delete-orphan", lazy="selectin"
    )


class DetallePedido(Base):
    """Tabla `detalle_pedido`: un producto una sola vez por pedido."""

    __tablename__ = "detalle_pedido"

    pedido_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("pedidos.id"), primary_key=True)
    producto_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("productos.id"), primary_key=True
    )
    cantidad: Mapped[int] = mapped_column(Integer)
    valor_unitario: Mapped[int] = mapped_column(BigInteger)

    pedido: Mapped[Pedido] = relationship(back_populates="detalle")
    producto: Mapped[Producto] = relationship(lazy="joined")
