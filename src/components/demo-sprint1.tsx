"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ChevronRight, Database, LoaderCircle, Trash2 } from "lucide-react";

import { api, ApiError, type EstadoDemo } from "@/lib/api";
import { formatearTelefono } from "@/lib/formato";
import { cn } from "@/lib/utils";

import { claseBoton, Nota, Toast } from "./formulario";
import { useCurrentUser } from "./session-panel";

type Carga = { tipo: "cargando" } | { tipo: "listo"; estado: EstadoDemo } | { tipo: "error" };
type Accion = "inactiva" | "cargando" | "confirmar_borrado" | "borrando";

/** Qué muestra cada cliente de demostración (backend/servicios/demo.py). */
const QUE_MUESTRA: Record<string, string> = {
  "3990000001": "Con saldo: dos deudas generadas por HU10",
  "3990000002": "Al día: deuda cerrada en $0",
  "3990000003": "Sin movimientos: pedido a crédito sin entregar",
};

/**
 * Datos de demostración del sprint 1, solo para el Administrador. Crean pedidos que ya pasaron
 * por los estados de HU04 y HU08 (sprint 2) para mostrar HU10 y HU11 en el despliegue. No es una
 * HU: se quita cuando esas HU estén en main (docs/arquitectura.md, "Demostración del sprint 1").
 */
