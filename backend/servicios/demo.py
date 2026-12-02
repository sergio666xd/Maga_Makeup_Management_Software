"""Datos de demostración del sprint 1 (no es una HU; ver docs/arquitectura.md, "Demostración").

HU10 y HU11 dependen de cambios de estado que llegan en el sprint 2 (HU04: Cuota Inicial
Abonada, HU08: Entregado) y del cierre de deudas del sprint 3 (HU14, HU16). Para mostrarlas en el
despliegue, este servicio crea clientes, productos y pedidos de muestra (sin etiqueta visible: se
reconocen por los teléfonos 399 000 000x y por la ruta de imagen `demo/`) y los lleva a esos estados
con el código real de cada HU:

- Total, estado inicial y cuota: reglas de HU01 y HU03 (`backend/reglas/pedido.py`).
- Deuda: `al_cambiar_estado` de HU10, el mismo punto único que usarán HU04 y HU08.
- Lo único simulado: asignar la cuota inicial y el envío (HU04, HU08) y cerrar en $0 la deuda de
  un cliente (HU14, HU16), para mostrar el estado de cuenta "al día" (HU11, E3).

Todo se crea en una sola transacción, y `borrar_demo` quita solo lo marcado como demostración.
Cuando HU04, HU08, HU14 y HU16 estén en `main`, este módulo se puede borrar.
"""

import struct
import uuid
import zlib
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from backend.modelos import (
    Cliente,
    DetallePedido,
    Deuda,
    Pedido,
    Producto,
    ProductoProveedor,
    User,
)
from backend.reglas.pedido import (
    LineaPedido,
    calcular_total,
    estado_inicial,
    estado_pago_inicial,
)
from backend.servicios.cartera import al_cambiar_estado
from backend.servicios.errores import Conflicto
from backend.servicios.imagenes import AlmacenImagenes

RUTA_IMAGEN = "demo/"  # así se reconocen los productos de demostración
YA_CARGADA = "Los datos de demostración ya están cargados. Bórralos antes de cargarlos de nuevo."
TELEFONO_OCUPADO = "Ya hay un cliente real con un teléfono de demostración (399 000 000x)."


@dataclass(frozen=True)
class _ClienteDemo:
    clave: str
    nombre: str
    telefono: str
    direccion_trabajo: str
    direccion_residencia: str
    numero_local: str | None


@dataclass(frozen=True)
class _ProductoDemo:
    clave: str
    nombre: str
    marca: str
    peso: str
    precio_compra: int
    valor_venta: int


CLIENTES = (
    _ClienteDemo(
        "laura", "Laura Gómez", "3990000001", "CC Monterrey, piso 2", "Calle 10 # 43-20", "214"
    ),
    _ClienteDemo(
        "camila",
        "Camila Restrepo",
        "3990000002",
        "CC Unicentro, pasillo 3",
        "Carrera 70 # 1-10",
        "120",
    ),
    _ClienteDemo(
        "valentina", "Valentina Ríos", "3990000003", "CC Palacio Nacional", "Calle 50 # 80-15", None
    ),
)
TELEFONOS = tuple(c.telefono for c in CLIENTES)
# Antes los nombres llevaban "Demo · "; se aceptan también para poder borrar una demo vieja.
NOMBRES = tuple(c.nombre for c in CLIENTES) + tuple("Demo · " + c.nombre for c in CLIENTES)

PRODUCTOS = (
    _ProductoDemo("labial", "Labial mate", "Marca A", "4 g", 12_000, 25_000),
    _ProductoDemo("base", "Base líquida", "Marca B", "30 ml", 30_000, 55_000),
    _ProductoDemo("polvo", "Polvo compacto", "Marca B", "10 g", 20_000, 38_000),
)


@dataclass(frozen=True)
class _PedidoDemo:
    """Un pedido de la demostración y hasta dónde llega su ciclo."""

    cliente: str
    lineas: tuple[tuple[str, int], ...]
    modalidad_pago: str
    dias_atras: int
    escenario: str
    cuota_inicial: int | None = None  # la fija HU04
    costo_envio: int | None = None  # lo fija HU08
    llegar_a: str | None = None  # estado final con al_cambiar_estado (HU04, HU08)
    cerrar_deuda: bool = False  # simula HU14 + HU16


