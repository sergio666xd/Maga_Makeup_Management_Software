import type { EstadoDeuda as Estado, SituacionEstadoCuenta } from "@/lib/api";
import { cn } from "@/lib/utils";

/**
 * Único lugar que traduce el estado de una deuda y la situación del estado de cuenta a texto y
 * color (docs/diseno.md, tabla de estados: "Al día" va en éxito). Nunca solo color: lleva texto.
 */
const TEXTOS: Record<Estado | Exclude<SituacionEstadoCuenta, "sin_movimientos">, string> = {
  abierta: "Abierta",
  cerrada: "Cerrada",
  al_dia: "Al día",
  con_saldo: "Con saldo pendiente",
};

const TONOS: Record<keyof typeof TEXTOS, string> = {
  abierta: "bg-estado-advertencia text-estado-advertencia-foreground",
  cerrada: "bg-estado-apagado text-estado-apagado-foreground",
  al_dia: "bg-estado-exito text-estado-exito-foreground",
  con_saldo: "bg-estado-advertencia text-estado-advertencia-foreground",
};

export function EstadoDeuda({
  estado,
  className,
}: {
  estado: keyof typeof TEXTOS;
  className?: string;
}) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 whitespace-nowrap rounded-full px-2.5 py-1 text-xs font-medium",
        TONOS[estado],
        className,
      )}
    >
      <span className="size-1.5 rounded-full bg-current" aria-hidden="true" />
      {TEXTOS[estado]}
    </span>
  );
}
