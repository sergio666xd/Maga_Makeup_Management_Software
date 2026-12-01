"""
Maga Make Up - Prototipo local
HU01 Registrar pedido  +  HU03 Calcular total

Ejecutar:   python maga_pedidos.py
Requisitos: Python 3.8 o superior (Tkinter y SQLite vienen incluidos).
Los datos se guardan en el archivo maga_makeup.db, junto a este programa.
Para empezar la demostración desde cero, basta con borrar ese archivo.
"""

from __future__ import annotations

import os
import sqlite3
import sys
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, simpledialog, ttk

UMBRAL_CUOTA = 100_000  # RN01: pedidos a crédito desde $100.000 requieren cuota inicial
CONTADO, CREDITO = "Contado", "Crédito"
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maga_makeup.db")

PRODUCTOS_DEMO = [
    ("BAS-001", "Base líquida", 45_000),
    ("LAB-002", "Labial mate", 18_000),
    ("SOM-003", "Paleta de sombras", 62_000),
    ("RIM-004", "Rímel", 25_000),
    ("POL-005", "Polvo compacto", 32_000),
    ("DEL-006", "Delineador", 15_000),
    ("COR-007", "Corrector", 22_000),
    ("BRO-008", "Set de brochas", 55_000),
]
CLIENTAS_DEMO = [
    ("Laura Gómez", "3001234567", "Local 12 - El Hueco"),
    ("Valentina Ruiz", "3109876543", "Local 4 - Centro"),
]


# ======================================================================
#  Reglas de negocio (independientes de la interfaz)
# ======================================================================
def formato_pesos(valor: int) -> str:
    return "$" + f"{int(valor):,}".replace(",", ".")


def calcular_total(items: list[dict]) -> int:
    """HU03 - CA1: total = suma de cantidad x valor unitario de cada producto."""
    return sum(i["cantidad"] * i["valor_unitario"] for i in items)


def requiere_cuota_inicial(total: int, modalidad: str) -> bool:
    """HU03 - CA3 y CA4 (RN01): solo los pedidos a crédito desde $100.000 requieren cuota."""
    return modalidad == CREDITO and total >= UMBRAL_CUOTA


def estado_inicial(total: int, modalidad: str) -> str:
    """HU01 - CA1: un pedido sin cuota inicial queda "Registrado".
    Un pedido a crédito desde $100.000 queda "Esperando cuota inicial"
    (la cuota se registra en la HU04)."""
    return "Esperando cuota inicial" if requiere_cuota_inicial(total, modalidad) else "Registrado"


def limpiar_telefono(texto: str) -> str:
    return "".join(ch for ch in texto if ch not in " -()")


def validar_clienta(nombre: str, telefono: str) -> list[str]:
    """HU01 - CA4: el teléfono es obligatorio al registrar una clienta."""
    errores = []
    if not nombre.strip():
        errores.append("El nombre es obligatorio.")
    tel = limpiar_telefono(telefono)
    if not tel:
        errores.append("El teléfono es obligatorio.")
    elif not tel.isdigit():
        errores.append("El teléfono solo puede tener números.")
    return errores


def validar_pedido(clienta: dict | None, items: list[dict], modalidad: str) -> dict[str, str]:
    """HU01 - CA2: devuelve los datos obligatorios que faltan, agrupados por sección."""
    faltantes = {}
    if clienta is None:
        faltantes["clienta"] = "Falta seleccionar la clienta."
    if not items:
        faltantes["productos"] = "Falta agregar al menos un producto."
    elif any(not isinstance(i["cantidad"], int) or i["cantidad"] < 1 for i in items):
        faltantes["productos"] = "Todos los productos deben tener una cantidad mayor a 0."
    if modalidad not in (CONTADO, CREDITO):
        faltantes["modalidad"] = "Falta seleccionar la modalidad de pago."
    return faltantes


