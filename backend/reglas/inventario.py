"""Reglas de inventario: disponibilidad por producto y si el pedido requiere compra (HU02)."""

import uuid
from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class ItemInventario:
    producto_id: uuid.UUID
    cantidad: int
    existencia: int


@dataclass(frozen=True)
class DisponibilidadLinea:
    producto_id: uuid.UUID
    cantidad: int
    existencia: int
    disponible: bool
    faltantes: int


def unidades_faltantes(cantidad: int, existencia: int) -> int:
    """Unidades que faltan para cubrir la cantidad pedida (0 si alcanza)."""
    existencia_actual = max(existencia, 0)
    return max(cantidad - existencia_actual, 0)


def esta_disponible(cantidad: int, existencia: int) -> bool:
    """E1: True si la existencia es mayor o igual a la cantidad pedida."""
    return unidades_faltantes(cantidad, existencia) == 0


def esta_agotado(existencia: int) -> bool:
    """E2 y consulta de inventario: un producto con existencia 0 (o menos) está agotado."""
    return existencia <= 0


def verificar_linea(producto_id: uuid.UUID, cantidad: int, existencia: int) -> DisponibilidadLinea:
    """Evalúa un producto del pedido y calcula su estado y unidades faltantes (HU02, E1 y E2)."""
    existencia_actual = max(existencia, 0)
    faltantes = unidades_faltantes(cantidad, existencia_actual)
    return DisponibilidadLinea(
        producto_id=producto_id,
        cantidad=cantidad,
        existencia=existencia_actual,
        disponible=faltantes == 0,
        faltantes=faltantes,
    )


def verificar_inventario(
    items: Iterable[ItemInventario],
) -> tuple[bool, list[DisponibilidadLinea]]:
    """Evalúa todos los productos de un pedido.

    Retorna `(requiere_compra, detalle)`:
    - E1: si todos los productos están disponibles, `requiere_compra` es `False`.
    - E2: si al menos uno tiene existencia menor a la pedida o igual a 0,
      `requiere_compra` es `True`.
    """
    detalle = [verificar_linea(item.producto_id, item.cantidad, item.existencia) for item in items]
    requiere_compra = any(not linea.disponible for linea in detalle)
    return requiere_compra, detalle
