"""Cliente HTTP para WhatsApp Cloud API de Meta (ADR 0002)."""

import copy
import json
import urllib.error
import urllib.request
import uuid
from dataclasses import dataclass
from typing import Any

from backend.config import get_settings

GRAPH_BASE_URL = "https://graph.facebook.com"
TIMEOUT_SEGUNDOS = 20


class ErrorWhatsApp(Exception):
    """Error al comunicarse con la WhatsApp Cloud API de Meta."""


@dataclass(frozen=True)
class ResultadoEnvioWhatsApp:
    message_id: str
    estado_entrega: str = "sent"


class ClienteWhatsApp:
    """Envía documentos PDF mediante plantillas aprobadas en la Graph API de Meta."""

    def __init__(
        self,
        access_token: str,
        phone_number_id: str,
        api_version: str = "v21.0",
    ) -> None:
        self.access_token = access_token.strip()
        self.phone_number_id = phone_number_id.strip()
        self.api_version = (api_version or "v21.0").strip()

    @property
    def esta_configurado(self) -> bool:
        return bool(self.access_token and self.phone_number_id)

    def _subir_pdf(self, pdf_bytes: bytes, nombre_archivo: str) -> str:
        boundary = f"----MagaBoundary{uuid.uuid4().hex}"
        cuerpo = (
            (
                f"--{boundary}\r\n"
                'Content-Disposition: form-data; name="messaging_product"\r\n\r\n'
                "whatsapp\r\n"
                f"--{boundary}\r\n"
                'Content-Disposition: form-data; name="type"\r\n\r\n'
                "application/pdf\r\n"
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="file"; filename="{nombre_archivo}"\r\n'
                "Content-Type: application/pdf\r\n\r\n"
            ).encode()
            + pdf_bytes
            + f"\r\n--{boundary}--\r\n".encode()
        )
        url = f"{GRAPH_BASE_URL}/{self.api_version}/{self.phone_number_id}/media"
        req = urllib.request.Request(
            url,
            data=cuerpo,
            method="POST",
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": f"multipart/form-data; boundary={boundary}",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT_SEGUNDOS) as resp:
                datos = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            detalle = err.read().decode("utf-8", errors="replace")
            raise ErrorWhatsApp(f"Meta media HTTP {err.code}: {detalle}") from err
        except OSError as err:
            raise ErrorWhatsApp(f"Error de red subiendo PDF a Meta: {err}") from err

        media_id = datos.get("id")
        if not media_id:
            raise ErrorWhatsApp("Meta no devolvió el identificador del PDF subido.")
        return str(media_id)

    def enviar_documento_plantilla(
        self,
        telefono_e164: str,
        pdf_bytes: bytes,
        nombre_archivo: str,
        plantilla: dict[str, Any],
    ) -> ResultadoEnvioWhatsApp:
        """Sube el PDF y envía el mensaje de plantilla al destinatario E.164."""
        if not self.esta_configurado:
            # En local o entornos sin credenciales de Meta (ADR 0002), simula el envío.
            return ResultadoEnvioWhatsApp(
                message_id=f"local-{uuid.uuid4()}",
                estado_entrega="sent",
            )

        media_id = self._subir_pdf(pdf_bytes, nombre_archivo)
        plantilla_con_media = copy.deepcopy(plantilla)
        for comp in plantilla_con_media.get("components", []):
            if comp.get("type") == "header":
                for param in comp.get("parameters", []):
                    if param.get("type") == "document":
                        param["document"]["id"] = media_id

        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": telefono_e164,
            "type": "template",
            "template": plantilla_con_media,
        }
        url = f"{GRAPH_BASE_URL}/{self.api_version}/{self.phone_number_id}/messages"
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT_SEGUNDOS) as resp:
                datos = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            detalle = err.read().decode("utf-8", errors="replace")
            raise ErrorWhatsApp(f"Meta messages HTTP {err.code}: {detalle}") from err
        except OSError as err:
            raise ErrorWhatsApp(f"Error de red enviando mensaje a Meta: {err}") from err

        mensajes = datos.get("messages") or []
        message_id = mensajes[0].get("id") if mensajes else None
        if not message_id:
            raise ErrorWhatsApp("Meta no devolvió el identificador del mensaje enviado.")
        return ResultadoEnvioWhatsApp(message_id=str(message_id), estado_entrega="sent")


def get_whatsapp_client() -> ClienteWhatsApp:
    settings = get_settings()
    return ClienteWhatsApp(
        access_token=settings.whatsapp_access_token,
        phone_number_id=settings.whatsapp_phone_number_id,
        api_version=settings.whatsapp_api_version,
    )
    
