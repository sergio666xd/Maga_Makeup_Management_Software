import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base

if TYPE_CHECKING:
    from backend.modelos.pedido import Pedido


class Pago(Base):
    """Tabla `pagos` (migración 20261201010000_hu09_pagos.sql): contado y cuota inicial."""

    __tablename__ = "pagos"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    pedido_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("pedidos.id", ondelete="CASCADE")
    )
    tipo: Mapped[str] = mapped_column(String)
    valor: Mapped[int] = mapped_column(BigInteger)
    fecha: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    medio: Mapped[str] = mapped_column(String)
    comprobante: Mapped[str | None] = mapped_column(String)
    registrado_por: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("users.id"))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    pedido: Mapped["Pedido"] = relationship(back_populates="pagos")
