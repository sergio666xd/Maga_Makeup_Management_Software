import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.db import Base


class Proveedor(Base):
    """Tabla `proveedores`. HU01 crea la tabla mínima; HU06 agrega su registro."""

    __tablename__ = "proveedores"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    nombre: Mapped[str] = mapped_column(String)
    telefono: Mapped[str] = mapped_column(String, unique=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
