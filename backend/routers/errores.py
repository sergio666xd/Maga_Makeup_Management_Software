"""Convierte los errores de los servicios en respuestas con el mismo formato que FastAPI."""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from backend.servicios.errores import Conflicto, ErrorAlmacen, ErrorCampo, NoEncontrado


def registrar_manejadores(app: FastAPI) -> None:
    @app.exception_handler(ErrorCampo)
    async def error_campo(_: Request, exc: ErrorCampo) -> JSONResponse:
        # Igual que un 422 de Pydantic: el frontend lee el campo del último elemento de `loc`.
        detalle = [{"type": exc.campo, "loc": ["body", exc.campo], "msg": exc.mensaje}]
        return JSONResponse({"detail": detalle}, status_code=status.HTTP_422_UNPROCESSABLE_CONTENT)

    @app.exception_handler(Conflicto)
    async def conflicto(_: Request, exc: Conflicto) -> JSONResponse:
        cuerpo = {"detail": exc.mensaje, "campo": exc.campo}
        if exc.existente_id:
            cuerpo["existente_id"] = exc.existente_id
        return JSONResponse(cuerpo, status_code=status.HTTP_409_CONFLICT)

    @app.exception_handler(NoEncontrado)
    async def no_encontrado(_: Request, exc: NoEncontrado) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=status.HTTP_404_NOT_FOUND)

    @app.exception_handler(ErrorAlmacen)
    async def error_almacen(_: Request, exc: ErrorAlmacen) -> JSONResponse:
        return JSONResponse({"detail": str(exc)}, status_code=status.HTTP_503_SERVICE_UNAVAILABLE)
