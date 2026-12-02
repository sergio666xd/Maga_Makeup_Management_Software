import uuid
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base
from backend.modelos.cliente import Cliente


class EnvioEstadoCuenta(Base):
    """Tabla `envios_estado_cuenta` (migración 20261201020000_hu12_envios_estado_cuenta.sql)."""

    __tablename__ = "envios_estado_cuenta"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    cliente_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("clientes.id", ondelete="CASCADE")
    )
    fecha: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    saldo_enviado: Mapped[int] = mapped_column(BigInteger)
    whatsapp_message_id: Mapped[str | None] = mapped_column(String)
    estado_entrega: Mapped[str] = mapped_column(String, default="sent")

    cliente: Mapped[Cliente] = relationship(lazy="joined")
    
