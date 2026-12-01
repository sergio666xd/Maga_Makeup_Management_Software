"""PDF del estado de cuenta (HU11, E2): la misma información que la pantalla.

Se arma con fpdf2 (Python puro, sin binarios del sistema) para poder generarlo en Vercel y
reutilizarlo cuando HU12 envíe el estado de cuenta por WhatsApp. Recibe el `EstadoCuenta` ya
calculado por `backend.servicios.cartera.estado_de_cuenta`: aquí no se decide ninguna regla.

Usa las fuentes base del PDF (Helvetica), que cubren el español (tildes, ñ, ¿, ¡). Un carácter
fuera de esa tabla (p. ej. un emoji en el nombre de un producto) se reemplaza por "?" en vez de
romper la descarga.
"""

from datetime import UTC, datetime, timedelta, timezone

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from backend.schemas.cartera import CompraEstadoCuenta, EstadoCuenta

MARCA = "Maga Make Up"
SUBMARCA = "Cuidado personal"
TITULO = "Estado de cuenta"
SIN_ABONOS = "Sin abonos"
SIN_MOVIMIENTOS = "El cliente no tiene movimientos."
AL_DIA = "Al día: no tiene saldo pendiente."
ESTADOS = {"abierta": "Abierta", "cerrada": "Cerrada"}
MEDIOS = {
    "efectivo": "Efectivo",
    "transferencia_bancolombia": "Transferencia Bancolombia",
    "transferencia_nequi": "Transferencia Nequi",
}
MESES = (
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
)

# Colores de docs/diseno.md (tokens --foreground, --muted-foreground, --primary, --border).
TEXTO = (0x3B, 0x1D, 0x2A)
SECUNDARIO = (0x6E, 0x53, 0x60)
PRIMARIO = (0xA6, 0x3D, 0x62)
BORDE = (0xE1, 0xD0, 0xC8)
FONDO_ENCABEZADO = (0xFB, 0xF5, 0xF2)

# Colombia no tiene horario de verano: UTC−5 todo el año.
HORA_COLOMBIA = timezone(timedelta(hours=-5), "COT")

FUENTE = "Helvetica"
ANCHO_UTIL = 180  # A4 (210 mm) menos márgenes de 15 mm
COLUMNAS = (98, 16, 33, 33)  # producto, cantidad, valor unitario, subtotal


# --- Formatos (iguales a src/lib/formato.ts) -----------------------------------------------


def formatear_pesos(valor: int) -> str:
    """$ 25.000"""
    signo = "-" if valor < 0 else ""
    return f"{signo}$ {abs(valor):,}".replace(",", ".")


def formatear_telefono(telefono: str) -> str:
    """300 555 0112"""
    digitos = "".join(c for c in telefono if c.isdigit())
    if len(digitos) != 10:
        return telefono
    return f"{digitos[:3]} {digitos[3:6]} {digitos[6:]}"


def _en_colombia(fecha: datetime) -> datetime:
    """La base de datos entrega las fechas en UTC: se muestran en hora de Colombia. Una fecha sin
    zona horaria se toma como UTC."""
    if fecha.tzinfo is None:
        fecha = fecha.replace(tzinfo=UTC)
    return fecha.astimezone(HORA_COLOMBIA)


def formatear_fecha(fecha: datetime) -> str:
    """27 de noviembre de 2026 (en hora de Colombia)"""
    fecha = _en_colombia(fecha)
    return f"{fecha.day} de {MESES[fecha.month - 1]} de {fecha.year}"


def formatear_fecha_hora(fecha: datetime) -> str:
    """1 de diciembre de 2026, 12:20 p. m. (en hora de Colombia)"""
    fecha = _en_colombia(fecha)
    hora = fecha.hour % 12 or 12
    periodo = "a. m." if fecha.hour < 12 else "p. m."
    return f"{formatear_fecha(fecha)}, {hora}:{fecha.minute:02d} {periodo}"


def nombre_archivo(estado: EstadoCuenta) -> str:
    """estado-de-cuenta-3005550112-2026-12-01.pdf (solo ASCII, sirve en cualquier navegador)."""
    fecha = _en_colombia(estado.fecha_consulta)
    return f"estado-de-cuenta-{estado.cliente.telefono}-{fecha:%Y-%m-%d}.pdf"


