import base64
import binascii
import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator

from backend.reglas.inventario import (
    EXISTENCIA_NEGATIVA,
    MOTIVO_CON_NOTA,
    MOTIVO_INVALIDO,
    MOTIVOS_AJUSTE,
    NOTA_OBLIGATORIA,
)
from backend.reglas.producto import TAMANO_MAX_IMAGEN, error_en_proveedores, tipo_real_de_imagen
from backend.schemas.validacion import (
    entero_obligatorio,
    error,
    texto_obligatorio,
    texto_opcional,
)

IMAGEN_OBLIGATORIA = "Agrega una imagen del producto."


def _leer_imagen(valor: Any) -> bytes:
    texto = texto_obligatorio(valor, "imagen", IMAGEN_OBLIGATORIA)
    if texto.startswith("data:") and "," in texto:
        texto = texto.split(",", 1)[1]
    try:
        contenido = base64.b64decode(texto, validate=True)
    except (binascii.Error, ValueError) as causa:
        raise error("imagen", "No pudimos leer la imagen. Elige otro archivo.") from causa
    if len(contenido) > TAMANO_MAX_IMAGEN:
        raise error("imagen", "La imagen pesa más de 2 MB. Elige una más liviana.")
    if tipo_real_de_imagen(contenido) is None:
        raise error("imagen", "La imagen debe ser JPG, PNG o WebP.")
    return contenido


def _precio_compra(valor: Any) -> int:
    precio = entero_obligatorio(
        valor,
        "precio_compra",
        "Escribe a qué precio se compró.",
        "El precio de compra debe ser un valor en pesos, sin decimales.",
    )
    if precio <= 0:
        raise error("precio_compra", "El precio de compra debe ser mayor a $0.")
    return precio


class _DatosProducto(BaseModel):
    """Lo que se pide igual al registrar y al editar: nombre, marca, peso y precio de venta."""

    nombre: str = Field(None, validate_default=True)
    marca: str = Field(None, validate_default=True)
    peso: str | None = None
    valor_venta: int = Field(None, validate_default=True)

    @field_validator("nombre", mode="before")
    @classmethod
    def check_nombre(cls, valor: Any) -> str:
        return texto_obligatorio(valor, "nombre", "Escribe el nombre del producto.")

    @field_validator("marca", mode="before")
    @classmethod
    def check_marca(cls, valor: Any) -> str:
        return texto_obligatorio(valor, "marca", "Escribe la marca del producto.")

    @field_validator("peso", mode="before")
    @classmethod
    def check_peso(cls, valor: Any) -> str | None:
        return texto_opcional(valor)

    @field_validator("valor_venta", mode="before")
    @classmethod
    def check_valor_venta(cls, valor: Any) -> int:
        precio = entero_obligatorio(
            valor,
            "valor_venta",
            "Escribe a qué precio se va a vender.",
            "El precio de venta debe ser un valor en pesos, sin decimales.",
        )
        if precio <= 0:
            raise error("valor_venta", "El precio de venta debe ser mayor a $0.")
        return precio


class ProductoNuevo(_DatosProducto):
    """Datos para registrar un producto. Siempre se piden los dos precios (HU01, E5).

    El precio de compra y el proveedor (opcional) son el primero de la lista de proveedores del
    producto; los demás se agregan al editarlo (sección Inventario).

    La imagen llega en base64 dentro del JSON (con o sin el prefijo `data:image/...;base64,`)
    para no agregar dependencias de formularios multipart.
    """

    precio_compra: int = Field(None, validate_default=True)
    existencia: int = Field(None, validate_default=True)
    proveedor_id: uuid.UUID | None = None
    imagen: bytes = Field(None, validate_default=True)

    @field_validator("precio_compra", mode="before")
    @classmethod
    def check_precio_compra(cls, valor: Any) -> int:
        return _precio_compra(valor)

    @field_validator("existencia", mode="before")
    @classmethod
    def check_existencia(cls, valor: Any) -> int:
        cantidad = entero_obligatorio(
            valor,
            "existencia",
            "Escribe cuántas unidades hay en inventario.",
            "La cantidad debe ser un número entero.",
        )
        if cantidad < 0:
            raise error("existencia", "La cantidad en inventario no puede ser negativa.")
        return cantidad

    @field_validator("imagen", mode="before")
    @classmethod
    def check_imagen(cls, valor: Any) -> bytes:
        return _leer_imagen(valor)


