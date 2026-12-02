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
    try {
      const body = (await response.json()) as {
        detail?: string | ValidationError[];
      };
      if (typeof body.detail === "string") message = body.detail;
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
    throw new ApiError(response.status, message, fields, paths);
  }
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

// --- HU01 · Pedidos, clientes y productos ---------------------------------------------

export type ModalidadPago = "contado" | "credito";
export type ModalidadEntrega = "domicilio" | "bodega";

/** RN04: medios de pago aceptados. */
export type MedioPago =
  | "efectivo"
  | "transferencia_bancolombia"
  | "transferencia_nequi";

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
  ultimo_envio_estado_cuenta?: string | null;
};

export type ClienteNuevo = Omit<Cliente, "id" | "ultimo_envio_estado_cuenta">;

export type Producto = {
  id: string;
  nombre: string;
  marca: string;
  peso: string | null;
  precio_compra: number;
  valor_venta: number;
  existencia: number;
  proveedor_id: string | null;
  proveedor_nombre: string | null;
  /** Ruta de la API que entrega la imagen (exige sesión). */
  imagen_url: string;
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

export type Pago = {
  id: string;
  tipo: "cuota_inicial" | "contado";
  valor: number;
  fecha: string;
  medio: MedioPago;
  comprobante: string | null;
};

export type PagoContadoNuevo = {
  valor: number | null;
  fecha: string;
  medio: MedioPago | null;
  comprobante: string | null;
};

export type Pedido = {
  id: string;
  consecutivo: number;
  cliente: ClienteResumen;
  modalidad_pago: ModalidadPago;
  estado: EstadoPedido;
  estado_pago: EstadoPago | null;
  pago_contado?: Pago | null;
  total: number;
  /** RN01: crédito desde $100.000. Lo decide el backend (HU03). */
  requiere_cuota_inicial: boolean;
  /** HU02: true si al menos un producto no tiene existencia suficiente. */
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
    existencia?: number | null;
    disponible?: boolean | null;
    faltantes?: number | null;
  }[];
};

/** Pedido en armado que se manda a calcular (HU03). No se guarda. */
export type PedidoParaCalcular = {
  lineas: { producto_id: string; cantidad: number }[];
  modalidad_pago: ModalidadPago | null;
};

/** Total, cuota inicial (HU03) y disponibilidad de inventario (HU02). */
export type CalculoPedido = {
  lineas: {
    producto_id: string;
    cantidad: number;
    valor_unitario: number;
    subtotal: number;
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

// --- HU11 y HU12 · Estado de cuenta y envío por WhatsApp ------------------------------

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
  ultimo_envio?: string | null;
  compras: CompraEstadoCuenta[];
};

export type EstadoEntregaWhatsApp = "sent" | "delivered" | "read" | "failed";

/** Registro de un envío de estado de cuenta en PDF por WhatsApp (HU12). */
export type EnvioEstadoCuenta = {
  id: string;
  cliente_id: string;
  cliente_nombre: string;
  cliente_telefono: string;
  fecha: string;
  saldo_enviado: number;
  whatsapp_message_id: string | null;
  estado_entrega: EstadoEntregaWhatsApp;
};

/** Resultado del envío quincenal de estados de cuenta por WhatsApp (HU12 E1, E4). */
export type ResultadoEnvioMasivo = {
  fecha_envio: string;
  enviados: number;
  omitidos_al_dia: number;
  fallidos: number;
  detalles: EnvioEstadoCuenta[];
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

function postJson<T>(path: string, body: unknown): Promise<T> {
  return request<T>(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export const api = {
  health: (init?: RequestInit) => request<Health>("/health", init),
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
  obtenerCliente: (clienteId: string, init?: RequestInit) =>
    request<Cliente>(`/clientes/${encodeURIComponent(clienteId)}`, init),
  registrarCliente: (datos: ClienteNuevo) => postJson<Cliente>("/clientes", datos),
  buscarProductos: (texto: string, init?: RequestInit) =>
    request<Producto[]>(`/productos?q=${encodeURIComponent(texto)}`, init),
  registrarProducto: (datos: ProductoNuevo) => postJson<Producto>("/productos", datos),
  proveedores: (init?: RequestInit) => request<Proveedor[]>("/proveedores", init),
  pedidos: (init?: RequestInit) => request<PedidoEnLista[]>("/pedidos", init),
  obtenerPedido: (pedidoId: string, init?: RequestInit) =>
    request<Pedido>(`/pedidos/${encodeURIComponent(pedidoId)}`, init),
  registrarPedido: (datos: PedidoNuevo) => postJson<Pedido>("/pedidos", datos),
  registrarPagoContado: (pedidoId: string, datos: PagoContadoNuevo) =>
    postJson<Pedido>(`/pedidos/${encodeURIComponent(pedidoId)}/pago-contado`, datos),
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
  enviarEstadoCuenta: (clienteId: string) =>
    request<EnvioEstadoCuenta>(
      `/clientes/${encodeURIComponent(clienteId)}/estado-de-cuenta/enviar`,
      { method: "POST" },
    ),
  enviarEstadosCuentaQuincenal: () =>
    request<ResultadoEnvioMasivo>("/cartera/enviar-estados-cuenta", {
      method: "POST",
    }),
  estadoDemo: (init?: RequestInit) => request<EstadoDemo>("/demo/sprint1", init),
  cargarDemo: () => request<DemoCargada>("/demo/sprint1", { method: "POST" }),
  borrarDemo: () => request<DemoBorrada>("/demo/sprint1", { method: "DELETE" }),
  estadoDeCuentaPdf: (clienteId: string) =>
    requestArchivo(
      `/clientes/${encodeURIComponent(clienteId)}/estado-de-cuenta.pdf`,
      "estado-de-cuenta.pdf",
    ),
};
