from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.db import Base, IntId


class Cliente(Base):
    """Tabla `clientes` (migración 20261130020000_hu01_pedidos.sql)."""

    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(IntId, primary_key=True)
    nombre: Mapped[str] = mapped_column(String)
    telefono: Mapped[str] = mapped_column(String, unique=True)
    direccion_trabajo: Mapped[str] = mapped_column(String)
    direccion_residencia: Mapped[str] = mapped_column(String)
    numero_local: Mapped[str | None] = mapped_column(String)
    acepta_whatsapp: Mapped[bool] = mapped_column(Boolean, default=False)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
