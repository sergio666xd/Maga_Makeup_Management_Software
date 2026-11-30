"""Reglas del producto (HU01)."""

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
