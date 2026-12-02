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

function esActiva(ruta: string, destino: string): boolean {
  return destino === "/" ? ruta === "/" : ruta.startsWith(destino);
}

/**
 * Menú del panel. En escritorio (desde 820 px) es una fila de pestañas bajo el logo; en celular
 * es una barra fija abajo con ícono y nombre, a la mano del pulgar (decisión de Sergio, 2 dic 2026;
 * docs/diseno.md, sección 5). Cuando haya más de 5 secciones, la quinta pasa a ser "Más".
 */
export function MenuPanel() {
  const ruta = usePathname();

  return (
    <>
      <nav aria-label="Secciones" className="mt-6 hidden md:block">
        <ul className="flex flex-wrap gap-1">
          {SECCIONES.map(({ ruta: destino, texto, Icono }) => {
            const activa = esActiva(ruta, destino);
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

      <nav
        aria-label="Secciones"
        className="fixed inset-x-0 bottom-0 z-40 border-t border-border-soft bg-background/95 pb-[env(safe-area-inset-bottom)] backdrop-blur md:hidden"
      >
        <ul className="grid grid-cols-5">
          {SECCIONES.map(({ ruta: destino, texto, Icono }) => {
            const activa = esActiva(ruta, destino);
            return (
              <li key={destino} className="min-w-0">
                <Link
                  href={destino}
                  aria-current={activa ? "page" : undefined}
                  className={cn(
                    "flex h-16 flex-col items-center justify-center gap-1 text-[11px] font-medium transition-colors duration-150",
                    activa ? "text-foreground" : "text-muted-foreground",
                  )}
                >
                  <span
                    className={cn(
                      "flex h-7 w-12 items-center justify-center rounded-full transition-colors duration-150",
                      activa && "bg-estado-marca text-primary",
                    )}
                  >
                    <Icono className="size-5" strokeWidth={activa ? 2 : 1.5} aria-hidden="true" />
                  </span>
                  <span className="max-w-full truncate px-0.5">{texto}</span>
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
    </>
  );
}
