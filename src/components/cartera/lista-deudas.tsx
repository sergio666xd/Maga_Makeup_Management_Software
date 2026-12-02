"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { CircleAlert, CircleCheck, LoaderCircle, RotateCw, Send } from "lucide-react";

import { api, ApiError, type DeudaEnLista } from "@/lib/api";
import { formatearFechaCorta, formatearPesos, formatearTelefono } from "@/lib/formato";

import { EstadoPedido } from "../estado-pedido";
import { claseBoton, Nota, Toast } from "../formulario";
import { BuscarCliente } from "./buscar-cliente";

type Carga =
  | { tipo: "cargando" }
  | { tipo: "listo"; deudas: DeudaEnLista[] }
  | { tipo: "error" };

/**
 * Deudas abiertas (HU10) y envío quincenal de estados de cuenta por WhatsApp (HU12).
 * El nombre del cliente abre su estado de cuenta (HU11), y el buscador de arriba llega también
 * a los clientes sin deudas.
 */
export function ListaDeudas() {
  const [carga, setCarga] = useState<Carga>({ tipo: "cargando" });
  const [enviandoMasivo, setEnviandoMasivo] = useState(false);
  const [aviso, setAviso] = useState<string | null>(null);
  const [errorEnvio, setErrorEnvio] = useState<string | null>(null);

  const cargar = useCallback(async (signal?: AbortSignal) => {
    setCarga({ tipo: "cargando" });
    try {
      setCarga({
        tipo: "listo",
        deudas: await api.deudas("abierta", { signal, cache: "no-store" }),
      });
    } catch {
      if (!signal?.aborted) setCarga({ tipo: "error" });
    }
  }, []);

  useEffect(() => {
    const control = new AbortController();
    // eslint-disable-next-line react-hooks/set-state-in-effect -- carga inicial desde la API
    void cargar(control.signal);
    return () => control.abort();
  }, [cargar]);

  const deudas = carga.tipo === "listo" ? carga.deudas : [];
  const porCobrar = deudas.reduce((suma, deuda) => suma + deuda.saldo, 0);

  async function enviarQuincenal() {
    setEnviandoMasivo(true);
    setErrorEnvio(null);
    try {
      const resultado = await api.enviarEstadosCuentaQuincenal();
      if (resultado.enviados === 0 && resultado.fallidos === 0) {
        setAviso("No hay clientes con saldo pendiente para enviar.");
      } else {
        const partes = [
          `Envío quincenal completado: ${resultado.enviados} ${
            resultado.enviados === 1 ? "estado enviado" : "estados enviados"
          } por WhatsApp.`,
        ];
        if (resultado.omitidos_al_dia > 0) {
          partes.push(
            `Se omitieron ${resultado.omitidos_al_dia} ${
              resultado.omitidos_al_dia === 1 ? "cliente al día" : "clientes al día"
            }.`,
          );
        }
        if (resultado.fallidos > 0) {
          partes.push(
            `${resultado.fallidos} ${resultado.fallidos === 1 ? "envío falló" : "envíos fallaron"}.`,
          );
        }
        setAviso(partes.join(" "));
      }
    } catch (error) {
      if (error instanceof ApiError) {
        setErrorEnvio(error.message);
      } else {
        setErrorEnvio("No pudimos enviar los estados de cuenta. Revisa tu conexión.");
      }
    } finally {
      setEnviandoMasivo(false);
    }
  }

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
            Cartera
          </p>
          <h1 className="mt-2 text-balance font-serif text-[30px] font-semibold leading-tight">
            Deudas abiertas
          </h1>
          {carga.tipo === "listo" && deudas.length > 0 && (
            <p className="mt-2 text-sm text-muted-foreground">
              <span className="tabular-nums">{deudas.length}</span>{" "}
              {deudas.length === 1 ? "deuda" : "deudas"} ·{" "}
              <span className="font-medium tabular-nums text-foreground">
                {formatearPesos(porCobrar)}
              </span>{" "}
              por cobrar
            </p>
          )}
        </div>

        {carga.tipo === "listo" && deudas.length > 0 && (
          <button
            type="button"
            disabled={enviandoMasivo}
            onClick={() => void enviarQuincenal()}
            className={claseBoton.principal}
          >
            {enviandoMasivo ? (
              <LoaderCircle className="size-[18px] animate-spin" strokeWidth={2} aria-hidden="true" />
            ) : (
              <Send className="size-[18px]" strokeWidth={1.75} aria-hidden="true" />
            )}
            {enviandoMasivo ? "Enviando estados…" : "Enviar estados de cuenta"}
          </button>
        )}
      </div>

      {errorEnvio && (
        <div className="mt-4">
          <Nota tono="error">{errorEnvio}</Nota>
        </div>
      )}

      <BuscarCliente />

      <section aria-label="Deudas abiertas" className="mt-6 rounded-xl bg-card shadow-card">
        {carga.tipo === "cargando" && (
          <div className="space-y-3 p-5" aria-label="Cargando deudas">
            {Array.from({ length: 4 }, (_, i) => (
              <div key={i} className="h-10 animate-pulse rounded-lg bg-muted" />
            ))}
          </div>
        )}

        {carga.tipo === "error" && (
          <div role="alert" className="flex flex-wrap items-center justify-between gap-3 p-5">
            <p className="flex items-center gap-2 text-sm">
              <CircleAlert
                className="size-5 text-estado-error-foreground"
                strokeWidth={1.5}
                aria-hidden="true"
              />
              No pudimos cargar la cartera.
            </p>
            <button type="button" onClick={() => void cargar()} className={claseBoton.secundario}>
              <RotateCw className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
              Reintentar
            </button>
          </div>
        )}

        {carga.tipo === "listo" && deudas.length === 0 && (
          <div className="flex flex-col items-center px-5 py-14 text-center">
            <CircleCheck
              className="size-8 text-estado-exito-foreground"
              strokeWidth={1.5}
              aria-hidden="true"
            />
            <p className="mt-3 font-serif text-xl font-semibold">Nadie debe nada</p>
            <p className="mt-1 max-w-sm text-pretty text-sm text-muted-foreground">
              Todas las deudas están cerradas. Las nuevas aparecen solas cuando se entrega un
              pedido a crédito o se paga su cuota inicial.
            </p>
          </div>
        )}

        {deudas.length > 0 && (
          <ul className="divide-y divide-border-soft md:hidden">
            {deudas.map((deuda) => (
              <li key={deuda.id} className="space-y-2 px-4 py-3 text-sm">
                <div className="flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <Link
                      href={`/cartera/clientes/${deuda.cliente.id}`}
                      className="break-words font-medium text-primary underline-offset-2 hover:underline"
                    >
                      {deuda.cliente.nombre}
                    </Link>
                    <p className="text-xs tabular-nums text-muted-foreground">
                      {formatearTelefono(deuda.cliente.telefono)}
                    </p>
                  </div>
                  <div className="shrink-0 text-right">
                    <p className="font-medium tabular-nums">{formatearPesos(deuda.saldo)}</p>
                    <p className="text-xs text-muted-foreground">saldo pendiente</p>
                  </div>
                </div>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="text-xs text-muted-foreground">
                    <span className="tabular-nums">Pedido #{deuda.pedido_consecutivo}</span> ·{" "}
                    <time dateTime={deuda.creada_en} className="tabular-nums">
                      {formatearFechaCorta(deuda.creada_en)}
                    </time>{" "}
                    · Valor <span className="tabular-nums">{formatearPesos(deuda.valor_total)}</span>
                  </p>
                  <EstadoPedido estado={deuda.pedido_estado} />
                </div>
              </li>
            ))}
          </ul>
        )}

        {deudas.length > 0 && (
          <div className="hidden md:block">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs text-muted-foreground">
                  <th scope="col" className="px-5 py-3 font-medium">Cliente</th>
                  <th scope="col" className="px-3 py-3 font-medium">Pedido</th>
                  <th scope="col" className="px-3 py-3 font-medium">Fecha</th>
                  <th scope="col" className="px-3 py-3 font-medium">Estado del pedido</th>
                  <th scope="col" className="px-3 py-3 text-right font-medium">Valor</th>
                  <th scope="col" className="px-5 py-3 text-right font-medium">Saldo pendiente</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border-soft border-t border-border-soft">
                {deudas.map((deuda) => (
                  <tr key={deuda.id} className="transition-colors duration-150 hover:bg-fila-hover">
                    <td className="px-5 py-3">
                      <Link
                        href={`/cartera/clientes/${deuda.cliente.id}`}
                        className="font-medium text-primary underline-offset-2 hover:underline"
                      >
                        {deuda.cliente.nombre}
                      </Link>
                      <p className="whitespace-nowrap text-xs tabular-nums text-muted-foreground">
                        {formatearTelefono(deuda.cliente.telefono)}
                      </p>
                    </td>
                    <td className="px-3 py-3 font-medium tabular-nums">
                      #{deuda.pedido_consecutivo}
                    </td>
                    <td className="whitespace-nowrap px-3 py-3 tabular-nums text-muted-foreground">
                      <time dateTime={deuda.creada_en}>{formatearFechaCorta(deuda.creada_en)}</time>
                    </td>
                    <td className="px-3 py-3">
                      <EstadoPedido estado={deuda.pedido_estado} />
                    </td>
                    <td className="px-3 py-3 text-right tabular-nums">
                      {formatearPesos(deuda.valor_total)}
                    </td>
                    <td className="px-5 py-3 text-right font-medium tabular-nums">
                      {formatearPesos(deuda.saldo)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <Toast mensaje={aviso} onCerrar={() => setAviso(null)} />
    </>
  );
}
