"""HU12 · Enviar estado de cuenta por WhatsApp: E1 a E4, registro de envío y webhook."""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.main import app
from backend.modelos import Cliente, DetallePedido, Deuda, EnvioEstadoCuenta, Pedido, Producto
from backend.servicios.cartera import al_cambiar_estado
from backend.whatsapp.cliente import ClienteWhatsApp, ResultadoEnvioWhatsApp, get_whatsapp_client

HACE_UNA_SEMANA = datetime(2026, 11, 24, 15, 30, tzinfo=UTC)


def _pedido(
    db: Session,
    cliente: Cliente,
    lineas: list[tuple[Producto, int]],
    creado_en: datetime,
    estado: str = "despachado",
) -> Pedido:
    pedido = Pedido(
        cliente_id=cliente.id,
        modalidad_pago="credito",
        estado=estado,
        total=sum(p.valor_venta * c for p, c in lineas),
        creado_en=creado_en,
        detalle=[
            DetallePedido(producto_id=p.id, cantidad=c, valor_unitario=p.valor_venta)
            for p, c in lineas
        ],
    )
    db.add(pedido)
    db.commit()
    db.refresh(pedido)
    return pedido


def _crear_deuda_abierta(db: Session, cliente: Cliente, productos: list[Producto]) -> Deuda:
    labial, _ = productos
    pedido = _pedido(db, cliente, [(labial, 2)], creado_en=HACE_UNA_SEMANA)
    deuda = al_cambiar_estado(db, pedido, "entregado")
    db.commit()
    assert deuda is not None
    return deuda


def _nuevo_cliente(db: Session, nombre: str, telefono: str) -> Cliente:
    c = Cliente(
        id=uuid.uuid4(),
        nombre=nombre,
        telefono=telefono,
        direccion_trabajo="CC Monterrey, local 12",
        direccion_residencia="Calle 50 # 30-10",
        acepta_whatsapp=True,
    )
    db.add(c)
    db.commit()
    return c


class _EspiaWhatsApp(ClienteWhatsApp):
    """Doble de prueba que registra los envíos sin llamar a Meta (ADR 0002)."""

    def __init__(self) -> None:
        super().__init__(access_token="", phone_number_id="")
        self.envios: list[dict[str, Any]] = []

    def enviar_documento_plantilla(
        self,
        telefono_e164: str,
        pdf_bytes: bytes,
        nombre_archivo: str,
        plantilla: dict[str, Any],
    ) -> ResultadoEnvioWhatsApp:
        msg_id = f"wamid.test.{len(self.envios) + 1}"
        self.envios.append(
            {
                "telefono": telefono_e164,
                "pdf": pdf_bytes,
                "archivo": nombre_archivo,
                "plantilla": plantilla["name"],
            }
        )
        return ResultadoEnvioWhatsApp(message_id=msg_id, estado_entrega="sent")


# --- E1 y E4 · Envío quincenal (solo clientes con saldo > $0) ------------------------------


def test_hu12_e1_y_e4_envio_quincenal_envia_pdf_solo_a_clientes_con_saldo(
    contador: TestClient, db: Session, cliente: Cliente, productos: list[Producto]
):
    espia = _EspiaWhatsApp()
    app.dependency_overrides[get_whatsapp_client] = lambda: espia
    try:
        # 1. Laura Gómez con saldo pendiente ($50.000)
        _crear_deuda_abierta(db, cliente, productos)

        # 2. Sofía Pérez con saldo pendiente ($50.000)
        sofia = _nuevo_cliente(db, "Sofía Pérez", "3012223344")
        _crear_deuda_abierta(db, sofia, productos)

        # 3. Camila al día (deuda cerrada en $0) -> E4: no debe recibir envío
        camila = _nuevo_cliente(db, "Camila Ortiz", "3023334455")
        labial, _ = productos
        pedido_cerrado = _pedido(db, camila, [(labial, 1)], HACE_UNA_SEMANA, estado="cerrado")
        db.add(
            Deuda(
                pedido_id=pedido_cerrado.id,
                cliente_id=camila.id,
                valor_total=25_000,
                saldo=0,
                estado="cerrada",
                cerrada_en=HACE_UNA_SEMANA + timedelta(days=2),
            )
        )
        db.commit()

        # 4. Valentina sin movimientos -> E4: no debe recibir envío
        valentina = _nuevo_cliente(db, "Valentina Díaz", "3034445566")

        respuesta = contador.post("/api/cartera/enviar-estados-cuenta")
    finally:
        app.dependency_overrides.pop(get_whatsapp_client, None)

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["enviados"] == 2
    assert datos["omitidos_al_dia"] == 2
    assert datos["fallidos"] == 0
    assert len(datos["detalles"]) == 2

    # Se enviaron exactamente 2 PDFs reales a los números E.164 de Laura y Sofía
    assert len(espia.envios) == 2
    assert {e["telefono"] for e in espia.envios} == {"573005550112", "573012223344"}
    assert all(e["pdf"].startswith(b"%PDF-") for e in espia.envios)
    assert all(e["plantilla"] == "estado_cuenta_quincenal" for e in espia.envios)

    # E4: Camila y Valentina no tienen registros en envios_estado_cuenta
    ids_enviados = {d["cliente_id"] for d in datos["detalles"]}
    assert str(camila.id) not in ids_enviados
    assert str(valentina.id) not in ids_enviados


