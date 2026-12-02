"""Create the FastAPI app. Every route lives under /api (see docs/arquitectura.md)."""

from fastapi import APIRouter, FastAPI

from backend import __version__
from backend.routers import auth, cartera, clientes, demo, health, pedidos, productos
from backend.routers.errores import registrar_manejadores
from backend.whatsapp import webhook as whatsapp_webhook

app = FastAPI(
    title="Maga Make Up API",
    version=__version__,
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)
registrar_manejadores(app)

api = APIRouter(prefix="/api")
api.include_router(health.router)
api.include_router(auth.router)
api.include_router(clientes.router)
api.include_router(productos.router)
api.include_router(pedidos.router)
api.include_router(cartera.router)
api.include_router(demo.router)
api.include_router(whatsapp_webhook.router)

app.include_router(api)