# ======================================================================
#  Almacenamiento (SQLite)
# ======================================================================
class Repositorio:
    def __init__(self, ruta: str = DB_PATH):
        self.con = sqlite3.connect(ruta)
        self.con.row_factory = sqlite3.Row
        self.con.execute("PRAGMA foreign_keys = ON")
        self._crear_tablas()
        self._cargar_datos_demo()

    def _crear_tablas(self):
        with self.con:
            self.con.executescript("""
                CREATE TABLE IF NOT EXISTS clientas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    telefono TEXT NOT NULL UNIQUE,
                    local TEXT
                );
                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    referencia TEXT NOT NULL UNIQUE,
                    nombre TEXT NOT NULL,
                    valor INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS pedidos (
                    numero INTEGER PRIMARY KEY AUTOINCREMENT,
                    clienta_id INTEGER NOT NULL REFERENCES clientas(id),
                    fecha TEXT NOT NULL,
                    modalidad_pago TEXT NOT NULL,
                    total INTEGER NOT NULL,
                    estado TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS detalle_pedido (
                    pedido INTEGER NOT NULL REFERENCES pedidos(numero),
                    producto_id INTEGER NOT NULL REFERENCES productos(id),
                    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
                    valor_unitario INTEGER NOT NULL
                );
            """)

    def _cargar_datos_demo(self):
        with self.con:
            if self.con.execute("SELECT COUNT(*) FROM productos").fetchone()[0] == 0:
                self.con.executemany(
                    "INSERT INTO productos (referencia, nombre, valor) VALUES (?,?,?)",
                    PRODUCTOS_DEMO,
                )
            if self.con.execute("SELECT COUNT(*) FROM clientas").fetchone()[0] == 0:
                self.con.executemany(
                    "INSERT INTO clientas (nombre, telefono, local) VALUES (?,?,?)", CLIENTAS_DEMO
                )

    # --- clientas ---
    def buscar_clienta(self, telefono: str) -> dict | None:
        fila = self.con.execute(
            "SELECT * FROM clientas WHERE telefono = ?", (limpiar_telefono(telefono),)
        ).fetchone()
        return dict(fila) if fila else None

    def registrar_clienta(self, nombre: str, telefono: str, local: str = "") -> dict:
        errores = validar_clienta(nombre, telefono)
        if errores:
            raise ValueError("\n".join(errores))
        tel = limpiar_telefono(telefono)
        if self.buscar_clienta(tel):
            raise ValueError("Ya existe una clienta con ese teléfono.")
        with self.con:
            self.con.execute(
                "INSERT INTO clientas (nombre, telefono, local) VALUES (?,?,?)",
                (nombre.strip(), tel, local.strip()),
            )
        return self.buscar_clienta(tel)

    # --- productos ---
    def productos(self) -> list[dict]:
        return [dict(f) for f in self.con.execute("SELECT * FROM productos ORDER BY nombre")]

    # --- pedidos ---
    def guardar_pedido(self, clienta: dict | None, items: list[dict], modalidad: str) -> dict:
        faltantes = validar_pedido(clienta, items, modalidad)
        if faltantes:
            raise ValueError("\n".join(faltantes.values()))
        total = calcular_total(items)
        estado = estado_inicial(total, modalidad)
        with self.con:
            cur = self.con.execute(
                "INSERT INTO pedidos (clienta_id, fecha, modalidad_pago, total, estado) "
                "VALUES (?,?,?,?,?)",
                (
                    clienta["id"],
                    datetime.now().strftime("%Y-%m-%d %H:%M"),
                    modalidad,
                    total,
                    estado,
                ),
            )
            numero = cur.lastrowid
            self.con.executemany(
                "INSERT INTO detalle_pedido (pedido, producto_id, cantidad, valor_unitario) "
                "VALUES (?,?,?,?)",
                [(numero, i["producto_id"], i["cantidad"], i["valor_unitario"]) for i in items],
            )
        return {"numero": numero, "estado": estado, "total": total}

    def pedidos(self) -> list[dict]:
        return [
            dict(f)
            for f in self.con.execute("""
            SELECT p.numero, p.fecha, c.nombre AS clienta, c.telefono,
                   p.modalidad_pago, p.total, p.estado
            FROM pedidos p JOIN clientas c ON c.id = p.clienta_id
            ORDER BY p.numero DESC""")
        ]

    def detalle(self, numero: int) -> list[dict]:
        return [
            dict(f)
            for f in self.con.execute(
                """
            SELECT pr.referencia, pr.nombre, d.cantidad, d.valor_unitario,
                   d.cantidad * d.valor_unitario AS subtotal
            FROM detalle_pedido d JOIN productos pr ON pr.id = d.producto_id
            WHERE d.pedido = ?""",
                (numero,),
            )
        ]


