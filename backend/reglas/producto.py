"""Reglas del producto (HU01) y de sus proveedores (sección Inventario)."""

from collections.abc import Hashable, Iterable, Sequence

TAMANO_MAX_IMAGEN = 2 * 1024 * 1024  # 2 MB
TIPOS_IMAGEN = ("image/jpeg", "image/png", "image/webp")


def vende_por_debajo_del_costo(precio_compra: int, valor_venta: int) -> bool:
    """Se avisa (sin bloquear) cuando el precio de venta es menor que el de compra."""
    return valor_venta < precio_compra


def tipo_real_de_imagen(contenido: bytes) -> str | None:
    """Reconoce JPG, PNG o WebP por sus primeros bytes; None si no es ninguno."""
    if contenido.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if contenido.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if contenido[:4] == b"RIFF" and contenido[8:12] == b"WEBP":
        return "image/webp"
    return None


# --- Inventario: varios proveedores por producto (no es HU; pedido de Sergio, 2 dic 2026) ---

SIN_PROVEEDORES = "Agrega al menos un proveedor con su precio de compra."
PROVEEDOR_REPETIDO = "Ese proveedor ya está en la lista. Cambia su precio en lugar de repetirlo."
VARIOS_SIN_PROVEEDOR = "Solo puede haber un precio sin proveedor."


def precio_compra_de_referencia(precios: Iterable[int]) -> int:
    """El más alto de los proveedores: con él se avisa si se vende por debajo del costo."""
    return max(precios)


def error_en_proveedores(proveedores: Sequence[Hashable | None]) -> str | None:
    """Un producto tiene al menos un precio, sin proveedores repetidos y con máximo un precio
    sin proveedor (`None`). Devuelve el mensaje del primer problema, o None si está bien."""
    if not proveedores:
        return SIN_PROVEEDORES
    if sum(1 for p in proveedores if p is None) > 1:
        return VARIOS_SIN_PROVEEDOR
    conocidos = [p for p in proveedores if p is not None]
    if len(set(conocidos)) != len(conocidos):
        return PROVEEDOR_REPETIDO
    return None
