"""Errores de los servicios. `backend/routers/errores.py` los convierte en respuestas HTTP."""


class ErrorCampo(Exception):
    """Dato inválido que solo se descubre con la base de datos (422 con el campo)."""

    def __init__(self, campo: str, mensaje: str):
        super().__init__(mensaje)
        self.campo = campo
        self.mensaje = mensaje


class Conflicto(Exception):
    """Registro duplicado, p. ej. un teléfono de cliente que ya existe (409)."""

    def __init__(self, campo: str, mensaje: str):
        super().__init__(mensaje)
        self.campo = campo
        self.mensaje = mensaje


class NoEncontrado(Exception):
    """El registro pedido no existe (404)."""


class ErrorAlmacen(Exception):
    """No se pudo guardar o leer una imagen en el almacenamiento (503)."""
