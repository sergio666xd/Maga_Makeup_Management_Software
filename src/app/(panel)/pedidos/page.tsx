import type { Metadata } from "next";

import { ListaPedidos } from "@/components/pedidos/lista-pedidos";

export const metadata: Metadata = { title: "Pedidos · Maga Make Up" };

export default function PedidosPage() {
  return <ListaPedidos />;
}
