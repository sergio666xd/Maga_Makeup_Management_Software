from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base, IntId
from backend.modelos.cliente import Cliente
from backend.modelos.producto import Producto


class Pedido(Base):
    """Tabla `pedidos`. El id es el número del pedido (#1, #2...); lo pone Postgres (identity)."""

    __tablename__ = "pedidos"

    id: Mapped[int] = mapped_column(IntId, primary_key=True)
    cliente_id: Mapped[int] = mapped_column(IntId, ForeignKey("clientes.id"))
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
    creado_por: Mapped[int | None] = mapped_column(IntId, ForeignKey("users.id"))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    cliente: Mapped[Cliente] = relationship(lazy="joined")
    detalle: Mapped[list["DetallePedido"]] = relationship(
        back_populates="pedido", cascade="all, delete-orphan", lazy="selectin"
    )


class DetallePedido(Base):
    """Tabla `detalle_pedido`: un producto una sola vez por pedido."""

    __tablename__ = "detalle_pedido"

    pedido_id: Mapped[int] = mapped_column(IntId, ForeignKey("pedidos.id"), primary_key=True)
    producto_id: Mapped[int] = mapped_column(IntId, ForeignKey("productos.id"), primary_key=True)
    cantidad: Mapped[int] = mapped_column(Integer)
    valor_unitario: Mapped[int] = mapped_column(BigInteger)
    # HU02: lo que se verificó al guardar el pedido. Null en pedidos anteriores a HU02.
    existencia_al_registrar: Mapped[int | None] = mapped_column(Integer)
    faltantes: Mapped[int | None] = mapped_column(Integer)

    pedido: Mapped[Pedido] = relationship(back_populates="detalle")
    producto: Mapped[Producto] = relationship(lazy="joined")
