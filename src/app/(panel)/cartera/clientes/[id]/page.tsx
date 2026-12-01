import { Suspense } from "react";
import type { Metadata } from "next";

import { EsqueletoEstadoCuenta, EstadoCuenta } from "@/components/cartera/estado-cuenta";

export const metadata: Metadata = { title: "Estado de cuenta · Maga Make Up" };

// Primera ruta dinámica del panel: el menú del layout lee la URL con usePathname() fuera de
// <Suspense> y Next lo marca como bloqueante. La ruta igual se arma en el navegador (los datos
// llegan de la API), así que se permite bloquear solo aquí sin tocar el layout compartido.
export const instant = false;

/**
 * Estado de cuenta de un cliente (HU11). El `id` de la URL se lee dentro de <Suspense> para que
 * el resto de la página no dependa de un cliente en particular (Cache Components).
 */
export default function EstadoCuentaPage({ params }: PageProps<"/cartera/clientes/[id]">) {
  return (
    <Suspense fallback={<EsqueletoEstadoCuenta />}>
      {params.then(({ id }) => (
        <EstadoCuenta clienteId={id} />
      ))}
    </Suspense>
  );
}
