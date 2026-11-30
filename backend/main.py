"""Create the FastAPI app. Every route lives under /api (see docs/arquitectura.md)."""

from fastapi import APIRouter, FastAPI

from backend import __version__
from backend.routers import auth, health

app = FastAPI(
    title="Maga Make Up API",
    version=__version__,
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)

api = APIRouter(prefix="/api")
api.include_router(health.router)
api.include_router(auth.router)

app.include_router(api)