PEDIDOS = (
    _PedidoDemo(
        "laura",
        (("labial", 1),),
        "credito",
        9,
        "Crédito < $100.000 entregado, envío a cargo del cliente: deuda de $33.000 (HU10 E1, RN03)",
        costo_envio=8_000,
        llegar_a="entregado",
    ),
    _PedidoDemo(
        "laura",
        (("base", 2), ("polvo", 1)),
        "credito",
        6,
        "Crédito desde $100.000 con cuota de $30.000 pagada: deuda por $118.000 (HU03, HU10 E2)",
        cuota_inicial=30_000,
        llegar_a="cuota_inicial_abonada",
    ),
    _PedidoDemo(
        "laura",
        (("labial", 1),),
        "contado",
        4,
        "Contado: nunca genera deuda ni sale en el estado de cuenta (HU10 E4)",
    ),
    _PedidoDemo(
        "camila",
        (("labial", 1), ("polvo", 1)),
        "credito",
        20,
        "Crédito entregado y deuda pagada en $0: estado de cuenta al día (HU11 E3)",
        llegar_a="entregado",
        cerrar_deuda=True,
    ),
    _PedidoDemo(
        "valentina",
        (("base", 1),),
        "credito",
        2,
        "Crédito registrado sin entregar: todavía no hay deuda, sin movimientos (HU11 E4)",
    ),
)


@dataclass(frozen=True)
class ClienteCargado:
    id: uuid.UUID
    nombre: str
    telefono: str


@dataclass(frozen=True)
class ResultadoDemo:
    clientes: list[ClienteCargado]
    pedidos: int
    deudas: int
    escenarios: list[str]


@dataclass(frozen=True)
class ResultadoBorrado:
    clientes: int
    pedidos: int
    deudas: int
    productos: int


def _imagen_png() -> bytes:
    """Un cuadrado rosa de 64 × 64 en PNG, armado a mano para no agregar dependencias."""
    ancho = alto = 64
    fila = b"\x00" + bytes((0xF8, 0xDD, 0xE6)) * ancho
    datos = zlib.compress(fila * alto)

    def bloque(tipo: bytes, contenido: bytes) -> bytes:
        crc = zlib.crc32(tipo + contenido) & 0xFFFFFFFF
        return struct.pack(">I", len(contenido)) + tipo + contenido + struct.pack(">I", crc)

    cabecera = struct.pack(">IIBBBBB", ancho, alto, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + bloque(b"IHDR", cabecera)
        + bloque(b"IDAT", datos)
        + bloque(b"IEND", b"")
    )


def demo_cargada(session: Session) -> bool:
    return session.scalar(select(Cliente.id).where(Cliente.telefono.in_(TELEFONOS))) is not None


def cargar_demo(
    session: Session, almacen: AlmacenImagenes, documento_usuario: str
) -> ResultadoDemo:
    """Crea los datos de demostración en una sola transacción (o no crea nada)."""
    existentes = session.scalars(select(Cliente).where(Cliente.telefono.in_(TELEFONOS))).all()
    if any(c.nombre in NOMBRES for c in existentes):
        raise Conflicto("demo", YA_CARGADA)
    if existentes:
        raise Conflicto("demo", TELEFONO_OCUPADO)

    ahora = datetime.now(UTC)
    usuario_id = session.scalar(select(User.id).where(User.document == documento_usuario))
    imagen = _imagen_png()
    rutas_subidas: list[str] = []

    try:
        productos: dict[str, Producto] = {}
        for datos in PRODUCTOS:
            nombre = datos.nombre
            # Sin la etiqueta «Demo ·», un producto real puede llamarse igual (índice único por
            # nombre, marca y peso sin mayúsculas). Si existe, se usa ese y no se crea otro; como
            # su imagen no está en demo/, borrar_demo nunca lo toca.
            existente = session.scalar(
                select(Producto).where(
                    func.lower(Producto.nombre) == nombre.lower(),
                    func.lower(Producto.marca) == datos.marca.lower(),
                    func.lower(func.coalesce(Producto.peso, "")) == datos.peso.lower(),
                )
            )
            if existente is not None:
                productos[datos.clave] = existente
                continue
            producto_id = uuid.uuid4()
            ruta = f"{RUTA_IMAGEN}{producto_id}.png"
            almacen.subir(ruta, imagen, "image/png")
            rutas_subidas.append(ruta)
            producto = Producto(
                id=producto_id,
                nombre=nombre,
                marca=datos.marca,
                peso=datos.peso,
                precio_compra=datos.precio_compra,
                valor_venta=datos.valor_venta,
                existencia=10,
                imagen_ruta=ruta,
                proveedores=[ProductoProveedor(precio_compra=datos.precio_compra)],
            )
            session.add(producto)
            productos[datos.clave] = producto

        clientes: dict[str, Cliente] = {}
        for datos in CLIENTES:
            cliente = Cliente(
                id=uuid.uuid4(),
                nombre=datos.nombre,
                telefono=datos.telefono,
                direccion_trabajo=datos.direccion_trabajo,
                direccion_residencia=datos.direccion_residencia,
                numero_local=datos.numero_local,
                acepta_whatsapp=False,  # nunca se le escribe a un número de demostración
            )
            session.add(cliente)
            clientes[datos.clave] = cliente
        session.flush()

        deudas = 0
        for datos in PEDIDOS:
            deudas += _crear_pedido(session, datos, clientes, productos, usuario_id, ahora)

        session.commit()
    except Exception:
        session.rollback()
        for ruta in rutas_subidas:
            almacen.borrar(ruta)
        raise

    return ResultadoDemo(
        clientes=[
            ClienteCargado(id=c.id, nombre=c.nombre, telefono=c.telefono) for c in clientes.values()
        ],
        pedidos=len(PEDIDOS),
        deudas=deudas,
        escenarios=[p.escenario for p in PEDIDOS],
    )