# ======================================================================
#  Interfaz
# ======================================================================
ROJO, VERDE, NARANJA, GRIS = "#c62828", "#2e7d32", "#e65100", "#616161"


class DialogoClienta(tk.Toplevel):
    """HU01 - CA3 y CA4: registrar una clienta nueva (teléfono obligatorio)."""

    def __init__(self, padre: App, telefono: str = ""):
        super().__init__(padre)
        self.app = padre
        self.resultado = None
        self.title("Registrar clienta nueva")
        self.resizable(False, False)
        self.transient(padre)

        marco = ttk.Frame(self, padding=16)
        marco.grid(sticky="nsew")
        self.var_nombre = tk.StringVar()
        self.var_tel = tk.StringVar(value=telefono)
        self.var_local = tk.StringVar()

        campos = [
            ("Nombre *", self.var_nombre),
            ("Teléfono *", self.var_tel),
            ("Local (opcional)", self.var_local),
        ]
        self.entradas = []
        for fila, (texto, var) in enumerate(campos):
            ttk.Label(marco, text=texto).grid(row=fila, column=0, sticky="w", pady=4)
            e = ttk.Entry(marco, textvariable=var, width=32)
            e.grid(row=fila, column=1, pady=4, padx=(8, 0))
            self.entradas.append(e)
        self.lbl_error = tk.Label(marco, text="", fg=ROJO, justify="left")
        self.lbl_error.grid(row=3, column=0, columnspan=2, sticky="w", pady=(6, 0))

        botones = ttk.Frame(marco)
        botones.grid(row=4, column=0, columnspan=2, sticky="e", pady=(12, 0))
        ttk.Button(botones, text="Cancelar", command=self.destroy).pack(side="right")
        ttk.Button(botones, text="Guardar clienta", command=self.guardar).pack(
            side="right", padx=(0, 8)
        )

        self.bind("<Return>", lambda _e: self.guardar())
        self.bind("<Escape>", lambda _e: self.destroy())
        self.entradas[0].focus_set()
        self.update_idletasks()
        x = padre.winfo_rootx() + (padre.winfo_width() - self.winfo_reqwidth()) // 2
        y = padre.winfo_rooty() + (padre.winfo_height() - self.winfo_reqheight()) // 3
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        self.grab_set()

    def guardar(self):
        try:
            self.resultado = self.app.repo.registrar_clienta(
                self.var_nombre.get(), self.var_tel.get(), self.var_local.get()
            )
        except ValueError as err:
            self.lbl_error.config(text=str(err))
            return
        self.destroy()