class PrecioProveedor(BaseModel):
    """Un proveedor del producto y su precio de compra. Sin proveedor: `proveedor_id` null."""

    proveedor_id: uuid.UUID | None = None
    precio_compra: int = Field(None, validate_default=True)

    @field_validator("precio_compra", mode="before")
    @classmethod
    def check_precio_compra(cls, valor: Any) -> int:
        return _precio_compra(valor)


class ProductoEditado(_DatosProducto):
    """Editar un producto (sección Inventario). La existencia no se edita aquí: se ajusta con
    motivo. Sin imagen, se conserva la que tiene."""

    proveedores: list[PrecioProveedor] = Field(default_factory=list)
    imagen: bytes | None = None

    @field_validator("proveedores")
    @classmethod
    def check_proveedores(cls, valor: list[PrecioProveedor]) -> list[PrecioProveedor]:
        problema = error_en_proveedores([p.proveedor_id for p in valor])
        if problema:
            raise error("proveedores", problema)
        return valor

    @field_validator("imagen", mode="before")
    @classmethod
    def check_imagen(cls, valor: Any) -> bytes | None:
        if valor is None or valor == "":
            return None
        return _leer_imagen(valor)


class AjusteNuevo(BaseModel):
    """Ajustar la existencia a mano: la cantidad que hay ahora y el motivo."""

    existencia: int = Field(None, validate_default=True)
    motivo: str = Field(None, validate_default=True)
    nota: str | None = Field(None, validate_default=True)

    @field_validator("existencia", mode="before")
    @classmethod
    def check_existencia(cls, valor: Any) -> int:
        cantidad = entero_obligatorio(
            valor,
            "existencia",
            "Escribe cuántas unidades hay ahora.",
            "La cantidad debe ser un número entero.",
        )
        if cantidad < 0:
            raise error("existencia", EXISTENCIA_NEGATIVA)
        return cantidad

    @field_validator("motivo", mode="before")
    @classmethod
    def check_motivo(cls, valor: Any) -> str:
        if valor not in MOTIVOS_AJUSTE:
            raise error("motivo", MOTIVO_INVALIDO)
        return valor

    @field_validator("nota", mode="before")
    @classmethod
    def check_nota(cls, valor: Any, info: ValidationInfo) -> str | None:
        nota = texto_opcional(valor)
        if info.data.get("motivo") == MOTIVO_CON_NOTA and not nota:
            raise error("nota", NOTA_OBLIGATORIA)
        return nota


class PrecioProveedorSalida(BaseModel):
    proveedor_id: uuid.UUID | None
    proveedor_nombre: str | None
    precio_compra: int


class ProductoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nombre: str
    marca: str
    peso: str | None
    precio_compra: int
    valor_venta: int
    existencia: int
    # HU02: existencia 0 (regla `esta_agotado`).
    agotado: bool
    # False: desactivado (no sale en Nuevo pedido).
    activo: bool
    # Del precio más alto al más bajo; `precio_compra` es el más alto.
    proveedores: list[PrecioProveedorSalida]
    imagen_url: str


class ProveedorSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nombre: str


class AjusteSalida(BaseModel):
    id: uuid.UUID
    existencia_anterior: int
    existencia_nueva: int
    motivo: str
    # Cómo se escribe el motivo en la interfaz.
    motivo_texto: str
    nota: str | None
    usuario_nombre: str | None
    creado_en: datetime
