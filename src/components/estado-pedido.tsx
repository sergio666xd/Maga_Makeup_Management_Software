import type { EstadoPago, EstadoPedido as Estado } from "@/lib/api";
import { cn } from "@/lib/utils";

type Tono =
  | "neutro"
  | "advertencia"
  | "marca"
  | "informacion"
  | "ciruela"
  | "exito"
  | "apagado";

/** Nombre legible y tono de cada estado (docs/diseno.md, "Badges de estado del pedido"). */
const ESTADOS: Record<Estado | EstadoPago, { texto: string; tono: Tono }> = {
  registrado: { texto: "Registrado", tono: "neutro" },
  cuota_inicial_por_fijar: { texto: "Cuota inicial por fijar", tono: "advertencia" },
  esperando_cuota_inicial: { texto: "Esperando cuota inicial", tono: "advertencia" },
  cuota_inicial_abonada: { texto: "Cuota Inicial Abonada", tono: "marca" },
  autorizado: { texto: "Autorizado", tono: "informacion" },
  listo_para_recoger: { texto: "Listo para recoger", tono: "ciruela" },
  despachado: { texto: "Despachado", tono: "informacion" },
  entregado: { texto: "Entregado", tono: "exito" },
  cerrado: { texto: "Cerrado", tono: "apagado" },
  pendiente_de_pago: { texto: "Pendiente de pago", tono: "advertencia" },
  pagado: { texto: "Pagado", tono: "exito" },
};

const TONOS: Record<Tono, string> = {
  neutro: "bg-estado-neutro text-estado-neutro-foreground",
  advertencia: "bg-estado-advertencia text-estado-advertencia-foreground",
  marca: "bg-estado-marca text-estado-marca-foreground",
  informacion: "bg-estado-informacion text-estado-informacion-foreground",
  ciruela: "bg-estado-ciruela text-estado-ciruela-foreground",
  exito: "bg-estado-exito text-estado-exito-foreground",
  apagado: "bg-estado-apagado text-estado-apagado-foreground",
};

/** Nombre legible de un estado, para filtros y textos. */
export function nombreEstado(estado: Estado | EstadoPago): string {
  return ESTADOS[estado].texto;
}

/** Único lugar que traduce el estado de la API a texto y color. Nunca solo color: lleva texto. */
export function EstadoPedido({
  estado,
  className,
}: {
  estado: Estado | EstadoPago;
  className?: string;
}) {
  const { texto, tono } = ESTADOS[estado];
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 whitespace-nowrap rounded-full px-2.5 py-1 text-xs font-medium",
        TONOS[tono],
        className,
      )}
    >
      <span className="size-1.5 rounded-full bg-current" aria-hidden="true" />
      {texto}
    </span>
  );
}

/** Disponibilidad de inventario (HU02, docs/diseno.md "Badges de inventario"). */
const INVENTARIO = {
  disponible: { texto: "Disponible", tono: "exito" },
  agotado: { texto: "Agotado", tono: "advertencia" },
  requiere_compra: { texto: "Requiere compra", tono: "advertencia" },
  // Sección Inventario: desactivado, no sale en Nuevo pedido.
  inactivo: { texto: "Inactivo", tono: "apagado" },
} as const satisfies Record<string, { texto: string; tono: Tono }>;

export type Inventario = keyof typeof INVENTARIO;

/** Badge de disponibilidad de un producto o de un pedido. Siempre con texto, nunca solo color. */
export function BadgeInventario({ valor, className }: { valor: Inventario; className?: string }) {
  const { texto, tono } = INVENTARIO[valor];
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 whitespace-nowrap rounded-full px-2.5 py-1 text-xs font-medium",
        TONOS[tono],
        className,
      )}
    >
      <span className="size-1.5 rounded-full bg-current" aria-hidden="true" />
      {texto}
    </span>
  );
}
