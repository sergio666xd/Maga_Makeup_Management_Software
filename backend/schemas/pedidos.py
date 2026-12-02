import uuid
from datetime import UTC, date, datetime, time
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from backend.reglas.constantes import MEDIOS_PAGO, MODALIDADES_ENTREGA, MODALIDADES_PAGO
from backend.reglas.pago import comprobante_valido
from backend.schemas.validacion import entero_obligatorio, error, texto_opcional

ModalidadPago = Literal["contado", "credito"]
ModalidadEntrega = Literal["domicilio", "bodega"]
MedioPago = Literal["efectivo", "transferencia_bancolombia", "transferencia_nequi"]

MENSAJES = {
    "cliente_id": "Selecciona un cliente.",
    "lineas": "Agrega al menos un producto.",
    "producto_id": "Elige el producto.",
    "cantidad": "La cantidad debe ser mayor a 0.",
    "modalidad_pago": "Elige la modalidad de pago: contado o crédito.",
    "modalidad_entrega": "Elige domicilio o recoger en bodega.",
    "valor": "El valor del pago debe ser mayor a 0.",
    "fecha": "Elige la fecha del pago.",
    "medio": "Elige un medio de pago válido.",
    "comprobante": "Escribe el número de comprobante de la transferencia.",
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


class PagoContadoNuevo(BaseModel):
    """Datos para registrar el pago de un pedido de contado (HU09, RN04)."""

    valor: int = Field(None, validate_default=True)
    fecha: datetime = Field(None, validate_default=True)
    medio: MedioPago = Field(None, validate_default=True)
    comprobante: str | None = None

    @field_validator("valor", mode="before")
    @classmethod
    def check_valor(cls, valor: Any) -> int:
        monto = entero_obligatorio(
            valor, "valor", MENSAJES["valor"], "El valor del pago debe ser un número entero."
        )
        if monto <= 0:
            raise error("valor", MENSAJES["valor"])
        return monto

    @field_validator("fecha", mode="before")
    @classmethod
    def check_fecha(cls, valor: Any) -> datetime:
        if valor is None or valor == "":
            raise error("fecha", MENSAJES["fecha"])
        if isinstance(valor, datetime):
            return valor if valor.tzinfo else valor.replace(tzinfo=UTC)
        if isinstance(valor, date):
            return datetime.combine(valor, time(12, 0), tzinfo=UTC)
        if isinstance(valor, str):
            texto = valor.strip()
            if not texto:
                raise error("fecha", MENSAJES["fecha"])
            try:
                if len(texto) == 10:
                    fecha_solo = date.fromisoformat(texto)
                    return datetime.combine(fecha_solo, time(12, 0), tzinfo=UTC)
                fecha_dt = datetime.fromisoformat(texto)
                return fecha_dt if fecha_dt.tzinfo else fecha_dt.replace(tzinfo=UTC)
            except ValueError as causa:
                raise error("fecha", MENSAJES["fecha"]) from causa
        raise error("fecha", MENSAJES["fecha"])

    @field_validator("medio", mode="before")
    @classmethod
    def check_medio(cls, valor: Any) -> str:
        if valor not in MEDIOS_PAGO:
            raise error("medio", MENSAJES["medio"])
        return valor

    @field_validator("comprobante", mode="before")
    @classmethod
    def check_comprobante_texto(cls, valor: Any) -> str | None:
        return texto_opcional(valor)

    @model_validator(mode="after")
    def check_comprobante_transferencia(self) -> "PagoContadoNuevo":
        if not comprobante_valido(self.medio, self.comprobante):
            raise error("comprobante", MENSAJES["comprobante"])
        return self


class PagoSalida(BaseModel):
    id: uuid.UUID
    tipo: Literal["cuota_inicial", "contado"]
    valor: int
    fecha: datetime
    medio: MedioPago
    comprobante: str | None


class LineaCalculada(BaseModel):
    producto_id: uuid.UUID
    cantidad: int
    valor_unitario: int
    subtotal: int
    existencia: int
    disponible: bool
    faltantes: int


class CalculoPedido(BaseModel):
    """Total del pedido, cuota inicial (HU03, RN01) y disponibilidad de inventario (HU02).

    `requiere_cuota_inicial` es `null` mientras no se haya elegido la modalidad de pago.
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
    # En pedidos siempre se llenan (HU02); quedan en None al reutilizarse en cartera (HU10/HU11).
    existencia: int | None = None
    disponible: bool | None = None
    faltantes: int | None = None


class PedidoSalida(BaseModel):
    id: uuid.UUID
    consecutivo: int
    cliente: ClienteResumen
    modalidad_pago: ModalidadPago
    estado: str
    estado_pago: str | None
    pago_contado: PagoSalida | None = None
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
