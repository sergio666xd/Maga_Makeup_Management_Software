"""Health check: confirms the API is deployed and responding."""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from backend import __version__

router = APIRouter(tags=["health"])


class Health(BaseModel):
    status: Literal["ok"]
    service: str
    version: str


@router.get("/health", response_model=Health)
def health() -> Health:
    return Health(status="ok", service="maga-makeup-api", version=__version__)
