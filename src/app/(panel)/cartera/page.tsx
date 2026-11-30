import type { Metadata } from "next";

import { ListaDeudas } from "@/components/cartera/lista-deudas";

export const metadata: Metadata = { title: "Cartera · Maga Make Up" };

export default function CarteraPage() {
  return <ListaDeudas />;
}
