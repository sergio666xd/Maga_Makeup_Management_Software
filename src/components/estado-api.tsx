"use client";

import { useCallback, useEffect, useState } from "react";
import { CircleAlert, CircleCheck, RotateCw } from "lucide-react";

import { api, type Salud } from "@/lib/api";

type Estado =
  | { tipo: "cargando" }
  | { tipo: "ok"; salud: Salud }
  | { tipo: "error" };

/** Muestra si la API (FastAPI en /api) responde. Sirve para verificar cada despliegue. */
export function EstadoApi() {
  const [estado, setEstado] = useState<Estado>({ tipo: "cargando" });

  const consultar = useCallback(async (signal?: AbortSignal) => {
    setEstado({ tipo: "cargando" });
    try {
      const salud = await api.salud({ signal, cache: "no-store" });
      setEstado({ tipo: "ok", salud });
    } catch (error) {
      if (signal?.aborted) return;
      console.error(error);
      setEstado({ tipo: "error" });
    }
  }, []);

  useEffect(() => {
    const controlador = new AbortController();
    // eslint-disable-next-line react-hooks/set-state-in-effect -- carga inicial desde la API
    void consultar(controlador.signal);
    return () => controlador.abort();
  }, [consultar]);

  return (
    <section
      aria-labelledby="estado-sistema"
      aria-live="polite"
      className="rounded-xl bg-card p-5 shadow-card"
    >
      <h2 id="estado-sistema" className="font-serif text-xl font-semibold">
        Estado del sistema
      </h2>

      {estado.tipo === "cargando" && (
        <div className="mt-4 space-y-2" aria-label="Consultando la API">
          <div className="h-7 w-36 animate-pulse rounded-full bg-muted" />
          <div className="h-4 w-56 animate-pulse rounded bg-muted" />
        </div>
      )}

      {estado.tipo === "ok" && (
        <div className="mt-4 space-y-2">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-estado-exito px-3 py-1 text-[12.5px] font-medium text-estado-exito-foreground">
            <CircleCheck className="size-4" strokeWidth={2} aria-hidden="true" />
            API en línea
          </span>
          <p className="text-sm text-muted-foreground">
            El servidor respondió correctamente · versión{" "}
            <span className="tabular-nums">{estado.salud.version}</span>
          </p>
        </div>
      )}

      {estado.tipo === "error" && (
        <div className="mt-4 space-y-3">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-estado-error px-3 py-1 text-[12.5px] font-medium text-estado-error-foreground">
            <CircleAlert className="size-4" strokeWidth={2} aria-hidden="true" />
            Sin conexión con la API
          </span>
          <p className="text-pretty text-sm text-muted-foreground">
            No pudimos contactar el servidor. Revisa tu conexión e inténtalo de nuevo.
          </p>
          <button
            type="button"
            onClick={() => void consultar()}
            className="inline-flex h-10 items-center gap-2 rounded-lg border border-border bg-card px-4 text-sm font-medium transition-[background-color,transform] duration-150 hover:bg-muted active:scale-[0.96]"
          >
            <RotateCw className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
            Reintentar conexión
          </button>
        </div>
      )}
    </section>
  );
}
