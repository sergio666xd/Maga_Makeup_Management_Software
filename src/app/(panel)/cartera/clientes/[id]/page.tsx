import { Suspense } from "react";
import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { EsqueletoEstadoCuenta, EstadoCuenta } from "@/components/cartera/estado-cuenta";

export const metadata: Metadata = { title: "Estado de cuenta · Maga Make Up" };

// Primera ruta dinámica del panel: el menú del layout lee la URL con usePathname() fuera de
// <Suspense> y Next lo marca como bloqueante. La ruta igual se arma en el navegador (los datos
// llegan de la API), así que se permite bloquear solo aquí sin tocar el layout compartido.
export const instant = false;

/**
 * Estado de cuenta de un cliente (HU11). El `id` de la URL se lee dentro de <Suspense> para que
 * el resto de la página no dependa de un cliente en particular (Cache Components). El id es un
 * entero (1, 2, 3...); cualquier otra cosa en la URL es una página que no existe.
 */
export default function EstadoCuentaPage({ params }: PageProps<"/cartera/clientes/[id]">) {
  return (
    <Suspense fallback={<EsqueletoEstadoCuenta />}>
      {params.then(({ id }) => {
        if (!/^[1-9][0-9]*$/.test(id)) notFound();
        return <EstadoCuenta clienteId={Number(id)} />;
      })}
    </Suspense>
  );
}
