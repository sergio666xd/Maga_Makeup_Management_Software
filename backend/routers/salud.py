"""Endpoint de salud: confirma que la API está desplegada y responde."""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from backend import __version__

router = APIRouter(tags=["salud"])


class Salud(BaseModel):
    estado: Literal["ok"]
    servicio: str
    version: str


@router.get("/salud", response_model=Salud)
def salud() -> Salud:
    return Salud(estado="ok", servicio="maga-makeup-api", version=__version__)
