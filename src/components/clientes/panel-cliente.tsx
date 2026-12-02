"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { CircleAlert, FileText, Pencil, Plus, RotateCw, ShoppingBag } from "lucide-react";

import { api, type Cliente, type ClienteEnLista, type PedidoEnLista } from "@/lib/api";
import { formatearFechaHora, formatearPesos, formatearTelefono } from "@/lib/formato";
import { cn } from "@/lib/utils";

import { BadgeInventario, EstadoPedido } from "../estado-pedido";
import { claseBoton } from "../formulario";
import { PanelLateral } from "../panel-lateral";
import { FormularioCliente } from "./formulario-cliente";

type Vista = "detalle" | "editar";

type Carga =
  | { tipo: "cargando" }
  | { tipo: "listo"; pedidos: PedidoEnLista[] }
  | { tipo: "error" };

/**
 * Panel de un cliente (sección Clientes): sus datos, su saldo pendiente, todos sus pedidos,
 * "Nuevo pedido" con el cliente ya elegido, corregir sus datos y el enlace al estado de cuenta.
 */
export function PanelCliente({
  cliente,
  onCerrar,
  onEditado,
  onNuevoPedido,
}: {
  cliente: ClienteEnLista | null;
  onCerrar: () => void;
  onEditado: (cliente: Cliente) => void;
  onNuevoPedido: (cliente: ClienteEnLista) => void;
}) {
  const [vista, setVista] = useState<Vista>("detalle");
  const [carga, setCarga] = useState<Carga>({ tipo: "cargando" });
  const clienteId = cliente?.id;

  const cargar = useCallback(async (id: string, signal?: AbortSignal) => {
    setCarga({ tipo: "cargando" });
    try {
      setCarga({ tipo: "listo", pedidos: await api.pedidos({ signal, cache: "no-store" }, id) });
    } catch {
      if (!signal?.aborted) setCarga({ tipo: "error" });
    }
  }, []);

  useEffect(() => {
    if (!clienteId) return;
    const control = new AbortController();
    // eslint-disable-next-line react-hooks/set-state-in-effect -- carga desde la API al abrir
    setVista("detalle");
    void cargar(clienteId, control.signal);
    return () => control.abort();
  }, [clienteId, cargar]);

  const pie =
    cliente && vista === "detalle" ? (
      <div className="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
        <button type="button" onClick={() => setVista("editar")} className={claseBoton.secundario}>
          <Pencil className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
          Editar datos
        </button>
        <button
          type="button"
          onClick={() => onNuevoPedido(cliente)}
          className={claseBoton.principal}
        >
          <Plus className="size-[18px]" strokeWidth={2} aria-hidden="true" />
          Nuevo pedido
        </button>
      </div>
    ) : undefined;

  return (
    <PanelLateral
      abierto={cliente !== null}
      onCerrar={onCerrar}
      sobretitulo="Clientes"
      titulo={vista === "editar" ? "Editar cliente" : (cliente?.nombre ?? "")}
      pie={pie}
    >
      {cliente && vista === "editar" && (
        <FormularioCliente
          cliente={cliente}
          textoCancelar="Cancelar"
          onGuardado={(editado) => {
            setVista("detalle");
            onEditado(editado);
          }}
          onCancelar={() => setVista("detalle")}
        />
      )}

      {cliente && vista === "detalle" && (
        <div className="space-y-7">
          <section aria-labelledby="titulo-datos" className="space-y-3">
            <h3 id="titulo-datos" className="text-sm font-semibold">
              Datos
            </h3>
            <dl className="space-y-3 text-sm">
              <Dato etiqueta="Teléfono">
                <span className="whitespace-nowrap tabular-nums">
                  {formatearTelefono(cliente.telefono)}
                </span>
              </Dato>
              <Dato etiqueta="Dirección de trabajo">
                {cliente.direccion_trabajo}
                {cliente.numero_local && ` · Local ${cliente.numero_local}`}
              </Dato>
              <Dato etiqueta="Dirección de residencia">{cliente.direccion_residencia}</Dato>
              <Dato etiqueta="WhatsApp">
                {cliente.acepta_whatsapp
                  ? "Acepta recibir su estado de cuenta y avisos"
                  : "No acepta mensajes por WhatsApp"}
              </Dato>
            </dl>
          </section>

          <section
            aria-labelledby="titulo-saldo"
            className="flex flex-wrap items-center justify-between gap-3 rounded-lg bg-muted px-3 py-3"
          >
            <div>
              <h3 id="titulo-saldo" className="text-xs text-muted-foreground">
                Saldo pendiente
              </h3>
              <p
                className={cn(
                  "mt-0.5 font-serif text-[22px] font-semibold tabular-nums",
                  cliente.saldo_pendiente === 0 && "text-muted-foreground",
                )}
              >
                {formatearPesos(cliente.saldo_pendiente)}
              </p>
            </div>
            <Link
              href={`/cartera/clientes/${cliente.id}`}
              className="inline-flex h-10 items-center gap-2 text-sm font-medium text-primary underline-offset-2 hover:underline"
            >
              <FileText className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
              Ver estado de cuenta
            </Link>
          </section>

          <section aria-labelledby="titulo-pedidos" className="space-y-3">
            <h3 id="titulo-pedidos" className="text-sm font-semibold">
              Pedidos
              {carga.tipo === "listo" && carga.pedidos.length > 0 && (
                <span className="ml-1.5 font-normal tabular-nums text-muted-foreground">
                  {carga.pedidos.length}
                </span>
              )}
            </h3>

            {carga.tipo === "cargando" && (
              <div className="space-y-2" aria-label="Cargando pedidos del cliente">
                {Array.from({ length: 3 }, (_, i) => (
                  <div key={i} className="h-16 animate-pulse rounded-lg bg-muted" />
                ))}
              </div>
            )}

            {carga.tipo === "error" && (
              <div role="alert" className="flex flex-wrap items-center justify-between gap-3">
                <p className="flex items-center gap-2 text-sm">
                  <CircleAlert
                    className="size-5 text-estado-error-foreground"
                    strokeWidth={1.5}
                    aria-hidden="true"
                  />
                  No pudimos cargar sus pedidos.
                </p>
                <button
                  type="button"
                  onClick={() => void cargar(cliente.id)}
                  className={claseBoton.secundario}
                >
                  <RotateCw className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
                  Reintentar
                </button>
              </div>
            )}

            {carga.tipo === "listo" && carga.pedidos.length === 0 && (
              <div className="flex flex-col items-center rounded-lg border border-dashed border-border px-4 py-8 text-center">
                <ShoppingBag
                  className="size-7 text-muted-foreground"
                  strokeWidth={1.5}
                  aria-hidden="true"
                />
                <p className="mt-2 text-sm">Este cliente aún no tiene pedidos.</p>
              </div>
            )}

            {carga.tipo === "listo" && carga.pedidos.length > 0 && (
              <ul className="divide-y divide-border-soft rounded-lg border border-border-soft">
                {carga.pedidos.map((pedido) => (
                  <li key={pedido.id} className="space-y-1.5 px-3 py-3 text-sm">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <p className="font-medium tabular-nums">#{pedido.consecutivo}</p>
                      <p className="shrink-0 font-medium tabular-nums">
                        {formatearPesos(pedido.total)}
                      </p>
                    </div>
                    <div className="flex flex-wrap gap-1.5">
                      <EstadoPedido estado={pedido.estado} />
                      {pedido.estado_pago && <EstadoPedido estado={pedido.estado_pago} />}
                      {pedido.requiere_compra && <BadgeInventario valor="requiere_compra" />}
                    </div>
                    <p className="text-xs text-muted-foreground">
                      <time dateTime={pedido.creado_en} className="tabular-nums">
                        {formatearFechaHora(pedido.creado_en)}
                      </time>{" "}
                      · {pedido.modalidad_pago === "contado" ? "Contado" : "Crédito"} ·{" "}
                      <span className="tabular-nums">{pedido.cantidad_productos}</span>{" "}
                      {pedido.cantidad_productos === 1 ? "producto" : "productos"}
                    </p>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </div>
      )}
    </PanelLateral>
  );
}

function Dato({ etiqueta, children }: { etiqueta: string; children: React.ReactNode }) {
  return (
    <div>
      <dt className="text-xs text-muted-foreground">{etiqueta}</dt>
      <dd className="mt-0.5 break-words">{children}</dd>
    </div>
  );
}