def _texto(valor: str) -> str:
    """Deja solo lo que la fuente base puede dibujar."""
    return valor.encode("latin-1", "replace").decode("latin-1")


def _producto(nombre: str, marca: str, peso: str | None) -> str:
    return " · ".join(p for p in (nombre, marca, peso) if p)


# --- Documento -----------------------------------------------------------------------------


class _Documento(FPDF):
    def __init__(self, generado: str) -> None:
        super().__init__(orientation="P", unit="mm", format="A4")
        self._generado = generado
        self.set_margins(15, 15, 15)
        self.c_margin = 2  # aire a los lados del texto en cada celda
        self.set_auto_page_break(auto=True, margin=18)
        self.set_title(TITULO)
        self.set_author(MARCA)
        self.set_creator(MARCA)

    def footer(self) -> None:
        self.set_y(-12)
        self.set_font(FUENTE, size=8)
        self.set_text_color(*SECUNDARIO)
        self.cell(ANCHO_UTIL / 2, 5, _texto(f"{MARCA} · {self._generado}"))
        self.cell(ANCHO_UTIL / 2, 5, f"Página {self.page_no()} de {{nb}}", align="R")


def generar_pdf(estado: EstadoCuenta, comprimir: bool = True) -> bytes:
    """El estado de cuenta en PDF. `comprimir=False` deja el texto legible (lo usan las pruebas)."""
    pdf = _Documento(f"Consultado el {formatear_fecha_hora(estado.fecha_consulta)}")
    pdf.set_compression(comprimir)
    pdf.alias_nb_pages()
    pdf.add_page()

    _encabezado(pdf, estado)
    _resumen(pdf, estado)
    for compra in estado.compras:
        _compra(pdf, compra)

    return bytes(pdf.output())


