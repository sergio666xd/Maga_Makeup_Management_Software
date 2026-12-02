"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { House, Package, ShoppingBag, Users, Wallet } from "lucide-react";

import { cn } from "@/lib/utils";

/**
 * Secciones del panel. Una sección aparece cuando su primera HU está en main
 * (docs/diseno.md, sección 5). Por ahora: Inicio, Pedidos (HU01), Clientes (sección de apoyo
 * sin HU), Cartera (HU10) e Inventario (HU02).
 */
const SECCIONES = [
  { ruta: "/", texto: "Inicio", Icono: House },
  { ruta: "/pedidos", texto: "Pedidos", Icono: ShoppingBag },
  { ruta: "/clientes", texto: "Clientes", Icono: Users },
  { ruta: "/cartera", texto: "Cartera", Icono: Wallet },
  { ruta: "/inventario", texto: "Inventario", Icono: Package },
] as const;

export function MenuPanel() {
  const ruta = usePathname();

  return (
    <nav aria-label="Secciones" className="mt-6">
      <ul className="flex flex-wrap gap-1">
        {SECCIONES.map(({ ruta: destino, texto, Icono }) => {
          const activa = destino === "/" ? ruta === "/" : ruta.startsWith(destino);
          return (
            <li key={destino}>
              <Link
                href={destino}
                aria-current={activa ? "page" : undefined}
                className={cn(
                  "inline-flex h-10 items-center gap-2 rounded-lg px-3 text-sm font-medium transition-colors duration-150",
                  activa
                    ? "bg-card text-foreground shadow-card"
                    : "text-muted-foreground hover:text-foreground",
                )}
              >
                <Icono
                  className={cn("size-[18px]", activa && "text-primary")}
                  strokeWidth={1.5}
                  aria-hidden="true"
                />
                {texto}
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
