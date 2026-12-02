"use client";

import { useCallback, useEffect, useState } from "react";
import { CircleAlert, History, RotateCw } from "lucide-react";

import { api, type Ajuste, type Producto } from "@/lib/api";
import { formatearFechaConAnio, formatearFechaHora } from "@/lib/formato";

import { claseBoton } from "../formulario";

type Carga = { tipo: "cargando" } | { tipo: "listo"; ajustes: Ajuste[] } | { tipo: "error" };

/** Historial de ajustes manuales de existencia de un producto, del más reciente al más antiguo. */
export function HistorialAjustes({
  producto,
  onAjustar,
}: {
  producto: Producto;
  onAjustar: () => void;
}) {
  const [carga, setCarga] = useState<Carga>({ tipo: "cargando" });

  const cargar = useCallback(
    async (signal?: AbortSignal) => {
      setCarga({ tipo: "cargando" });
      try {
        setCarga({ tipo: "listo", ajustes: await api.ajustes(producto.id, { signal }) });
      } catch {
        if (!signal?.aborted) setCarga({ tipo: "error" });
      }
    },
    [producto.id],
  );

  useEffect(() => {
    const control = new AbortController();
    // eslint-disable-next-line react-hooks/set-state-in-effect -- carga desde la API
    void cargar(control.signal);
    return () => control.abort();
  }, [cargar]);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg bg-muted px-4 py-3 text-sm">
        <div>
          <p className="font-medium">{producto.nombre}</p>
          <p className="mt-0.5 text-muted-foreground">
            Existencia actual{" "}
            <span className="font-medium tabular-nums text-foreground">{producto.existencia}</span>
          </p>
        </div>
        {producto.activo && (
          <button type="button" onClick={onAjustar} className={claseBoton.secundario}>
            Ajustar existencia
          </button>
        )}
      </div>

      {carga.tipo === "cargando" && (
        <div className="space-y-3" aria-label="Cargando historial">
          {Array.from({ length: 3 }, (_, i) => (
            <div key={i} className="h-16 animate-pulse rounded-lg bg-muted" />
          ))}
        </div>
      )}

      {carga.tipo === "error" && (
        <div role="alert" className="flex flex-wrap items-center justify-between gap-3">
          <p className="flex items-center gap-2 text-sm">
            <CircleAlert className="size-5 text-estado-error-foreground" strokeWidth={1.5} aria-hidden="true" />
            No pudimos cargar el historial.
          </p>
          <button type="button" onClick={() => void cargar()} className={claseBoton.secundario}>
            <RotateCw className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
            Reintentar
          </button>
        </div>
      )}

      {carga.tipo === "listo" && carga.ajustes.length === 0 && (
        <div className="flex flex-col items-center px-4 py-10 text-center">
          <History className="size-8 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />
          <p className="mt-3 font-serif text-lg font-semibold">Aún no hay ajustes</p>
          <p className="mt-1 max-w-xs text-pretty text-sm text-muted-foreground">
            Aquí quedan los cambios de existencia hechos a mano, con su motivo, quién y cuándo.
          </p>
        </div>
      )}

      {carga.tipo === "listo" && carga.ajustes.length > 0 && (
        <ol className="divide-y divide-border-soft rounded-lg border border-border-soft">
          {carga.ajustes.map((ajuste) => {
            const diferencia = ajuste.existencia_nueva - ajuste.existencia_anterior;
            return (
              <li key={ajuste.id} className="space-y-1 px-4 py-3 text-sm">
                <div className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
                  <p className="font-medium">{ajuste.motivo_texto}</p>
                  <p className="tabular-nums">
                    {ajuste.existencia_anterior} → {ajuste.existencia_nueva}{" "}
                    <span className="text-muted-foreground">
                      ({diferencia > 0 ? "+" : "−"}
                      {Math.abs(diferencia)})
                    </span>
                  </p>
                </div>
                {ajuste.nota && <p className="text-pretty break-words">{ajuste.nota}</p>}
                <p className="text-xs text-muted-foreground">
                  <time dateTime={ajuste.creado_en} title={formatearFechaConAnio(ajuste.creado_en)}>
                    {formatearFechaHora(ajuste.creado_en)}
                  </time>
                  {ajuste.usuario_nombre && ` · ${ajuste.usuario_nombre}`}
                </p>
              </li>
            );
          })}
        </ol>
      )}
    </div>
  );
}
