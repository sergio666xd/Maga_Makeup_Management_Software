"use client";

import { useEffect, useId, useRef, useState, type KeyboardEvent } from "react";
import {
  Ellipsis,
  History,
  PackageCheck,
  PackageX,
  PencilLine,
  SlidersHorizontal,
  type LucideIcon,
} from "lucide-react";

import type { Producto } from "@/lib/api";
import { cn } from "@/lib/utils";

import { claseBoton } from "../formulario";

export type Accion = "editar" | "ajustar" | "historial" | "desactivar" | "activar";

type Opcion = { accion: Accion; texto: string; Icono: LucideIcon };

function opcionesDe(producto: Producto): Opcion[] {
  if (!producto.activo) {
    return [
      { accion: "activar", texto: "Reactivar", Icono: PackageCheck },
      { accion: "editar", texto: "Editar", Icono: PencilLine },
      { accion: "historial", texto: "Ver historial", Icono: History },
    ];
  }
  return [
    { accion: "editar", texto: "Editar", Icono: PencilLine },
    { accion: "ajustar", texto: "Ajustar existencia", Icono: SlidersHorizontal },
    { accion: "historial", texto: "Ver historial", Icono: History },
    { accion: "desactivar", texto: "Desactivar", Icono: PackageX },
  ];
}

/**
 * Menú de acciones de un producto (botón "⋯"). Se navega con flechas, se cierra con Esc o al
 * hacer clic fuera, y devuelve el foco al botón.
 */
export function MenuAcciones({
  producto,
  onAccion,
}: {
  producto: Producto;
  onAccion: (accion: Accion) => void;
}) {
  const [abierto, setAbierto] = useState(false);
  const contenedor = useRef<HTMLDivElement>(null);
  const boton = useRef<HTMLButtonElement>(null);
  const items = useRef<(HTMLButtonElement | null)[]>([]);
  const id = useId();
  const opciones = opcionesDe(producto);

  useEffect(() => {
    if (!abierto) return;
    items.current[0]?.focus();
    function fuera(evento: PointerEvent) {
      if (!contenedor.current?.contains(evento.target as Node)) setAbierto(false);
    }
    document.addEventListener("pointerdown", fuera);
    return () => document.removeEventListener("pointerdown", fuera);
  }, [abierto]);

  function teclas(evento: KeyboardEvent<HTMLDivElement>) {
    const actual = items.current.indexOf(document.activeElement as HTMLButtonElement);
    if (evento.key === "Escape") {
      evento.preventDefault();
      setAbierto(false);
      boton.current?.focus();
    } else if (evento.key === "ArrowDown" || evento.key === "ArrowUp") {
      evento.preventDefault();
      const paso = evento.key === "ArrowDown" ? 1 : -1;
      items.current[(actual + paso + opciones.length) % opciones.length]?.focus();
    } else if (evento.key === "Tab") {
      setAbierto(false);
    }
  }

  return (
    <div ref={contenedor} className="relative inline-block" onKeyDown={teclas}>
      <button
        ref={boton}
        type="button"
        aria-haspopup="menu"
        aria-expanded={abierto}
        aria-controls={abierto ? id : undefined}
        aria-label={`Acciones de ${producto.nombre}`}
        onClick={() => setAbierto((a) => !a)}
        className={cn(claseBoton.fantasma, abierto && "bg-muted text-foreground")}
      >
        <Ellipsis className="size-5" strokeWidth={1.5} aria-hidden="true" />
      </button>
      {abierto && (
        <div
          id={id}
          role="menu"
          aria-label={`Acciones de ${producto.nombre}`}
          className="absolute right-0 top-full z-20 mt-1 w-52 rounded-xl border border-border-soft bg-card p-1 shadow-card"
        >
          {opciones.map(({ accion, texto, Icono }, i) => (
            <button
              key={accion}
              ref={(el) => {
                items.current[i] = el;
              }}
              type="button"
              role="menuitem"
              onClick={() => {
                setAbierto(false);
                boton.current?.focus();
                onAccion(accion);
              }}
              className={cn(
                "flex h-10 w-full items-center gap-2.5 rounded-lg px-3 text-left text-sm transition-colors duration-150 hover:bg-muted focus-visible:bg-muted",
                accion === "desactivar" && "text-estado-error-foreground",
              )}
            >
              <Icono className="size-[18px] shrink-0" strokeWidth={1.5} aria-hidden="true" />
              {texto}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
