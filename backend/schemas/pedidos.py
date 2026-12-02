import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

from backend.reglas.constantes import MODALIDADES_ENTREGA, MODALIDADES_PAGO
from backend.schemas.validacion import entero_obligatorio, error, texto_opcional

ModalidadPago = Literal["contado", "credito"]
ModalidadEntrega = Literal["domicilio", "bodega"]

MENSAJES = {
    "cliente_id": "Selecciona un cliente.",
    "lineas": "Agrega al menos un producto.",
    "producto_id": "Elige el producto.",
    "cantidad": "La cantidad debe ser mayor a 0.",
    "modalidad_pago": "Elige la modalidad de pago: contado o crédito.",
    "modalidad_entrega": "Elige domicilio o recoger en bodega.",
}


def _uuid_obligatorio(valor: Any, campo: str) -> uuid.UUID:
    if valor is None or valor == "":
        raise error(campo, MENSAJES[campo])
    try:
        return valor if isinstance(valor, uuid.UUID) else uuid.UUID(str(valor))
    except ValueError as causa:
        raise error(campo, MENSAJES[campo]) from causa


class LineaNueva(BaseModel):
    producto_id: uuid.UUID = Field(None, validate_default=True)
    cantidad: int = Field(None, validate_default=True)

    @field_validator("producto_id", mode="before")
    @classmethod
    def check_producto(cls, valor: Any) -> uuid.UUID:
        return _uuid_obligatorio(valor, "producto_id")

    @field_validator("cantidad", mode="before")
    @classmethod
    def check_cantidad(cls, valor: Any) -> int:
        cantidad = entero_obligatorio(
            valor, "cantidad", MENSAJES["cantidad"], "La cantidad debe ser un número entero."
        )
        if cantidad <= 0:
            raise error("cantidad", MENSAJES["cantidad"])
        return cantidad


class PedidoNuevo(BaseModel):
    """Datos para registrar un pedido (HU01, E1 y E2). El total lo calcula el backend."""

    cliente_id: uuid.UUID = Field(None, validate_default=True)
    modalidad_pago: ModalidadPago = Field(None, validate_default=True)
    lineas: list[LineaNueva] = Field(None, validate_default=True)
    modalidad_entrega: ModalidadEntrega | None = None
    direccion_entrega: str | None = None
    fecha_entrega_acordada: datetime | None = None

    @field_validator("cliente_id", mode="before")
    @classmethod
    def check_cliente(cls, valor: Any) -> uuid.UUID:
        return _uuid_obligatorio(valor, "cliente_id")

    @field_validator("modalidad_pago", mode="before")
    @classmethod
    def check_modalidad_pago(cls, valor: Any) -> str:
        if valor not in MODALIDADES_PAGO:
            raise error("modalidad_pago", MENSAJES["modalidad_pago"])
        return valor

    @field_validator("lineas", mode="before")
    @classmethod
    def check_lineas(cls, valor: Any) -> Any:
        if not valor or not isinstance(valor, list):
            raise error("lineas", MENSAJES["lineas"])
        return valor

    @field_validator("modalidad_entrega", mode="before")
    @classmethod
    def check_modalidad_entrega(cls, valor: Any) -> str | None:
        if valor in (None, ""):
            return None
        if valor not in MODALIDADES_ENTREGA:
            raise error("modalidad_entrega", MENSAJES["modalidad_entrega"])
        return valor

    @field_validator("direccion_entrega", mode="before")
    @classmethod
    def check_direccion(cls, valor: Any) -> str | None:
        return texto_opcional(valor)


class PedidoParaCalcular(BaseModel):
    """Pedido en armado, para calcular su total y si requiere cuota inicial (HU03). No se guarda.

    La modalidad de pago es opcional: mientras no se elija, no se sabe si hay cuota inicial.
    """

    lineas: list[LineaNueva] = Field(None, validate_default=True)
    modalidad_pago: ModalidadPago | None = None

    @field_validator("lineas", mode="before")
    @classmethod
    def check_lineas(cls, valor: Any) -> Any:
        if not valor or not isinstance(valor, list):
            raise error("lineas", MENSAJES["lineas"])
        return valor

    @field_validator("modalidad_pago", mode="before")
    @classmethod
    def check_modalidad_pago(cls, valor: Any) -> str | None:
        if valor in (None, ""):
            return None
        if valor not in MODALIDADES_PAGO:
            raise error("modalidad_pago", MENSAJES["modalidad_pago"])
        return valor


class LineaCalculada(BaseModel):
    producto_id: uuid.UUID
    cantidad: int
    valor_unitario: int
    subtotal: int
    # HU02: existencia actual del producto, si alcanza y cuántas unidades faltan.
    existencia: int
    disponible: bool
    faltantes: int


class CalculoPedido(BaseModel):
    """Total del pedido y si requiere cuota inicial (HU03, RN01).

    `requiere_cuota_inicial` es `null` mientras no se haya elegido la modalidad de pago.
    `requiere_compra` dice si algún producto no alcanza con la existencia actual (HU02).
    """

    lineas: list[LineaCalculada]
    total: int
    requiere_cuota_inicial: bool | None
    requiere_compra: bool


class ClienteResumen(BaseModel):
    id: uuid.UUID
    nombre: str
    telefono: str


class LineaSalida(BaseModel):
    producto_id: uuid.UUID
    nombre: str
    marca: str
    peso: str | None
    cantidad: int
    valor_unitario: int
    subtotal: int
    # HU02: lo verificado al guardar el pedido. Null en pedidos anteriores a HU02 y en cartera.
    existencia_al_registrar: int | None = None
    disponible: bool | None = None
    faltantes: int | None = None


class PedidoSalida(BaseModel):
    id: uuid.UUID
    consecutivo: int
    cliente: ClienteResumen
    modalidad_pago: ModalidadPago
    estado: str
    estado_pago: str | None
    total: int
    requiere_cuota_inicial: bool
    requiere_compra: bool
    modalidad_entrega: ModalidadEntrega | None
    direccion_entrega: str | None
    fecha_entrega_acordada: datetime | None
    creado_en: datetime
    lineas: list[LineaSalida]


class PedidoEnLista(BaseModel):
    id: uuid.UUID
    consecutivo: int
    cliente: ClienteResumen
    modalidad_pago: ModalidadPago
    estado: str
    estado_pago: str | None
    total: int
    requiere_compra: bool
    cantidad_productos: int
    creado_en: datetime
