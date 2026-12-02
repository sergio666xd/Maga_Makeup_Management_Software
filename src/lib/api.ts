/**
 * API client (FastAPI under /api). The frontend never queries business tables directly:
 * everything goes through here. The session travels on its own in the httpOnly cookie the
 * backend sets on login (ADR 0003); the frontend never sees the token.
 */

export type Health = {
  status: "ok";
  service: string;
  version: string;
};

export type Role = "admin" | "duena" | "contador";

export type CurrentUser = {
  document: string;
  name: string;
  role: Role;
  /** Logged in with the temporary password: must change it before using the system. */
  must_change_password: boolean;
};

/** How each role is written in the interface (docs/diseno.md). */
export const ROLE_LABEL: Record<Role, string> = {
  admin: "Administrador",
  duena: "Dueña",
  contador: "Contador",
};

/** Where someone with a temporary password is sent (src/app/change-password). */
export const CHANGE_PASSWORD_PATH = "/change-password";

type ValidationError = { loc: (string | number)[]; msg: string };

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
    /** 422 errors by field, e.g. { document: "Escribe tu número de documento..." }. */
    public readonly fields: Record<string, string> = {},
    /** The same 422 errors by full path without "body", e.g. { "lineas.0.cantidad": "..." }. */
    public readonly paths: Record<string, string> = {},
    /** 409: id of the record that already exists, so the interface can open it. */
    public readonly existenteId: string | null = null,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/api${path}`, {
    credentials: "same-origin",
    ...init,
    headers: { Accept: "application/json", ...init?.headers },
  });
  if (!response.ok) {
    let message = `La API respondió ${response.status}`;
    const fields: Record<string, string> = {};
    const paths: Record<string, string> = {};
    let existenteId: string | null = null;
    try {
      const body = (await response.json()) as {
        detail?: string | ValidationError[];
        existente_id?: string;
      };
      if (typeof body.detail === "string") message = body.detail;
      if (body.existente_id) existenteId = body.existente_id;
      if (Array.isArray(body.detail)) {
        for (const error of body.detail) {
          fields[String(error.loc.at(-1))] = error.msg;
          paths[error.loc.filter((part) => part !== "body").join(".")] =
            error.msg;
        }
      }
    } catch {
      // Not JSON: keep the generic message.
    }
    throw new ApiError(response.status, message, fields, paths, existenteId);
  }
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

// --- HU01 · Pedidos, clientes y productos ---------------------------------------------

export type ModalidadPago = "contado" | "credito";
export type ModalidadEntrega = "domicilio" | "bodega";

/** Valores de pedidos.estado (docs/arquitectura.md#estados-del-pedido). */
export type EstadoPedido =
  | "registrado"
  | "esperando_cuota_inicial"
  | "cuota_inicial_abonada"
  | "autorizado"
  | "listo_para_recoger"
  | "despachado"
  | "entregado"
  | "cerrado";

/** Valores de pedidos.estado_pago (solo contado). */
export type EstadoPago = "pendiente_de_pago" | "pagado";

export type Cliente = {
  id: string;
  nombre: string;
  telefono: string;
  direccion_trabajo: string;
  direccion_residencia: string;
  numero_local: string | null;
  acepta_whatsapp: boolean;
};

export type ClienteNuevo = Omit<Cliente, "id">;

/** Fila de la sección Clientes: datos del cliente y su saldo pendiente (RN07, lo calcula el backend). */
export type ClienteEnLista = Cliente & { saldo_pendiente: number };

export type Producto = {
  id: string;
  nombre: string;
  marca: string;
  peso: string | null;
  precio_compra: number;
  valor_venta: number;
  existencia: number;
  /** HU02: existencia 0. Lo decide el backend. */
  agotado: boolean;
  /** False: desactivado en Inventario; no sale en Nuevo pedido. */
  activo: boolean;
  /** Precio de compra en cada proveedor, del más alto al más bajo. `precio_compra` es el más alto. */
  proveedores: PrecioProveedor[];
  /** Ruta de la API que entrega la imagen (exige sesión). */
  imagen_url: string;
};

/** Precio de compra de un producto en un proveedor. Sin proveedor: `proveedor_id` null. */
export type PrecioProveedor = {
  proveedor_id: string | null;
  proveedor_nombre: string | null;
  precio_compra: number;
};

/** Editar un producto (sección Inventario). Sin imagen se conserva la actual. */
export type ProductoEditado = {
  nombre: string;
  marca: string;
  peso: string | null;
  valor_venta: number | null;
  proveedores: { proveedor_id: string | null; precio_compra: number | null }[];
  imagen: string | null;
};

/** Motivos de un ajuste de existencia (backend/reglas/inventario.py, MOTIVOS_AJUSTE). */
export type MotivoAjuste = "conteo" | "danado" | "correccion" | "otro";

export type AjusteNuevo = {
  existencia: number | null;
  motivo: MotivoAjuste | null;
  nota: string | null;
};

export type Ajuste = {
  id: string;
  existencia_anterior: number;
  existencia_nueva: number;
  motivo: MotivoAjuste;
  motivo_texto: string;
  nota: string | null;
  usuario_nombre: string | null;
  creado_en: string;
};

export type ProductoNuevo = {
  nombre: string;
  marca: string;
  peso: string | null;
  precio_compra: number | null;
  valor_venta: number | null;
  existencia: number | null;
  proveedor_id: string | null;
  /** Imagen como data URL (data:image/png;base64,...). */
  imagen: string | null;
};

export type Proveedor = { id: string; nombre: string };

export type ClienteResumen = Pick<Cliente, "id" | "nombre" | "telefono">;

export type PedidoNuevo = {
  cliente_id: string | null;
  modalidad_pago: ModalidadPago | null;
  lineas: { producto_id: string; cantidad: number | null }[];
  modalidad_entrega: ModalidadEntrega | null;
  direccion_entrega: string | null;
  fecha_entrega_acordada: string | null;
};

export type Pedido = {
  id: string;
  consecutivo: number;
  cliente: ClienteResumen;
  modalidad_pago: ModalidadPago;
  estado: EstadoPedido;
  estado_pago: EstadoPago | null;
  total: number;
  /** RN01: crédito desde $100.000. Lo decide el backend (HU03). */
  requiere_cuota_inicial: boolean;
  /** HU02: algún producto no alcanzaba con la existencia al guardar el pedido. */
  requiere_compra: boolean;
  modalidad_entrega: ModalidadEntrega | null;
  direccion_entrega: string | null;
  fecha_entrega_acordada: string | null;
  creado_en: string;
  lineas: {
    producto_id: string;
    nombre: string;
    marca: string;
    peso: string | null;
    cantidad: number;
    valor_unitario: number;
    subtotal: number;
    /** HU02: lo verificado al guardar. `null` en pedidos anteriores a HU02 y en cartera. */
    existencia_al_registrar?: number | null;
    disponible?: boolean | null;
    faltantes?: number | null;
  }[];
};

/** Pedido en armado que se manda a calcular (HU03). No se guarda. */
export type PedidoParaCalcular = {
  lineas: { producto_id: string; cantidad: number }[];
  modalidad_pago: ModalidadPago | null;
};

/** Total, cuota inicial (HU03, RN01) y existencias (HU02) calculados por el backend. */
export type CalculoPedido = {
  lineas: {
    producto_id: string;
    cantidad: number;
    valor_unitario: number;
    subtotal: number;
    /** Existencia actual del producto, si alcanza y cuántas unidades faltan (HU02). */
    existencia: number;
    disponible: boolean;
    faltantes: number;
  }[];
  total: number;
  /** `null` mientras no se haya elegido la modalidad de pago. */
  requiere_cuota_inicial: boolean | null;
  requiere_compra: boolean;
};

export type PedidoEnLista = {
  id: string;
  consecutivo: number;
  cliente: ClienteResumen;
  modalidad_pago: ModalidadPago;
  estado: EstadoPedido;
  estado_pago: EstadoPago | null;
  total: number;
  requiere_compra: boolean;
  cantidad_productos: number;
  creado_en: string;
};

// --- HU10 · Cartera -------------------------------------------------------------------

export type EstadoDeuda = "abierta" | "cerrada";

/** Una deuda en la tabla de Cartera. */
export type DeudaEnLista = {
  id: string;
  cliente: ClienteResumen;
  pedido_id: string;
  pedido_consecutivo: number;
  pedido_estado: EstadoPedido;
  creada_en: string;
  valor_total: number;
  saldo: number;
  estado: EstadoDeuda;
};

/** Una deuda con su pedido y productos: saldo = valor_total + costo_envio − cuota_inicial. */
export type Deuda = Omit<DeudaEnLista, "cliente"> & {
  cuota_inicial: number;
  costo_envio: number;
  productos: Pedido["lineas"];
};

/** Deudas de un cliente (la más antigua primero) y su saldo total. Lo usa HU11. */
export type DeudasCliente = {
  cliente: ClienteResumen;
  saldo_total: number;
  deudas: Deuda[];
};

// --- HU11 · Estado de cuenta ----------------------------------------------------------

/** sin_movimientos (E4), al_dia (E3) o con_saldo (E1). La decide el backend. */
export type SituacionEstadoCuenta = "sin_movimientos" | "al_dia" | "con_saldo";

/** Un abono a una deuda. Llegan con HU14; mientras tanto la lista viene vacía. */
export type Abono = {
  id: string;
  valor: number;
  fecha: string;
  medio: string;
};

/** Una compra a crédito: valor_compra = valor_total + costo_envio;
 * saldo = valor_compra − cuota_inicial − abonos. */
export type CompraEstadoCuenta = {
  deuda_id: string;
  pedido_id: string;
  pedido_consecutivo: number;
  fecha_compra: string;
  productos: Pedido["lineas"];
  valor_total: number;
  costo_envio: number;
  valor_compra: number;
  cuota_inicial: number;
  abonos: Abono[];
  saldo: number;
  estado: EstadoDeuda;
};

/** Estado de cuenta de un cliente: compras por fecha (la más antigua primero) y saldo. */
export type EstadoCuenta = {
  cliente: ClienteResumen;
  fecha_consulta: string;
  situacion: SituacionEstadoCuenta;
  saldo_total: number;
  compras: CompraEstadoCuenta[];
};

/** Un archivo descargado de la API, con el nombre que propone el backend. */
export type Archivo = { contenido: Blob; nombre: string };

async function requestArchivo(path: string, nombrePorDefecto: string): Promise<Archivo> {
  const response = await fetch(`/api${path}`, { credentials: "same-origin" });
  if (!response.ok) {
    let message = `La API respondió ${response.status}`;
    try {
      const body = (await response.json()) as { detail?: unknown };
      if (typeof body.detail === "string") message = body.detail;
    } catch {
      // Not JSON: keep the generic message.
    }
    throw new ApiError(response.status, message);
  }
  const disposicion = response.headers.get("Content-Disposition") ?? "";
  const nombre = /filename="([^"]+)"/.exec(disposicion)?.[1] ?? nombrePorDefecto;
  return { contenido: await response.blob(), nombre };
}

// --- Demostración del sprint 1 (solo Administrador; no es una HU) -----------------------

export type EstadoDemo = { cargada: boolean; clientes: ClienteResumen[] };
export type DemoCargada = {
  clientes: ClienteResumen[];
  pedidos: number;
  deudas: number;
  escenarios: string[];
};
export type DemoBorrada = { clientes: number; pedidos: number; deudas: number; productos: number };

function postJson<T>(path: string, body: unknown, method: "POST" | "PUT" = "POST"): Promise<T> {
  return request<T>(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

// --- Inicio por rol (docs/diseno.md, "Paneles por rol") -------------------------------

/** Lo que el Inicio de cada rol necesita. Los conteos y saldos los calcula el backend. */
export type Inicio = {
  cartera_por_cobrar: number;
  clientes_con_saldo: number;
  pedidos_en_curso: number;
  productos_agotados: number;
  esperando_cuota_inicial: number;
  contado_sin_pagar: number;
  requieren_compra: number;
  agotados: { id: string; nombre: string; marca: string }[];
  mayor_saldo: { cliente: ClienteResumen; saldo: number; deudas: number }[];
  deudas_antiguas: number;
  deudas_antiguas_lista: {
    id: string;
    cliente: ClienteResumen;
    pedido_consecutivo: number;
    saldo: number;
    creada_en: string;
    dias: number;
  }[];
};

export const api = {
  health: (init?: RequestInit) => request<Health>("/health", init),
  inicio: (init?: RequestInit) => request<Inicio>("/inicio", init),
  me: (init?: RequestInit) => request<CurrentUser>("/me", init),
  login: (document: string, password: string) =>
    request<CurrentUser>("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ document, password }),
    }),
  changePassword: (currentPassword: string, newPassword: string) =>
    request<CurrentUser>("/auth/password", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        current_password: currentPassword,
        new_password: newPassword,
      }),
    }),
  logout: () => request<void>("/auth/logout", { method: "POST" }),

  buscarCliente: (telefono: string, init?: RequestInit) =>
    request<Cliente>(`/clientes?telefono=${encodeURIComponent(telefono)}`, init),
  registrarCliente: (datos: ClienteNuevo) => postJson<Cliente>("/clientes", datos),
  /** Sección Clientes: todos los clientes por nombre, con su saldo pendiente. */
  clientes: (init?: RequestInit) => request<ClienteEnLista[]>("/clientes/lista", init),
  actualizarCliente: (id: string, datos: ClienteNuevo) =>
    postJson<Cliente>(`/clientes/${encodeURIComponent(id)}`, datos, "PUT"),
  buscarProductos: (texto: string, init?: RequestInit) =>
    request<Producto[]>(`/productos?q=${encodeURIComponent(texto)}`, init),
  /** Sección Inventario (HU02 E3, E4): todos los productos, activos e inactivos. */
  inventario: (texto: string, init?: RequestInit) => {
    const params = new URLSearchParams({ q: texto, limite: "500", activos: "todos" });
    return request<Producto[]>(`/productos?${params.toString()}`, init);
  },
  producto: (id: string, init?: RequestInit) =>
    request<Producto>(`/productos/${encodeURIComponent(id)}`, init),
  registrarProducto: (datos: ProductoNuevo) => postJson<Producto>("/productos", datos),
  editarProducto: (id: string, datos: ProductoEditado) =>
    request<Producto>(`/productos/${encodeURIComponent(id)}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(datos),
    }),
  desactivarProducto: (id: string) =>
    postJson<Producto>(`/productos/${encodeURIComponent(id)}/desactivar`, {}),
  activarProducto: (id: string) =>
    postJson<Producto>(`/productos/${encodeURIComponent(id)}/activar`, {}),
  ajustes: (id: string, init?: RequestInit) =>
    request<Ajuste[]>(`/productos/${encodeURIComponent(id)}/ajustes`, init),
  ajustarExistencia: (id: string, datos: AjusteNuevo) =>
    postJson<Producto>(`/productos/${encodeURIComponent(id)}/ajustes`, datos),
  proveedores: (init?: RequestInit) => request<Proveedor[]>("/proveedores", init),
  /** Pedidos, el más reciente primero. Con `clienteId`, solo los de ese cliente (sección Clientes). */
  pedidos: (init?: RequestInit, clienteId?: string) =>
    request<PedidoEnLista[]>(
      clienteId ? `/pedidos?cliente_id=${encodeURIComponent(clienteId)}` : "/pedidos",
      init,
    ),
  registrarPedido: (datos: PedidoNuevo) => postJson<Pedido>("/pedidos", datos),
  calcularPedido: (datos: PedidoParaCalcular, init?: RequestInit) =>
    request<CalculoPedido>("/pedidos/calculo", {
      ...init,
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(datos),
    }),

  deudas: (estado?: EstadoDeuda, init?: RequestInit) =>
    request<DeudaEnLista[]>(estado ? `/deudas?estado=${estado}` : "/deudas", init),
  deudasCliente: (clienteId: string, init?: RequestInit) =>
    request<DeudasCliente>(`/clientes/${encodeURIComponent(clienteId)}/deudas`, init),

  buscarClientes: (texto: string, init?: RequestInit) =>
    request<ClienteResumen[]>(`/clientes/buscar?q=${encodeURIComponent(texto)}`, init),
  estadoDeCuenta: (clienteId: string, init?: RequestInit) =>
    request<EstadoCuenta>(`/clientes/${encodeURIComponent(clienteId)}/estado-de-cuenta`, init),
  estadoDemo: (init?: RequestInit) => request<EstadoDemo>("/demo/sprint1", init),
  cargarDemo: () => request<DemoCargada>("/demo/sprint1", { method: "POST" }),
  borrarDemo: () => request<DemoBorrada>("/demo/sprint1", { method: "DELETE" }),
  estadoDeCuentaPdf: (clienteId: string) =>
    requestArchivo(
      `/clientes/${encodeURIComponent(clienteId)}/estado-de-cuenta.pdf`,
      "estado-de-cuenta.pdf",
    ),
};
