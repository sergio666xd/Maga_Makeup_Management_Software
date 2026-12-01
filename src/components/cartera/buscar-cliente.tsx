"use client";

import { useEffect, useId, useState } from "react";
import Link from "next/link";
import { ChevronRight, LoaderCircle, Search, X } from "lucide-react";

import { api, type ClienteResumen } from "@/lib/api";
import { formatearTelefono } from "@/lib/formato";
import { cn } from "@/lib/utils";

import { claseCampo, Nota } from "../formulario";

const MIN_CARACTERES = 2;

type Busqueda =
  | { tipo: "inicial" }
  | { tipo: "buscando" }
  | { tipo: "listo"; clientes: ClienteResumen[] }
  | { tipo: "error" };

/**
 * Buscar un cliente por nombre o teléfono para abrir su estado de cuenta (HU11). Incluye a los
 * clientes sin deudas, que no aparecen en la tabla de Cartera (E4).
 */
export function BuscarCliente() {
  const id = useId();
  const [texto, setTexto] = useState("");
  const [busqueda, setBusqueda] = useState<Busqueda>({ tipo: "inicial" });
  const consulta = texto.trim();

  // Busca mientras se escribe (espera 300 ms entre teclas).
  useEffect(() => {
    if (consulta.length < MIN_CARACTERES) {
      // eslint-disable-next-line react-hooks/set-state-in-effect -- limpiar al borrar el texto
      setBusqueda({ tipo: "inicial" });
      return;
    }
    const control = new AbortController();
    setBusqueda({ tipo: "buscando" });
    const temporizador = setTimeout(() => {
      api
        .buscarClientes(consulta, { signal: control.signal, cache: "no-store" })
        .then((clientes) => setBusqueda({ tipo: "listo", clientes }))
        .catch(() => {
          if (!control.signal.aborted) setBusqueda({ tipo: "error" });
        });
    }, 300);
    return () => {
      clearTimeout(temporizador);
      control.abort();
    };
  }, [consulta]);

  return (
    <section aria-labelledby={`${id}-titulo`} className="mt-6 rounded-xl bg-card p-4 shadow-card md:p-5">
      <h2 id={`${id}-titulo`} className="font-serif text-[19px] font-semibold">
        Estado de cuenta
      </h2>
      <p className="mt-1 text-pretty text-sm text-muted-foreground">
        Busca al cliente por su nombre o su teléfono.
      </p>

      <div className="relative mt-3">
        <label htmlFor={`${id}-campo`} className="sr-only">
          Nombre o teléfono del cliente
        </label>
        <span className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground">
          {busqueda.tipo === "buscando" ? (
            <LoaderCircle className="size-[18px] animate-spin" strokeWidth={1.5} aria-hidden="true" />
          ) : (
            <Search className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
          )}
        </span>
        <input
          id={`${id}-campo`}
          type="search"
          autoComplete="off"
          enterKeyHint="search"
          placeholder="Ej.: Laura o 300 555"
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
          aria-describedby={`${id}-ayuda`}
          className={cn(claseCampo, "pl-10 pr-11 [&::-webkit-search-cancel-button]:hidden")}
        />
        {texto && (
          <button
            type="button"
            onClick={() => setTexto("")}
            aria-label="Borrar búsqueda"
            className="absolute right-0.5 top-1/2 inline-flex size-10 -translate-y-1/2 items-center justify-center rounded-lg text-muted-foreground transition-colors duration-150 hover:text-foreground"
          >
            <X className="size-4" strokeWidth={2} aria-hidden="true" />
          </button>
        )}
      </div>

      <div id={`${id}-ayuda`} aria-live="polite" className="mt-3 empty:hidden">
        {consulta.length > 0 && consulta.length < MIN_CARACTERES && (
          <p className="text-[12.5px] text-muted-foreground">
            Escribe al menos {MIN_CARACTERES} letras o números.
          </p>
        )}

        {busqueda.tipo === "error" && (
          <Nota tono="error">No pudimos buscar clientes. Revisa tu conexión e intenta de nuevo.</Nota>
        )}

        {busqueda.tipo === "listo" && busqueda.clientes.length === 0 && (
          <p className="text-sm text-muted-foreground">
            No encontramos clientes con «<span className="break-words">{consulta}</span>».
          </p>
        )}

        {busqueda.tipo === "listo" && busqueda.clientes.length > 0 && (
          <ul className="divide-y divide-border-soft overflow-hidden rounded-lg border border-border-soft">
            {busqueda.clientes.map((cliente) => (
              <li key={cliente.id}>
                <Link
                  href={`/cartera/clientes/${cliente.id}`}
                  className="flex min-h-11 items-center justify-between gap-3 px-3 py-2.5 text-sm transition-colors duration-150 hover:bg-fila-hover"
                >
                  <span className="min-w-0">
                    <span className="block break-words font-medium">{cliente.nombre}</span>
                    <span className="block text-xs tabular-nums text-muted-foreground">
                      {formatearTelefono(cliente.telefono)}
                    </span>
                  </span>
                  <ChevronRight
                    className="size-4 shrink-0 text-muted-foreground"
                    strokeWidth={1.5}
                    aria-hidden="true"
                  />
                </Link>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  );
}