# --- E2 · Envío a un cliente individual ----------------------------------------------------


def test_hu12_e2_envio_individual_a_cliente_con_saldo(
    contador: TestClient, db: Session, cliente: Cliente, productos: list[Producto]
):
    espia = _EspiaWhatsApp()
    app.dependency_overrides[get_whatsapp_client] = lambda: espia
    try:
        _crear_deuda_abierta(db, cliente, productos)
        respuesta = contador.post(f"/api/clientes/{cliente.id}/estado-de-cuenta/enviar")
    finally:
        app.dependency_overrides.pop(get_whatsapp_client, None)

    assert respuesta.status_code == 200
    envio = respuesta.json()
    assert envio["cliente_id"] == str(cliente.id)
    assert envio["cliente_telefono"] == "3005550112"
    assert envio["saldo_enviado"] == 50_000
    assert envio["estado_entrega"] == "sent"
    assert envio["whatsapp_message_id"] == "wamid.test.1"

    assert len(espia.envios) == 1
    assert espia.envios[0]["telefono"] == "573005550112"
    assert espia.envios[0]["pdf"].startswith(b"%PDF-")
    assert espia.envios[0]["plantilla"] == "estado_cuenta_actualizado"


def test_hu12_e4_envio_individual_a_cliente_al_dia_responde_409(
    contador: TestClient, cliente: Cliente
):
    respuesta = contador.post(f"/api/clientes/{cliente.id}/estado-de-cuenta/enviar")

    assert respuesta.status_code == 409
    assert respuesta.json() == {
        "detail": "El cliente está al día: no tiene saldo pendiente para enviar.",
        "campo": "cliente",
    }


# --- E3 · Registro del envío y fecha del último envío al consultar el cliente --------------


def test_hu12_e3_muestra_fecha_ultimo_envio_al_consultar_cliente(
    contador: TestClient, db: Session, cliente: Cliente, productos: list[Producto]
):
    _crear_deuda_abierta(db, cliente, productos)

    # Antes del envío: sin fecha registrada
    antes = contador.get(f"/api/clientes/{cliente.id}").json()
    assert antes["ultimo_envio_estado_cuenta"] is None

    envio = contador.post(f"/api/clientes/{cliente.id}/estado-de-cuenta/enviar").json()

    # Al consultar el cliente por ID, por teléfono y en su estado de cuenta aparece la fecha
    por_id = contador.get(f"/api/clientes/{cliente.id}").json()
    por_tel = contador.get("/api/clientes", params={"telefono": cliente.telefono}).json()
    estado_cuenta = contador.get(f"/api/clientes/{cliente.id}/estado-de-cuenta").json()

    assert por_id["ultimo_envio_estado_cuenta"] is not None
    assert por_tel["ultimo_envio_estado_cuenta"] == por_id["ultimo_envio_estado_cuenta"]
    assert estado_cuenta["ultimo_envio"] == por_id["ultimo_envio_estado_cuenta"]

    # Webhook de Meta actualiza el estado de entrega de 'sent' a 'delivered'
    webhook_resp = contador.post(
        "/api/whatsapp/webhook",
        json={
            "entry": [
                {
                    "changes": [
                        {
                            "value": {
                                "statuses": [
                                    {
                                        "id": envio["whatsapp_message_id"],
                                        "status": "delivered",
                                    }
                                ]
                            }
                        }
                    ]
                }
            ]
        },
    )
    assert webhook_resp.status_code == 200
    registro = db.scalar(
        select(EnvioEstadoCuenta).where(
            EnvioEstadoCuenta.whatsapp_message_id == envio["whatsapp_message_id"]
        )
    )
    assert registro is not None
    assert registro.estado_entrega == "delivered"


# --- Casos límite --------------------------------------------------------------------------


def test_hu12_cliente_inexistente_responde_404(contador: TestClient):
    respuesta = contador.post(f"/api/clientes/{uuid.uuid4()}/estado-de-cuenta/enviar")
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "El cliente no existe."}


def test_hu12_sin_sesion_responde_401(client: TestClient, almacen, cliente: Cliente):
    assert client.post("/api/cartera/enviar-estados-cuenta").status_code == 401
    assert client.post(f"/api/clientes/{cliente.id}/estado-de-cuenta/enviar").status_code == 401

