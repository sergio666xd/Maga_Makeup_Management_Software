import uuid
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base
from backend.modelos.cliente import Cliente
from backend.modelos.pedido import Pedido


class Deuda(Base):
    """Tabla `deudas` (migración 20261130040000_hu10_deudas.sql): una por pedido a crédito."""

    __tablename__ = "deudas"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    pedido_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("pedidos.id"), unique=True)
    cliente_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("clientes.id"))
    valor_total: Mapped[int] = mapped_column(BigInteger)
    cuota_inicial: Mapped[int] = mapped_column(BigInteger, default=0)
    costo_envio: Mapped[int] = mapped_column(BigInteger, default=0)
    saldo: Mapped[int] = mapped_column(BigInteger)
    estado: Mapped[str] = mapped_column(String, default="abierta")
    creada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    cerrada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    pedido: Mapped[Pedido] = relationship(lazy="joined")
    cliente: Mapped[Cliente] = relationship(lazy="joined")
