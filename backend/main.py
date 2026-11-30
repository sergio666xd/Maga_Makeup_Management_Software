"""Crea la app de FastAPI. Todas las rutas cuelgan de /api (ver docs/arquitectura.md)."""

from fastapi import APIRouter, FastAPI

from backend import __version__
from backend.routers import salud

app = FastAPI(
    title="Maga Make Up API",
    version=__version__,
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)

api = APIRouter(prefix="/api")
api.include_router(salud.router)

app.include_router(api)
