import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.reglas.cliente import normalizar_telefono, telefono_valido
from backend.schemas.validacion import error, texto_obligatorio, texto_opcional

TELEFONO_OBLIGATORIO = "El teléfono es obligatorio."
TELEFONO_INVALIDO = "Escribe un celular de 10 dígitos que empiece por 3."


def validar_telefono(valor: Any) -> str:
    telefono = texto_obligatorio(valor, "telefono", TELEFONO_OBLIGATORIO)
    telefono = normalizar_telefono(telefono)
    if not telefono_valido(telefono):
        raise error("telefono", TELEFONO_INVALIDO)
    return telefono


class ClienteNuevo(BaseModel):
    """Datos para registrar un cliente (HU01, escenarios E3 y E4). La sección Clientes usa los
    mismos datos y validaciones para corregirlos (`PUT /api/clientes/{id}`)."""

    nombre: str = Field(None, validate_default=True)
    telefono: str = Field(None, validate_default=True)
    direccion_trabajo: str = Field(None, validate_default=True)
    direccion_residencia: str = Field(None, validate_default=True)
    numero_local: str | None = None
    acepta_whatsapp: bool = False

    @field_validator("nombre", mode="before")
    @classmethod
    def check_nombre(cls, valor: Any) -> str:
        return texto_obligatorio(valor, "nombre", "Escribe el nombre del cliente.")

    @field_validator("telefono", mode="before")
    @classmethod
    def check_telefono(cls, valor: Any) -> str:
        return validar_telefono(valor)

    @field_validator("direccion_trabajo", mode="before")
    @classmethod
    def check_direccion_trabajo(cls, valor: Any) -> str:
        return texto_obligatorio(valor, "direccion_trabajo", "Escribe la dirección de trabajo.")

    @field_validator("direccion_residencia", mode="before")
    @classmethod
    def check_direccion_residencia(cls, valor: Any) -> str:
        return texto_obligatorio(
            valor, "direccion_residencia", "Escribe la dirección de residencia."
        )

    @field_validator("numero_local", mode="before")
    @classmethod
    def check_numero_local(cls, valor: Any) -> str | None:
        return texto_opcional(valor)


class ClienteSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nombre: str
    telefono: str
    direccion_trabajo: str
    direccion_residencia: str
    numero_local: str | None
    acepta_whatsapp: bool


class ClienteEnLista(ClienteSalida):
    """Fila de la sección Clientes: los datos del cliente y su saldo pendiente (RN07)."""

    saldo_pendiente: int