def _crear_pedido(
    session: Session,
    datos: _PedidoDemo,
    clientes: dict[str, Cliente],
    productos: dict[str, Producto],
    usuario_id: uuid.UUID | None,
    ahora: datetime,
) -> int:
    """Crea el pedido con las reglas de HU01 y HU03 y lo lleva a su estado. Devuelve 1 si nació
    una deuda."""
    lineas = [
        LineaPedido(productos[clave].id, cantidad, productos[clave].valor_venta)
        for clave, cantidad in datos.lineas
    ]
    total = calcular_total(lineas)
    pedido = Pedido(
        cliente_id=clientes[datos.cliente].id,
        modalidad_pago=datos.modalidad_pago,
        estado=estado_inicial(datos.modalidad_pago, total),
        estado_pago=estado_pago_inicial(datos.modalidad_pago),
        total=total,
        modalidad_entrega="bodega",
        creado_por=usuario_id,
        creado_en=ahora - timedelta(days=datos.dias_atras),
        detalle=[
            DetallePedido(
                producto_id=linea.producto_id,
                cantidad=linea.cantidad,
                valor_unitario=linea.valor_unitario,
            )
            for linea in lineas
        ],
    )
    session.add(pedido)
    session.flush()
    session.refresh(pedido, ["consecutivo"])  # lo pone la base de datos

    if datos.llegar_a is None:
        return 0
    pedido.cuota_inicial = datos.cuota_inicial  # lo hará HU04
    pedido.costo_envio = datos.costo_envio  # lo hará HU08
    deuda = al_cambiar_estado(session, pedido, datos.llegar_a)  # HU10
    if deuda is None:
        return 0
    if datos.cerrar_deuda:  # lo harán HU14 (abono) y HU16 (cierre)
        deuda.saldo = 0
        deuda.estado = "cerrada"
        deuda.cerrada_en = ahora - timedelta(days=5)
        pedido.estado = "cerrado"
    session.flush()
    return 1


def borrar_demo(session: Session, almacen: AlmacenImagenes) -> ResultadoBorrado:
    """Quita los clientes de demostración con sus pedidos y deudas (también los pedidos que se
    les hayan registrado en vivo) y los productos de demostración que ningún pedido real use."""
    clientes = list(
        session.scalars(
            select(Cliente).where(Cliente.telefono.in_(TELEFONOS), Cliente.nombre.in_(NOMBRES))
        )
    )
    ids_clientes = [c.id for c in clientes]
    ids_pedidos = list(
        session.scalars(select(Pedido.id).where(Pedido.cliente_id.in_(ids_clientes)))
    )

    deudas = session.execute(delete(Deuda).where(Deuda.pedido_id.in_(ids_pedidos))).rowcount
    session.execute(delete(DetallePedido).where(DetallePedido.pedido_id.in_(ids_pedidos)))
    pedidos = session.execute(delete(Pedido).where(Pedido.id.in_(ids_pedidos))).rowcount
    session.execute(delete(Cliente).where(Cliente.id.in_(ids_clientes)))

    en_uso = select(DetallePedido.producto_id)
    productos = list(
        session.scalars(
            select(Producto).where(
                Producto.imagen_ruta.startswith(RUTA_IMAGEN), Producto.id.not_in(en_uso)
            )
        ).unique()
    )
    rutas = [p.imagen_ruta for p in productos]
    for producto in productos:
        session.delete(producto)
    session.commit()

    for ruta in rutas:
        almacen.borrar(ruta)
    return ResultadoBorrado(
        clientes=len(ids_clientes), pedidos=pedidos, deudas=deudas, productos=len(productos)
    )
