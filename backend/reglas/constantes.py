"""Constantes de las reglas de negocio (docs/reglas-negocio.md). Nadie más repite estos valores."""

UMBRAL_CUOTA_INICIAL = 100_000  # RN01, inclusive (>=)
CUOTA_INICIAL_MIN = 10_000  # RN01, inclusive
CUOTA_INICIAL_MAX = 100_000  # RN01, inclusive
MIN_PRODUCTOS_ENVIO_EMPRESA = 2  # RN02 y RN03: desde 2 unidades el envío lo asume la empresa
MEDIOS_PAGO = ("efectivo", "transferencia_bancolombia", "transferencia_nequi")  # RN04

MODALIDADES_PAGO = ("contado", "credito")
MODALIDADES_ENTREGA = ("domicilio", "bodega")
