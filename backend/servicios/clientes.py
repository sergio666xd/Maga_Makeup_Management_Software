"""Clientes (HU01): buscar por teléfono y registrar. HU11: buscar por nombre o teléfono.
Sección Clientes (sin HU, ver docs/diseno.md): listar con saldo, ver y corregir datos."""

import uuid
from collections import defaultdict

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.modelos import Cliente, Deuda
from backend.reglas.cartera import saldo_cliente
from backend.reglas.cliente import normalizar_telefono
from backend.schemas.clientes import ClienteEnLista, ClienteNuevo, ClienteSalida
from backend.servicios.errores import Conflicto, NoEncontrado

TELEFONO_DUPLICADO = "Ya hay un cliente registrado con ese teléfono."
CLIENTE_NO_EXISTE = "No hay un cliente con ese teléfono."
CLIENTE_ID_NO_EXISTE = "El cliente no existe."
DEUDA_ABIERTA = "abierta"
LIMITE_BUSQUEDA = 20


def buscar_por_telefono(session: Session, telefono: str) -> Cliente | None:
    """`telefono` ya viene normalizado (solo dígitos)."""
    return session.scalar(select(Cliente).where(Cliente.telefono == telefono))


def buscar(session: Session, texto: str) -> list[Cliente]:
    """Clientes cuyo nombre contiene `texto` o cuyo teléfono empieza por esos dígitos (HU11).

    Sin distinguir mayúsculas. Máximo `LIMITE_BUSQUEDA`, ordenados por nombre.
    """
    digitos = normalizar_telefono(texto)
    if digitos.isdigit():
        condicion = Cliente.telefono.startswith(digitos, autoescape=True)
    else:
        condicion = func.lower(Cliente.nombre).contains(texto.lower(), autoescape=True)
    consulta = select(Cliente).where(condicion).order_by(Cliente.nombre).limit(LIMITE_BUSQUEDA)
    return list(session.scalars(consulta))


def crear_cliente(session: Session, datos: ClienteNuevo) -> Cliente:
    if buscar_por_telefono(session, datos.telefono) is not None:
        raise Conflicto("telefono", TELEFONO_DUPLICADO)
    cliente = Cliente(**datos.model_dump())
    session.add(cliente)
    try:
        session.commit()
    except IntegrityError as causa:  # Dos registros al mismo tiempo con el mismo teléfono.
        session.rollback()
        raise Conflicto("telefono", TELEFONO_DUPLICADO) from causa
    return cliente


def listar_con_saldo(session: Session) -> list[ClienteEnLista]:
    """Todos los clientes por nombre, cada uno con la suma de sus deudas abiertas (RN07)."""
    saldos: dict[uuid.UUID, list[int]] = defaultdict(list)
    abiertas = select(Deuda.cliente_id, Deuda.saldo).where(Deuda.estado == DEUDA_ABIERTA)
    for cliente_id, saldo in session.execute(abiertas):
        saldos[cliente_id].append(saldo)
    clientes = session.scalars(select(Cliente).order_by(func.lower(Cliente.nombre), Cliente.id))
    return [
        ClienteEnLista(
            **ClienteSalida.model_validate(c).model_dump(),
            saldo_pendiente=saldo_cliente(saldos.get(c.id, [])),
        )
        for c in clientes
    ]


def obtener(session: Session, cliente_id: uuid.UUID) -> Cliente:
    cliente = session.get(Cliente, cliente_id)
    if cliente is None:
        raise NoEncontrado(CLIENTE_ID_NO_EXISTE)
    return cliente


def actualizar_cliente(session: Session, cliente_id: uuid.UUID, datos: ClienteNuevo) -> Cliente:
    """Corrige los datos del cliente. El teléfono puede cambiar si no es de otro cliente."""
    cliente = obtener(session, cliente_id)
    otro = buscar_por_telefono(session, datos.telefono)
    if otro is not None and otro.id != cliente.id:
        raise Conflicto("telefono", TELEFONO_DUPLICADO)
    for campo, valor in datos.model_dump().items():
        setattr(cliente, campo, valor)
    try:
        session.commit()
    except IntegrityError as causa:  # Otro cliente tomó ese teléfono al mismo tiempo.
        session.rollback()
        raise Conflicto("telefono", TELEFONO_DUPLICADO) from causa
    return cliente
