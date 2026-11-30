"""Imágenes de los productos.

- Con `SUPABASE_URL` y `SUPABASE_SERVICE_ROLE_KEY`: bucket privado `productos` de Supabase
  Storage (lo crea la migración 20261130020000_hu01_pedidos.sql). Es lo que usa Vercel.
- Sin ellas, en local: una carpeta del disco (`IMAGENES_DIR`, por defecto `.local/imagenes`).
- Las pruebas usan un doble en memoria.

El bucket es privado: el navegador pide cada imagen a `GET /api/productos/{id}/imagen`, que
exige sesión. Se usa urllib (biblioteca estándar) para no agregar dependencias.
"""

import contextlib
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Protocol

from backend.config import get_settings
from backend.servicios.errores import ErrorAlmacen

BUCKET = "productos"
TIMEOUT_SEGUNDOS = 15

ERROR_GUARDAR = "No pudimos guardar la imagen. Inténtalo de nuevo en unos minutos."
ERROR_LEER = "No pudimos cargar la imagen del producto."
FALTA_CONFIGURAR = (
    "Falta configurar el almacenamiento de imágenes (SUPABASE_URL y SUPABASE_SERVICE_ROLE_KEY)."
)


class AlmacenImagenes(Protocol):
    def subir(self, ruta: str, contenido: bytes, tipo: str) -> None: ...

    def descargar(self, ruta: str) -> bytes: ...

    def borrar(self, ruta: str) -> None: ...


class AlmacenSupabase:
    def __init__(self, url: str, llave: str, bucket: str = BUCKET):
        self._base = url.rstrip("/") + "/storage/v1/object"
        self._llave = llave
        self._bucket = bucket

    def _pedir(self, metodo: str, ruta: str, cuerpo: bytes | None = None, tipo: str = "") -> bytes:
        url = f"{self._base}/{urllib.parse.quote(ruta)}"
        cabeceras = {"Authorization": f"Bearer {self._llave}", "apikey": self._llave}
        if tipo:
            cabeceras["Content-Type"] = tipo
        solicitud = urllib.request.Request(url, data=cuerpo, method=metodo, headers=cabeceras)
        with urllib.request.urlopen(solicitud, timeout=TIMEOUT_SEGUNDOS) as respuesta:  # noqa: S310
            return respuesta.read()

    def subir(self, ruta: str, contenido: bytes, tipo: str) -> None:
        try:
            self._pedir("POST", f"{self._bucket}/{ruta}", contenido, tipo)
        except (urllib.error.URLError, TimeoutError) as causa:
            raise ErrorAlmacen(ERROR_GUARDAR) from causa

    def descargar(self, ruta: str) -> bytes:
        try:
            return self._pedir("GET", f"authenticated/{self._bucket}/{ruta}")
        except (urllib.error.URLError, TimeoutError) as causa:
            raise ErrorAlmacen(ERROR_LEER) from causa

    def borrar(self, ruta: str) -> None:
        # Solo se usa para limpiar; si falla, queda un archivo huérfano.
        with contextlib.suppress(urllib.error.URLError, TimeoutError):
            self._pedir("DELETE", f"{self._bucket}/{ruta}")


class AlmacenLocal:
    """Solo para desarrollo local, cuando no hay Supabase Storage."""

    def __init__(self, carpeta: str):
        self._carpeta = Path(carpeta)

    def _archivo(self, ruta: str) -> Path:
        archivo = (self._carpeta / ruta).resolve()
        if self._carpeta.resolve() not in archivo.parents:
            raise ErrorAlmacen(ERROR_LEER)
        return archivo

    def subir(self, ruta: str, contenido: bytes, tipo: str) -> None:
        archivo = self._archivo(ruta)
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_bytes(contenido)

    def descargar(self, ruta: str) -> bytes:
        try:
            return self._archivo(ruta).read_bytes()
        except OSError as causa:
            raise ErrorAlmacen(ERROR_LEER) from causa

    def borrar(self, ruta: str) -> None:
        self._archivo(ruta).unlink(missing_ok=True)


def get_almacen_imagenes() -> AlmacenImagenes:
    """Dependencia de FastAPI. Las pruebas la reemplazan por un doble en memoria."""
    settings = get_settings()
    if settings.supabase_url and settings.supabase_service_role_key:
        return AlmacenSupabase(settings.supabase_url, settings.supabase_service_role_key)
    if os.environ.get("VERCEL"):
        # En Vercel el disco es de solo lectura: sin Supabase Storage no hay dónde guardar.
        raise ErrorAlmacen(FALTA_CONFIGURAR)
    return AlmacenLocal(settings.imagenes_dir)
