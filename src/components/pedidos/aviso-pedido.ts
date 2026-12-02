import type { Pedido } from "@/lib/api";
import { formatearPesos } from "@/lib/formato";

import { nombreEstado } from "../estado-pedido";

/** Aviso al guardar un pedido (HU01, HU03 y el resultado del inventario de HU02, E1 y E2). */
export function avisoPedidoRegistrado(pedido: Pedido): string {
  const partes = [`Pedido #${pedido.consecutivo} registrado por ${formatearPesos(pedido.total)}.`];
  if (pedido.requiere_cuota_inicial) partes.push(`Queda en «${nombreEstado(pedido.estado)}».`);
  partes.push(
    pedido.requiere_compra ? "Requiere compra al proveedor." : "No requiere compra al proveedor.",
  );
  return partes.join(" ");
}
