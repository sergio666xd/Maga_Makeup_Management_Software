import type { Metadata } from "next";

import { ListaInventario } from "@/components/inventario/lista-inventario";

export const metadata: Metadata = { title: "Inventario · Maga Make Up" };

export default function InventarioPage() {
  return <ListaInventario />;
}