export function DemoSprint1() {
  const usuario = useCurrentUser();
  const esAdmin = usuario?.role === "admin";
  const [carga, setCarga] = useState<Carga>({ tipo: "cargando" });
  const [accion, setAccion] = useState<Accion>("inactiva");
  const [error, setError] = useState<string | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);
  const cerrarAviso = useCallback(() => setAviso(null), []);

  const consultar = useCallback(async (signal?: AbortSignal) => {
    try {
      const estado = await api.estadoDemo({ signal, cache: "no-store" });
      setCarga({ tipo: "listo", estado });
    } catch {
      if (!signal?.aborted) setCarga({ tipo: "error" });
    }
  }, []);

  useEffect(() => {
    if (!esAdmin) return;
    const control = new AbortController();
    // eslint-disable-next-line react-hooks/set-state-in-effect -- carga inicial desde la API
    void consultar(control.signal);
    return () => control.abort();
  }, [esAdmin, consultar]);

  if (!esAdmin) return null;

  async function cargar() {
    setAccion("cargando");
    setError(null);
    try {
      const r = await api.cargarDemo();
      setAviso(
        `Cargamos ${r.clientes.length} clientes, ${r.pedidos} pedidos y ${r.deudas} deudas de demostración.`,
      );
      await consultar();
    } catch (causa) {
      setError(
        causa instanceof ApiError && causa.status === 409
          ? causa.message
          : "No pudimos cargar los datos de demostración. Intenta de nuevo.",
      );
    } finally {
      setAccion("inactiva");
    }
  }

  async function borrar() {
    setAccion("borrando");
    setError(null);
    try {
      const r = await api.borrarDemo();
      setAviso(
        `Borramos ${r.clientes} clientes, ${r.pedidos} pedidos y ${r.deudas} deudas de demostración.`,
      );
      await consultar();
    } catch {
      setError("No pudimos borrar los datos de demostración. Intenta de nuevo.");
    } finally {
      setAccion("inactiva");
    }
  }

  const cargada = carga.tipo === "listo" && carga.estado.cargada;
  const ocupado = accion === "cargando" || accion === "borrando";

  return (
    <section
      aria-labelledby="demo-titulo"
      className="rounded-xl border border-dashed border-border bg-card p-5 shadow-card"
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0 max-w-2xl">
          <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
            Solo Administrador
          </p>
          <h2 id="demo-titulo" className="mt-1 font-serif text-xl font-semibold">
            Datos de demostración del sprint 1
          </h2>
          <p className="mt-1 text-pretty text-sm text-muted-foreground">
            Crea clientes de muestra (teléfonos 399 000 000x) con pedidos ya entregados o con la
            cuota inicial pagada, para ver la cartera y el estado de cuenta antes de que lleguen las historias que cambian
            esos estados. Las deudas las genera el sistema con su lógica real.
          </p>
        </div>
        <Database className="hidden size-6 shrink-0 text-muted-foreground sm:block" strokeWidth={1.5} aria-hidden="true" />
      </div>

      {carga.tipo === "cargando" && <div className="mt-4 h-10 w-60 animate-pulse rounded-lg bg-muted" />}

      {carga.tipo === "error" && (
        <div className="mt-4">
          <Nota tono="error">No pudimos consultar si los datos de demostración están cargados.</Nota>
        </div>
      )}

      {carga.tipo === "listo" && cargada && (
        <ul className="mt-4 divide-y divide-border-soft overflow-hidden rounded-lg border border-border-soft">
          {carga.estado.clientes.map((cliente) => (
            <li key={cliente.id}>
              <Link
                href={`/cartera/clientes/${cliente.id}`}
                className="flex min-h-11 items-center justify-between gap-3 px-3 py-2.5 text-sm transition-colors duration-150 hover:bg-fila-hover"
              >
                <span className="min-w-0">
                  <span className="block break-words font-medium">{cliente.nombre}</span>
                  <span className="block text-xs text-muted-foreground">
                    <span className="tabular-nums">{formatearTelefono(cliente.telefono)}</span>
                    {QUE_MUESTRA[cliente.telefono] && ` · ${QUE_MUESTRA[cliente.telefono]}`}
                  </span>
                </span>
                <ChevronRight className="size-4 shrink-0 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />
              </Link>
            </li>
          ))}
        </ul>
      )}

      {carga.tipo === "listo" && (
        <div className="mt-4 flex flex-wrap items-center gap-2">
          {!cargada && (
            <button type="button" onClick={() => void cargar()} disabled={ocupado} className={claseBoton.principal}>
              {accion === "cargando" ? (
                <LoaderCircle className="size-[18px] animate-spin" strokeWidth={2} aria-hidden="true" />
              ) : (
                <Database className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
              )}
              {accion === "cargando" ? "Cargando…" : "Cargar datos de demostración"}
            </button>
          )}
          {cargada && (
            <>
              <Link href="/cartera" className={claseBoton.secundario}>
                Ver Cartera
              </Link>
              {accion === "confirmar_borrado" || accion === "borrando" ? (
                <span className="flex flex-wrap items-center gap-2 rounded-lg bg-estado-advertencia px-3 py-1.5 text-[13px] text-estado-advertencia-foreground">
                  ¿Borrar los clientes, pedidos y deudas de demostración? Los datos reales no se tocan.
                  <button
                    type="button"
                    onClick={() => void borrar()}
                    disabled={ocupado}
                    className={cn(claseBoton.secundario, "h-9")}
                  >
                    {accion === "borrando" ? (
                      <LoaderCircle className="size-4 animate-spin" strokeWidth={2} aria-hidden="true" />
                    ) : (
                      <Trash2 className="size-4" strokeWidth={1.5} aria-hidden="true" />
                    )}
                    Sí, borrar
                  </button>
                  <button
                    type="button"
                    onClick={() => setAccion("inactiva")}
                    disabled={ocupado}
                    className={cn(claseBoton.secundario, "h-9")}
                  >
                    Cancelar
                  </button>
                </span>
              ) : (
                <button
                  type="button"
                  onClick={() => setAccion("confirmar_borrado")}
                  className={claseBoton.secundario}
                >
                  <Trash2 className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
                  Borrar datos de demostración
                </button>
              )}
            </>
          )}
        </div>
      )}

      {error && (
        <div className="mt-3">
          <Nota tono="error">{error}</Nota>
        </div>
      )}
      <Toast mensaje={aviso} onCerrar={cerrarAviso} />
    </section>
  );
}
