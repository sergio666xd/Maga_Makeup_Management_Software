"use client";

import { useCallback, useEffect, useState } from "react";
import { CircleAlert, CircleCheck, RotateCw } from "lucide-react";

import { api, type Health } from "@/lib/api";

type State = { kind: "loading" } | { kind: "ok"; health: Health } | { kind: "error" };

/** Shows whether the API (FastAPI under /api) responds. Useful to check each deploy. */
export function ApiStatus() {
  const [state, setState] = useState<State>({ kind: "loading" });

  const check = useCallback(async (signal?: AbortSignal) => {
    setState({ kind: "loading" });
    try {
      const health = await api.health({ signal, cache: "no-store" });
      setState({ kind: "ok", health });
    } catch (error) {
      if (signal?.aborted) return;
      console.error(error);
      setState({ kind: "error" });
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    // eslint-disable-next-line react-hooks/set-state-in-effect -- initial load from the API
    void check(controller.signal);
    return () => controller.abort();
  }, [check]);

  return (
    <section
      aria-labelledby="system-status"
      aria-live="polite"
      className="rounded-xl bg-card p-5 shadow-card"
    >
      <h2 id="system-status" className="font-serif text-xl font-semibold">
        Estado del sistema
      </h2>

      {state.kind === "loading" && (
        <div className="mt-4 space-y-2" aria-label="Consultando la API">
          <div className="h-7 w-36 animate-pulse rounded-full bg-muted" />
          <div className="h-4 w-56 animate-pulse rounded bg-muted" />
        </div>
      )}

      {state.kind === "ok" && (
        <div className="mt-4 space-y-2">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-estado-exito px-3 py-1 text-[12.5px] font-medium text-estado-exito-foreground">
            <CircleCheck className="size-4" strokeWidth={2} aria-hidden="true" />
            API en línea
          </span>
          <p className="text-sm text-muted-foreground">
            El servidor respondió correctamente · versión{" "}
            <span className="tabular-nums">{state.health.version}</span>
          </p>
        </div>
      )}

      {state.kind === "error" && (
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
            onClick={() => void check()}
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
