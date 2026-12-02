import base64
import binascii
import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.reglas.producto import TAMANO_MAX_IMAGEN, tipo_real_de_imagen
from backend.schemas.validacion import (
    entero_obligatorio,
    error,
    texto_obligatorio,
    texto_opcional,
)

IMAGEN_OBLIGATORIA = "Agrega una imagen del producto."


class ProductoNuevo(BaseModel):
    """Datos para registrar un producto. Siempre se piden los dos precios (HU01, E5).

    La imagen llega en base64 dentro del JSON (con o sin el prefijo `data:image/...;base64,`)
    para no agregar dependencias de formularios multipart.
    """

    nombre: str = Field(None, validate_default=True)
    marca: str = Field(None, validate_default=True)
    peso: str | None = None
    precio_compra: int = Field(None, validate_default=True)
    valor_venta: int = Field(None, validate_default=True)
    existencia: int = Field(None, validate_default=True)
    proveedor_id: uuid.UUID | None = None
    imagen: bytes = Field(None, validate_default=True)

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

    @field_validator("precio_compra", mode="before")
    @classmethod
    def check_precio_compra(cls, valor: Any) -> int:
        precio = entero_obligatorio(
            valor,
            "precio_compra",
            "Escribe a qué precio se compró.",
            "El precio de compra debe ser un valor en pesos, sin decimales.",
        )
        if precio <= 0:
            raise error("precio_compra", "El precio de compra debe ser mayor a $0.")
        return precio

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
    proveedor_id: uuid.UUID | None
    proveedor_nombre: str | None
    imagen_url: str


class ProveedorSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nombre: str