class App(tk.Tk):
    def __init__(self, repo: Repositorio):
        super().__init__()
        self.repo = repo
        self.clienta: dict | None = None
        self.items: list[dict] = []
        self.catalogo = repo.productos()

        self.title("Maga Make Up - Registro de pedidos (HU01 y HU03)")
        self.geometry("1060x720")
        self.minsize(1000, 640)
        self._estilos()

        encabezado = ttk.Frame(self, padding=(16, 12, 16, 0))
        encabezado.pack(fill="x")
        ttk.Label(encabezado, text="Maga Make Up", style="Titulo.TLabel").pack(side="left")
        ttk.Label(
            encabezado, text="  HU01 Registrar pedido  ·  HU03 Calcular total", foreground=GRIS
        ).pack(side="left", pady=(6, 0))

        self.pestanas = ttk.Notebook(self)
        self.pestanas.pack(fill="both", expand=True, padx=16, pady=12)
        self.tab_nuevo = ttk.Frame(self.pestanas, padding=12)
        self.tab_lista = ttk.Frame(self.pestanas, padding=12)
        self.pestanas.add(self.tab_nuevo, text="  Nuevo pedido  ")
        self.pestanas.add(self.tab_lista, text="  Pedidos registrados  ")

        self._construir_nuevo_pedido()
        self._construir_lista()
        self.seleccionar_clienta(None)
        self.refrescar_resumen()
        self.refrescar_lista()

    # ------------------------------------------------------------------
    def _estilos(self):
        estilo = ttk.Style(self)
        if sys.platform.startswith("linux"):
            estilo.theme_use("clam")
        estilo.configure("Titulo.TLabel", font=("Segoe UI", 16, "bold"))
        estilo.configure("Total.TLabel", font=("Segoe UI", 20, "bold"))
        estilo.configure("Seccion.TLabelframe.Label", font=("Segoe UI", 10, "bold"))
        estilo.configure("Treeview", rowheight=24)
        estilo.configure("Guardar.TButton", font=("Segoe UI", 10, "bold"), padding=(14, 6))
        self.fondo = estilo.lookup("TFrame", "background") or self.cget("bg")
        self.option_add("*Label.background", self.fondo)

    def _construir_nuevo_pedido(self):
        t = self.tab_nuevo
        t.columnconfigure(0, weight=1, minsize=560)
        t.columnconfigure(1, weight=0, minsize=360)
        t.rowconfigure(1, weight=1)

        # --- 1. Clienta -------------------------------------------------
        f_cli = ttk.LabelFrame(t, text=" 1. Clienta ", style="Seccion.TLabelframe", padding=10)
        f_cli.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 8))
        ttk.Label(f_cli, text="Teléfono:").grid(row=0, column=0, sticky="w")
        self.var_tel = tk.StringVar()
        self.ent_tel = ttk.Entry(f_cli, textvariable=self.var_tel, width=18)
        self.ent_tel.grid(row=0, column=1, padx=6)
        self.ent_tel.bind("<Return>", lambda _e: self.buscar_clienta())
        ttk.Button(f_cli, text="Buscar", command=self.buscar_clienta).grid(row=0, column=2)
        ttk.Button(
            f_cli,
            text="Registrar clienta nueva",
            command=lambda: self.abrir_registro_clienta(self.var_tel.get()),
        ).grid(row=0, column=3, padx=(6, 0))
        self.lbl_clienta = tk.Label(f_cli, text="", anchor="w", justify="left")
        self.lbl_clienta.grid(row=1, column=0, columnspan=4, sticky="w", pady=(8, 0))
        self.err_clienta = tk.Label(f_cli, text="", fg=ROJO, anchor="w")
        self.err_clienta.grid(row=2, column=0, columnspan=4, sticky="w")
        self.var_tel.trace_add("write", lambda *_: self._telefono_editado())

        # --- 3. Modalidad de pago ---------------------------------------
        f_mod = ttk.LabelFrame(
            t, text=" 3. Modalidad de pago ", style="Seccion.TLabelframe", padding=10
        )
        f_mod.grid(row=0, column=1, sticky="nsew", pady=(0, 8))
        self.var_mod = tk.StringVar(value="")
        self.var_mod.trace_add("write", lambda *_: self._modalidad_cambiada())
        for col, texto in enumerate((CONTADO, CREDITO)):
            ttk.Radiobutton(f_mod, text=texto, value=texto, variable=self.var_mod).grid(
                row=0, column=col, sticky="w", padx=(0, 16)
            )
        self.err_mod = tk.Label(f_mod, text="", fg=ROJO, anchor="w")
        self.err_mod.grid(row=1, column=0, columnspan=2, sticky="w", pady=(8, 0))

        # --- 2. Productos -----------------------------------------------
        f_prod = ttk.LabelFrame(t, text=" 2. Productos ", style="Seccion.TLabelframe", padding=10)
        f_prod.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        f_prod.columnconfigure(1, weight=1)
        f_prod.rowconfigure(1, weight=1)

        barra = ttk.Frame(f_prod)
        barra.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        ttk.Label(barra, text="Producto:").pack(side="left")
        self.var_prod = tk.StringVar()
        self.cmb_prod = ttk.Combobox(
            barra,
            textvariable=self.var_prod,
            state="readonly",
            width=28,
            values=[self._texto_producto(p) for p in self.catalogo],
        )
        self.cmb_prod.pack(side="left", padx=6)
        ttk.Label(barra, text="Cantidad:").pack(side="left", padx=(6, 0))
        self.var_cant = tk.StringVar(value="1")
        self.ent_cant = ttk.Spinbox(barra, from_=1, to=999, textvariable=self.var_cant, width=6)
        self.ent_cant.pack(side="left", padx=6)
        ttk.Button(barra, text="Agregar", command=self.agregar_producto).pack(side="left")

        columnas = ("ref", "producto", "cantidad", "valor", "subtotal")
        self.tree = ttk.Treeview(
            f_prod, columns=columnas, show="headings", height=8, selectmode="browse"
        )
        for col, titulo, ancho, ancla in [
            ("ref", "Referencia", 90, "w"),
            ("producto", "Producto", 130, "w"),
            ("cantidad", "Cantidad", 80, "center"),
            ("valor", "Valor unitario", 112, "e"),
            ("subtotal", "Subtotal", 100, "e"),
        ]:
            self.tree.heading(col, text=titulo)
            self.tree.column(col, width=ancho, anchor=ancla, stretch=(col == "producto"))
        self.tree.grid(row=1, column=0, columnspan=2, sticky="nsew")
        self.tree.bind("<Double-1>", lambda _e: self.cambiar_cantidad())

        acciones = ttk.Frame(f_prod)
        acciones.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        ttk.Button(acciones, text="Cambiar cantidad", command=self.cambiar_cantidad).pack(
            side="left"
        )
        ttk.Button(acciones, text="Quitar producto", command=self.quitar_producto).pack(
            side="left", padx=6
        )
        self.err_prod = tk.Label(acciones, text="", fg=ROJO)
        self.err_prod.pack(side="left", padx=8)

        # --- Resumen (HU03) ---------------------------------------------
        f_res = ttk.LabelFrame(
            t, text=" Resumen del pedido ", style="Seccion.TLabelframe", padding=14
        )
        f_res.grid(row=1, column=1, sticky="nsew")
        f_res.columnconfigure(0, weight=1)
        ttk.Label(f_res, text="Total del pedido").grid(row=0, column=0, sticky="w")
        self.lbl_total = ttk.Label(f_res, text="$0", style="Total.TLabel")
        self.lbl_total.grid(row=1, column=0, sticky="w", pady=(0, 6))
        self.lbl_formula = tk.Label(
            f_res, text="", fg=GRIS, justify="left", anchor="w", wraplength=330
        )
        self.lbl_formula.grid(row=2, column=0, sticky="ew")
        self.lbl_cuota = tk.Label(
            f_res,
            text="",
            fg="white",
            padx=10,
            pady=8,
            justify="left",
            anchor="w",
            wraplength=330,
            font=("Segoe UI", 10, "bold"),
        )
        self.lbl_cuota.grid(row=3, column=0, sticky="ew", pady=(12, 0))
        tk.Label(
            f_res,
            text="RN01: los pedidos a crédito desde $100.000 (inclusive) requieren cuota inicial.",
            fg=GRIS,
            justify="left",
            wraplength=330,
        ).grid(row=4, column=0, sticky="w", pady=(6, 0))

        self.lbl_rn01 = f_res.grid_slaves(row=4, column=0)[0]
        f_res.bind(
            "<Configure>",
            lambda e: [
                w.config(wraplength=max(200, e.width - 40))
                for w in (self.lbl_formula, self.lbl_cuota, self.lbl_rn01)
            ],
        )
        f_res.rowconfigure(5, weight=1)
        botones = ttk.Frame(f_res)
        botones.grid(row=6, column=0, sticky="ew")
        ttk.Button(
            botones, text="Guardar pedido", style="Guardar.TButton", command=self.guardar_pedido
        ).pack(side="right")
        ttk.Button(botones, text="Limpiar", command=self.limpiar_formulario).pack(
            side="right", padx=8
        )

    def _construir_lista(self):
        t = self.tab_lista
        t.columnconfigure(0, weight=1)
        t.rowconfigure(1, weight=2)
        t.rowconfigure(3, weight=1)
        barra = ttk.Frame(t)
        barra.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(barra, text="Selecciona un pedido para ver sus productos.", foreground=GRIS).pack(
            side="left"
        )
        ttk.Button(barra, text="Actualizar", command=self.refrescar_lista).pack(side="right")

        cols = ("numero", "fecha", "clienta", "telefono", "modalidad", "total", "estado")
        self.tree_ped = ttk.Treeview(t, columns=cols, show="headings", selectmode="browse")
        for col, titulo, ancho, ancla in [
            ("numero", "N.º pedido", 90, "center"),
            ("fecha", "Fecha", 130, "center"),
            ("clienta", "Clienta", 170, "w"),
            ("telefono", "Teléfono", 110, "center"),
            ("modalidad", "Modalidad", 90, "center"),
            ("total", "Total", 110, "e"),
            ("estado", "Estado", 180, "center"),
        ]:
            self.tree_ped.heading(col, text=titulo)
            self.tree_ped.column(col, width=ancho, anchor=ancla)
        self.tree_ped.grid(row=1, column=0, sticky="nsew")
        self.tree_ped.bind("<<TreeviewSelect>>", lambda _e: self.mostrar_detalle())

        ttk.Label(
            t, text="Productos del pedido seleccionado", style="Seccion.TLabelframe.Label"
        ).grid(row=2, column=0, sticky="w", pady=(12, 4))
        cols_d = ("ref", "producto", "cantidad", "valor", "subtotal")
        self.tree_det = ttk.Treeview(t, columns=cols_d, show="headings", height=5)
        for col, titulo, ancho, ancla in [
            ("ref", "Referencia", 100, "w"),
            ("producto", "Producto", 220, "w"),
            ("cantidad", "Cantidad", 90, "center"),
            ("valor", "Valor unitario", 120, "e"),
            ("subtotal", "Subtotal", 120, "e"),
        ]:
            self.tree_det.heading(col, text=titulo)
            self.tree_det.column(col, width=ancho, anchor=ancla)
        self.tree_det.grid(row=3, column=0, sticky="nsew")

    # ------------------------------------------------------------------
    @staticmethod
    def _texto_producto(p: dict) -> str:
        return f"{p['referencia']} · {p['nombre']} · {formato_pesos(p['valor'])}"

    # --- Clienta ------------------------------------------------------
    def _telefono_editado(self):
        if self.clienta and limpiar_telefono(self.var_tel.get()) != self.clienta["telefono"]:
            self.seleccionar_clienta(None)

    def seleccionar_clienta(self, clienta: dict | None):
        self.clienta = clienta
        if clienta:
            local = f"  ·  {clienta['local']}" if clienta.get("local") else ""
            self.lbl_clienta.config(
                text=f"✔ {clienta['nombre']}  ·  Tel. {clienta['telefono']}{local}", fg=VERDE
            )
            self.err_clienta.config(text="")
        else:
            self.lbl_clienta.config(text="Busca a la clienta por su número de teléfono.", fg=GRIS)

    def buscar_clienta(self):
        tel = limpiar_telefono(self.var_tel.get())
        if not tel:
            self.err_clienta.config(text="Escribe el teléfono de la clienta para buscarla.")
            return
        clienta = self.repo.buscar_clienta(tel)
        if clienta:
            self.seleccionar_clienta(clienta)
            return
        # HU01 - CA3: la clienta no existe -> avisar y permitir registrarla
        self.seleccionar_clienta(None)
        self.lbl_clienta.config(text=f"✖ No existe una clienta con el teléfono {tel}.", fg=ROJO)
        if messagebox.askyesno(
            "Clienta no registrada",
            f"No existe una clienta con el teléfono {tel}.\n\n"
            "¿Quieres registrarla antes de continuar con el pedido?",
            parent=self,
        ):
            self.abrir_registro_clienta(tel)

    def abrir_registro_clienta(self, telefono: str = ""):
        dialogo = DialogoClienta(self, limpiar_telefono(telefono))
        self.wait_window(dialogo)
        if dialogo.resultado:
            self.var_tel.set(dialogo.resultado["telefono"])
            self.seleccionar_clienta(dialogo.resultado)

    # --- Productos ----------------------------------------------------
    def agregar_producto(self):
        idx = self.cmb_prod.current()
        if idx < 0:
            self.err_prod.config(text="Selecciona un producto.")
            return
        try:
            cantidad = int(self.var_cant.get())
            if cantidad < 1:
                raise ValueError
        except ValueError:
            self.err_prod.config(text="La cantidad debe ser un número entero mayor a 0.")
            return
        prod = self.catalogo[idx]
        existente = next((i for i in self.items if i["producto_id"] == prod["id"]), None)
        if existente:
            existente["cantidad"] += cantidad
        else:
            self.items.append(
                {
                    "producto_id": prod["id"],
                    "referencia": prod["referencia"],
                    "nombre": prod["nombre"],
                    "cantidad": cantidad,
                    "valor_unitario": prod["valor"],
                }
            )
        self.err_prod.config(text="")
        self.var_cant.set("1")
        self.refrescar_resumen()

    def _item_seleccionado(self):
        sel = self.tree.selection()
        if not sel:
            self.err_prod.config(text="Selecciona un producto de la lista.")
            return None
        return self.items[self.tree.index(sel[0])]

    def cambiar_cantidad(self):
        item = self._item_seleccionado()
        if not item:
            return
        nueva = simpledialog.askinteger(
            "Cambiar cantidad",
            f"Nueva cantidad de {item['nombre']}:",
            initialvalue=item["cantidad"],
            minvalue=1,
            maxvalue=999,
            parent=self,
        )
        if nueva:
            item["cantidad"] = nueva
            self.refrescar_resumen()

    def quitar_producto(self):
        item = self._item_seleccionado()
        if item:
            self.items.remove(item)
            self.refrescar_resumen()

    # --- Resumen (HU03) -----------------------------------------------
    def _modalidad_cambiada(self):
        self.err_mod.config(text="")
        self.refrescar_resumen()

    def refrescar_resumen(self):
        """HU03 - CA1 y CA2: el total se recalcula cada vez que cambia el pedido."""
        seleccion_previa = (
            self.tree.index(self.tree.selection()[0]) if self.tree.selection() else None
        )
        self.tree.delete(*self.tree.get_children())
        for i in self.items:
            self.tree.insert(
                "",
                "end",
                values=(
                    i["referencia"],
                    i["nombre"],
                    i["cantidad"],
                    formato_pesos(i["valor_unitario"]),
                    formato_pesos(i["cantidad"] * i["valor_unitario"]),
                ),
            )
        hijos = self.tree.get_children()
        if seleccion_previa is not None and seleccion_previa < len(hijos):
            self.tree.selection_set(hijos[seleccion_previa])
        if self.items:
            self.err_prod.config(text="")

        total = calcular_total(self.items)
        self.lbl_total.config(text=formato_pesos(total))
        self.lbl_formula.config(
            text=" + ".join(
                f"{i['cantidad']} × {formato_pesos(i['valor_unitario'])}" for i in self.items
            )
            or "Agrega productos para calcular el total."
        )

        # HU03 - CA3 y CA4 (RN01)
        modalidad = self.var_mod.get()
        if not self.items:
            self.lbl_cuota.config(text="Sin productos todavía.", bg=GRIS)
        elif modalidad not in (CONTADO, CREDITO):
            self.lbl_cuota.config(
                text="Selecciona la modalidad de pago para saber si el pedido "
                "requiere cuota inicial.",
                bg=GRIS,
            )
        elif requiere_cuota_inicial(total, modalidad):
            self.lbl_cuota.config(
                text="⚠ El pedido REQUIERE cuota inicial (RN01)\n"
                "Pedido a crédito desde $100.000. Se guardará en estado "
                '"Esperando cuota inicial".',
                bg=NARANJA,
            )
        else:
            motivo = "es de contado" if modalidad == CONTADO else "es menor a $100.000"
            self.lbl_cuota.config(
                text=f"✔ El pedido NO requiere cuota inicial\n"
                f'El pedido {motivo}. Se guardará en estado "Registrado".',
                bg=VERDE,
            )

    # --- Guardar (HU01) -----------------------------------------------
    def guardar_pedido(self):
        faltantes = validar_pedido(self.clienta, self.items, self.var_mod.get())
        self.err_clienta.config(text=faltantes.get("clienta", ""))
        self.err_prod.config(text=faltantes.get("productos", ""))
        self.err_mod.config(text=faltantes.get("modalidad", ""))
        if faltantes:  # HU01 - CA2
            messagebox.showwarning(
                "Faltan datos obligatorios",
                "El pedido NO se guardó. Falta:\n\n• " + "\n• ".join(faltantes.values()),
                parent=self,
            )
            return
        res = self.repo.guardar_pedido(self.clienta, self.items, self.var_mod.get())  # HU01 - CA1
        extra = (
            "\n\nEste pedido requiere cuota inicial; su valor y su pago se registran en la HU04."
            if res["estado"] == "Esperando cuota inicial"
            else ""
        )
        messagebox.showinfo(
            "Pedido guardado",
            f"Pedido N.º {res['numero']:04d} guardado.\n\n"
            f"Clienta: {self.clienta['nombre']}\n"
            f"Total: {formato_pesos(res['total'])}\n"
            f"Estado: {res['estado']}{extra}",
            parent=self,
        )
        self.limpiar_formulario()
        self.refrescar_lista()

    def limpiar_formulario(self):
        self.items.clear()
        self.var_mod.set("")
        self.var_tel.set("")
        self.var_cant.set("1")
        self.cmb_prod.set("")
        self.seleccionar_clienta(None)
        for lbl in (self.err_clienta, self.err_prod, self.err_mod):
            lbl.config(text="")
        self.refrescar_resumen()

    # --- Pedidos registrados -----------------------------------------
    def refrescar_lista(self):
        self.tree_ped.delete(*self.tree_ped.get_children())
        for p in self.repo.pedidos():
            self.tree_ped.insert(
                "",
                "end",
                iid=str(p["numero"]),
                values=(
                    f"{p['numero']:04d}",
                    p["fecha"],
                    p["clienta"],
                    p["telefono"],
                    p["modalidad_pago"],
                    formato_pesos(p["total"]),
                    p["estado"],
                ),
            )
        self.tree_det.delete(*self.tree_det.get_children())

    def mostrar_detalle(self):
        self.tree_det.delete(*self.tree_det.get_children())
        sel = self.tree_ped.selection()
        if not sel:
            return
        for d in self.repo.detalle(int(sel[0])):
            self.tree_det.insert(
                "",
                "end",
                values=(
                    d["referencia"],
                    d["nombre"],
                    d["cantidad"],
                    formato_pesos(d["valor_unitario"]),
                    formato_pesos(d["subtotal"]),
                ),
            )


def main():
    if sys.platform == "win32":  # texto nítido en pantallas con escalado
        try:
            import ctypes

            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    app = App(Repositorio())
    app.mainloop()


if __name__ == "__main__":
    main()
