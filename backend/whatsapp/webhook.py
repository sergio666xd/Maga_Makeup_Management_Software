"""Webhook de WhatsApp Cloud API de Meta (ADR 0002): verificación y estados de entrega."""

import hashlib
import hmac
import json
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.config import get_settings
from backend.db import get_session
from backend.modelos import EnvioEstadoCuenta

router = APIRouter(prefix="/whatsapp", tags=["whatsapp"])

ESTADOS_VALIDOS = {"sent", "delivered", "read", "failed"}


@router.get("/webhook")
def verificar_webhook(
    hub_mode: Annotated[str | None, Query(alias="hub.mode")] = None,
    hub_verify_token: Annotated[str | None, Query(alias="hub.verify_token")] = None,
    hub_challenge: Annotated[str | None, Query(alias="hub.challenge")] = None,
) -> Response:
    """Responde el reto de suscripción de Meta usando WHATSAPP_VERIFY_TOKEN (ADR 0002)."""
    settings = get_settings()
    if (
        hub_mode == "subscribe"
        and settings.whatsapp_verify_token
        and hub_verify_token
        and hmac.compare_digest(hub_verify_token, settings.whatsapp_verify_token)
    ):
        return Response(content=hub_challenge or "", media_type="text/plain")
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Token inválido.")


def _firma_valida(cuerpo: bytes, firma_header: str | None, app_secret: str) -> bool:
    if not app_secret:
        return True
    if not firma_header or not firma_header.startswith("sha256="):
        return False
    esperada = hmac.new(app_secret.encode("utf-8"), cuerpo, hashlib.sha256).hexdigest()
    recibida = firma_header.removeprefix("sha256=")
    return hmac.compare_digest(esperada, recibida)


@router.post("/webhook")
async def recibir_webhook(
    request: Request,
    session: Annotated[Session, Depends(get_session)],
    x_hub_signature_256: Annotated[str | None, Header()] = None,
) -> dict[str, str]:
    """Actualiza `estado_entrega` en `envios_estado_cuenta` según las notificaciones de Meta."""
    settings = get_settings()
    cuerpo = await request.body()
    if not _firma_valida(cuerpo, x_hub_signature_256, settings.whatsapp_app_secret):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Firma inválida.")

    try:
        payload: dict[str, Any] = json.loads(cuerpo.decode("utf-8"))
    except ValueError:
        return {"status": "ignored"}

    actualizado = False
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value") or {}
            for st in value.get("statuses", []):
                msg_id = st.get("id")
                nuevo_estado = st.get("status")
                if not msg_id or nuevo_estado not in ESTADOS_VALIDOS:
                    continue
                envio = session.scalar(
                    select(EnvioEstadoCuenta).where(
                        EnvioEstadoCuenta.whatsapp_message_id == msg_id
                    )
                )
                if envio is not None:
                    envio.estado_entrega = nuevo_estado
                    actualizado = True

    if actualizado:
        session.commit()
    return {"status": "ok"}