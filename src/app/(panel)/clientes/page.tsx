import type { Metadata } from "next";

import { ListaClientes } from "@/components/clientes/lista-clientes";

export const metadata: Metadata = { title: "Clientes · Maga Make Up" };

export default function ClientesPage() {
  return <ListaClientes />;
}