def _encabezado(pdf: FPDF, estado: EstadoCuenta) -> None:
    pdf.set_text_color(*PRIMARIO)
    pdf.set_font(FUENTE, "B", 18)
    pdf.cell(ANCHO_UTIL / 2, 8, MARCA)
    pdf.set_text_color(*TEXTO)
    pdf.cell(ANCHO_UTIL / 2, 8, TITULO, align="R", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font(FUENTE, size=9)
    pdf.set_text_color(*SECUNDARIO)
    pdf.cell(0, 5, SUBMARCA, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(4)
    _linea(pdf)
    pdf.ln(4)

    _dato(pdf, "Cliente", estado.cliente.nombre)
    _dato(pdf, "Teléfono", formatear_telefono(estado.cliente.telefono))
    _dato(pdf, "Fecha de consulta", formatear_fecha_hora(estado.fecha_consulta))
    pdf.ln(3)


def _resumen(pdf: FPDF, estado: EstadoCuenta) -> None:
    pdf.set_fill_color(*FONDO_ENCABEZADO)
    pdf.set_draw_color(*BORDE)
    pdf.set_font(FUENTE, size=9)
    pdf.set_text_color(*SECUNDARIO)
    pdf.cell(ANCHO_UTIL, 6, "Saldo pendiente", border="LTR", fill=True)
    pdf.ln()
    pdf.set_font(FUENTE, "B", 16)
    pdf.set_text_color(*TEXTO)
    pdf.cell(ANCHO_UTIL, 9, formatear_pesos(estado.saldo_total), border="LRB", fill=True)
    pdf.ln(11)

    if estado.situacion == "sin_movimientos":
        _parrafo(pdf, SIN_MOVIMIENTOS)
    elif estado.situacion == "al_dia":
        _parrafo(pdf, AL_DIA)


def _compra(pdf: FPDF, compra: CompraEstadoCuenta) -> None:
    # Que el título de la compra no quede solo al final de una página.
    if pdf.get_y() > pdf.h - 70:
        pdf.add_page()

    pdf.ln(2)
    pdf.set_font(FUENTE, "B", 11)
    pdf.set_text_color(*TEXTO)
    titulo = f"Pedido #{compra.pedido_consecutivo} · {formatear_fecha(compra.fecha_compra)}"
    pdf.cell(ANCHO_UTIL * 0.75, 7, _texto(titulo))
    pdf.set_font(FUENTE, size=9)
    pdf.set_text_color(*SECUNDARIO)
    pdf.cell(
        ANCHO_UTIL * 0.25,
        7,
        ESTADOS.get(compra.estado, compra.estado),
        align="R",
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )

    _tabla_productos(pdf, compra)

    pdf.ln(1)
    _fila_valor(pdf, "Productos", formatear_pesos(compra.valor_total))
    if compra.costo_envio:
        _fila_valor(pdf, "Envío", formatear_pesos(compra.costo_envio))
    _fila_valor(pdf, "Valor de la compra", formatear_pesos(compra.valor_compra), negrita=True)
    if compra.cuota_inicial:
        _fila_valor(pdf, "Cuota inicial pagada", formatear_pesos(-compra.cuota_inicial))
    if compra.abonos:
        for abono in compra.abonos:
            medio = MEDIOS.get(abono.medio, abono.medio)
            etiqueta = f"Abono · {formatear_fecha(abono.fecha)} · {medio}"
            _fila_valor(pdf, etiqueta, formatear_pesos(-abono.valor))
    else:
        _fila_valor(pdf, "Abonos", SIN_ABONOS)
    _fila_valor(pdf, "Saldo", formatear_pesos(compra.saldo), negrita=True)
    pdf.ln(2)
    _linea(pdf)


def _tabla_productos(pdf: FPDF, compra: CompraEstadoCuenta) -> None:
    pdf.set_font(FUENTE, size=8)
    pdf.set_text_color(*SECUNDARIO)
    pdf.set_fill_color(*FONDO_ENCABEZADO)
    encabezados = ("Producto", "Cant.", "Valor unitario", "Subtotal")
    for i, (ancho, texto) in enumerate(zip(COLUMNAS, encabezados, strict=True)):
        pdf.cell(ancho, 6, texto, fill=True, align="L" if i == 0 else "R")
    pdf.ln()

    pdf.set_font(FUENTE, size=9)
    pdf.set_text_color(*TEXTO)
    pdf.set_draw_color(*BORDE)
    for linea in compra.productos:
        nombre = _texto(_producto(linea.nombre, linea.marca, linea.peso))
        alto = _alto_texto(pdf, COLUMNAS[0], nombre)
        if pdf.get_y() + alto > pdf.page_break_trigger:
            pdf.add_page()
        y = pdf.get_y()
        pdf.multi_cell(COLUMNAS[0], 5.5, nombre, align="L", new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.set_xy(pdf.l_margin + COLUMNAS[0], y)
        pdf.cell(COLUMNAS[1], alto, str(linea.cantidad), align="R")
        pdf.cell(COLUMNAS[2], alto, formatear_pesos(linea.valor_unitario), align="R")
        pdf.cell(COLUMNAS[3], alto, formatear_pesos(linea.subtotal), align="R")
        pdf.set_xy(pdf.l_margin, y + alto)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.l_margin + ANCHO_UTIL, pdf.get_y())


def _alto_texto(pdf: FPDF, ancho: float, texto: str) -> float:
    lineas = pdf.multi_cell(ancho, 5.5, texto, align="L", dry_run=True, output="LINES")
    return 5.5 * max(len(lineas), 1)


def _fila_valor(pdf: FPDF, etiqueta: str, valor: str, negrita: bool = False) -> None:
    pdf.set_font(FUENTE, "B" if negrita else "", 9)
    pdf.set_text_color(*TEXTO if negrita else SECUNDARIO)
    pdf.cell(ANCHO_UTIL - 45, 5.5, _texto(etiqueta), align="R")
    pdf.set_text_color(*TEXTO)
    pdf.cell(45, 5.5, _texto(valor), align="R", new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def _dato(pdf: FPDF, etiqueta: str, valor: str) -> None:
    pdf.set_font(FUENTE, size=9)
    pdf.set_text_color(*SECUNDARIO)
    pdf.cell(35, 6, _texto(etiqueta))
    pdf.set_font(FUENTE, "B", 10)
    pdf.set_text_color(*TEXTO)
    pdf.multi_cell(ANCHO_UTIL - 35, 6, _texto(valor), new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def _parrafo(pdf: FPDF, texto: str) -> None:
    pdf.set_font(FUENTE, size=10)
    pdf.set_text_color(*TEXTO)
    pdf.multi_cell(ANCHO_UTIL, 6, _texto(texto), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)


def _linea(pdf: FPDF) -> None:
    pdf.set_draw_color(*BORDE)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.l_margin + ANCHO_UTIL, pdf.get_y())
