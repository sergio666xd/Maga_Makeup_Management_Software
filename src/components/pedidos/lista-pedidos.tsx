"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { CircleAlert, CreditCard, Plus, RotateCw, ShoppingBag } from "lucide-react";

import { api, type EstadoPedido as Estado, type Pedido, type PedidoEnLista } from "@/lib/api";
import { formatearFechaHora, formatearPesos, formatearTelefono } from "@/lib/formato";
import { cn } from "@/lib/utils";

import { BadgeRequiereCompra, EstadoPedido, nombreEstado } from "../estado-pedido";
import { claseBoton, Toast } from "../formulario";
import { NuevoPedido } from "./nuevo-pedido";
import { RegistrarPagoContado } from "./registrar-pago-contado";

type Carga =
  | { tipo: "cargando" }
  | { tipo: "listo"; pedidos: PedidoEnLista[] }
  | { tipo: "error" };

type FiltroPedidos = Estado | "requiere_compra" | "pendiente_de_pago" | null;

/** Lista de pedidos con filtros por estado, alerta de compra, pago de contado y "Nuevo pedido". */
export function ListaPedidos() {
  const [carga, setCarga] = useState<Carga>({ tipo: "cargando" });
  const [filtro, setFiltro] = useState<FiltroPedidos>(null);
  const [panelAbierto, setPanelAbierto] = useState(false);
  const [pedidoAPagar, setPedidoAPagar] = useState<PedidoEnLista | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);

  const cargar = useCallback(async (signal?: AbortSignal) => {
    setCarga({ tipo: "cargando" });
    try {
      setCarga({ tipo: "listo", pedidos: await api.pedidos({ signal, cache: "no-store" }) });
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

  const { conteos, totalRequiereCompra, totalPendientesPago } = useMemo(() => {
    const mapa = new Map<Estado, number>();
    let requierenCompra = 0;
    let pendientesPago = 0;
    if (carga.tipo === "listo") {
      for (const p of carga.pedidos) {
        mapa.set(p.estado, (mapa.get(p.estado) ?? 0) + 1);
        if (p.requiere_compra) requierenCompra += 1;
        if (p.estado_pago === "pendiente_de_pago") pendientesPago += 1;
      }
    }
    return {
      conteos: mapa,
      totalRequiereCompra: requierenCompra,
      totalPendientesPago: pendientesPago,
    };
  }, [carga]);

  const visibles =
    carga.tipo === "listo"
      ? carga.pedidos.filter((p) => {
          if (!filtro) return true;
          if (filtro === "requiere_compra") return p.requiere_compra;
          if (filtro === "pendiente_de_pago") return p.estado_pago === "pendiente_de_pago";
          return p.estado === filtro;
        })
      : [];

  function guardado(pedido: Pedido) {
    setPanelAbierto(false);
    setFiltro(null);
    const partes = [
      `Pedido #${pedido.consecutivo} registrado por ${formatearPesos(pedido.total)}.`,
    ];
    if (pedido.requiere_cuota_inicial) {
      partes.push(`Queda en «${nombreEstado(pedido.estado)}».`);
    } else if (pedido.estado_pago === "pendiente_de_pago") {
      partes.push("Queda «Pendiente de pago».");
    }
    partes.push(
      pedido.requiere_compra
        ? "Requiere compra al proveedor."
        : "No requiere compra al proveedor.",
    );
    setAviso(partes.join(" "));
    void cargar();
  }

  function pagoRegistrado(pedido: Pedido) {
    setPedidoAPagar(null);
    setAviso(`Pago registrado para el pedido #${pedido.consecutivo}. Estado: Pagado.`);
    void cargar();
  }

  const botonNuevo = (
    <button type="button" onClick={() => setPanelAbierto(true)} className={claseBoton.principal}>
      <Plus className="size-[18px]" strokeWidth={2} aria-hidden="true" />
      Nuevo pedido
    </button>
  );

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
            Pedidos
          </p>
          <h1 className="mt-2 text-balance font-serif text-[30px] font-semibold leading-tight">
            Pedidos
          </h1>
        </div>
        {botonNuevo}
      </div>

      <section aria-label="Lista de pedidos" className="mt-8 rounded-xl bg-card shadow-card">
        {carga.tipo === "listo" && carga.pedidos.length > 0 && (
          <div className="flex flex-wrap gap-2 border-b border-border-soft p-4" role="group" aria-label="Filtrar por estado">
            <Chip activo={filtro === null} onClick={() => setFiltro(null)}>
              Todos <span className="tabular-nums">{carga.pedidos.length}</span>
            </Chip>
            {totalPendientesPago > 0 && (
              <Chip
                activo={filtro === "pendiente_de_pago"}
                onClick={() => setFiltro("pendiente_de_pago")}
              >
                Pendientes de pago <span className="tabular-nums">{totalPendientesPago}</span>
              </Chip>
            )}
            {totalRequiereCompra > 0 && (
              <Chip
                activo={filtro === "requiere_compra"}
                onClick={() => setFiltro("requiere_compra")}
              >
                Requiere compra <span className="tabular-nums">{totalRequiereCompra}</span>
              </Chip>
            )}
            {[...conteos.entries()].map(([estado, cuantos]) => (
              <Chip key={estado} activo={filtro === estado} onClick={() => setFiltro(estado)}>
                {nombreEstado(estado)} <span className="tabular-nums">{cuantos}</span>
              </Chip>
            ))}
          </div>
        )}

        {carga.tipo === "cargando" && (
          <div className="space-y-3 p-5" aria-label="Cargando pedidos">
            {Array.from({ length: 4 }, (_, i) => (
              <div key={i} className="h-10 animate-pulse rounded-lg bg-muted" />
            ))}
          </div>
        )}

        {carga.tipo === "error" && (
          <div role="alert" className="flex flex-wrap items-center justify-between gap-3 p-5">
            <p className="flex items-center gap-2 text-sm">
              <CircleAlert className="size-5 text-estado-error-foreground" strokeWidth={1.5} aria-hidden="true" />
              No pudimos cargar los pedidos.
            </p>
            <button type="button" onClick={() => void cargar()} className={claseBoton.secundario}>
              <RotateCw className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
              Reintentar
            </button>
          </div>
        )}

        {carga.tipo === "listo" && carga.pedidos.length === 0 && (
          <div className="flex flex-col items-center px-5 py-14 text-center">
            <ShoppingBag className="size-8 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />
            <p className="mt-3 font-serif text-xl font-semibold">Aún no hay pedidos</p>
            <p className="mt-1 max-w-sm text-pretty text-sm text-muted-foreground">
              Registra el primero cuando un cliente pida por llamada o WhatsApp.
            </p>
            <div className="mt-5">{botonNuevo}</div>
          </div>
        )}

        {carga.tipo === "listo" && carga.pedidos.length > 0 && visibles.length === 0 && (
          <div className="flex flex-col items-center gap-3 px-5 py-10 text-center">
            <p className="text-sm">No hay pedidos con ese filtro.</p>
            <button type="button" onClick={() => setFiltro(null)} className={claseBoton.secundario}>
              Limpiar filtro
            </button>
          </div>
        )}

        {visibles.length > 0 && (
          <ul className="divide-y divide-border-soft border-t border-border-soft md:hidden">
            {visibles.map((pedido) => (
              <li key={pedido.id} className="space-y-2.5 px-4 py-3 text-sm">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="font-medium tabular-nums">#{pedido.consecutivo}</p>
                  <div className="flex flex-wrap gap-1.5">
                    <EstadoPedido estado={pedido.estado} />
                    {pedido.estado_pago && <EstadoPedido estado={pedido.estado_pago} />}
                    {pedido.requiere_compra && <BadgeRequiereCompra />}
                  </div>
                </div>
                <div className="flex items-end justify-between gap-3">
                  <div className="min-w-0">
                    <p className="break-words font-medium">{pedido.cliente.nombre}</p>
                    <p className="text-xs tabular-nums text-muted-foreground">
                      {formatearTelefono(pedido.cliente.telefono)}
                    </p>
                  </div>
                  <p className="shrink-0 font-medium tabular-nums">{formatearPesos(pedido.total)}</p>
                </div>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="text-xs text-muted-foreground">
                    <time dateTime={pedido.creado_en} className="tabular-nums">
                      {formatearFechaHora(pedido.creado_en)}
                    </time>{" "}
                    · {pedido.modalidad_pago === "contado" ? "Contado" : "Crédito"} ·{" "}
                    <span className="tabular-nums">{pedido.cantidad_productos}</span>{" "}
                    {pedido.cantidad_productos === 1 ? "producto" : "productos"}
                  </p>
                  {pedido.estado_pago === "pendiente_de_pago" && (
                    <button
                      type="button"
                      onClick={() => setPedidoAPagar(pedido)}
                      className="inline-flex h-8 items-center gap-1.5 rounded-lg border border-border bg-card px-2.5 text-xs font-medium text-primary hover:bg-fila-hover"
                    >
                      <CreditCard className="size-3.5" strokeWidth={1.75} aria-hidden="true" />
                      Registrar pago
                    </button>
                  )}
                </div>
              </li>
            ))}
          </ul>
        )}

        {visibles.length > 0 && (
          <div className="hidden md:block">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs text-muted-foreground">
                  <th scope="col" className="px-5 py-3 font-medium">Pedido</th>
                  <th scope="col" className="px-3 py-3 font-medium">Cliente</th>
                  <th scope="col" className="px-3 py-3 font-medium">Fecha</th>
                  <th scope="col" className="px-3 py-3 font-medium">Pago</th>
                  <th scope="col" className="px-3 py-3 text-right font-medium">Productos</th>
                  <th scope="col" className="px-3 py-3 text-right font-medium">Total</th>
                  <th scope="col" className="px-3 py-3 font-medium">Estado</th>
                  <th scope="col" className="px-5 py-3 text-right font-medium">Acción</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border-soft border-t border-border-soft">
                {visibles.map((pedido) => (
                  <tr key={pedido.id} className="transition-colors duration-150 hover:bg-fila-hover">
                    <td className="px-5 py-3 font-medium tabular-nums">#{pedido.consecutivo}</td>
                    <td className="px-3 py-3">
                      <p className="font-medium">{pedido.cliente.nombre}</p>
                      <p className="whitespace-nowrap text-xs tabular-nums text-muted-foreground">
                        {formatearTelefono(pedido.cliente.telefono)}
                      </p>
                    </td>
                    <td className="whitespace-nowrap px-3 py-3 tabular-nums text-muted-foreground">
                      <time dateTime={pedido.creado_en}>{formatearFechaHora(pedido.creado_en)}</time>
                    </td>
                    <td className="px-3 py-3">
                      {pedido.modalidad_pago === "contado" ? "Contado" : "Crédito"}
                    </td>
                    <td className="px-3 py-3 text-right tabular-nums">{pedido.cantidad_productos}</td>
                    <td className="px-3 py-3 text-right font-medium tabular-nums">
                      {formatearPesos(pedido.total)}
                    </td>
                    <td className="px-3 py-3">
                      <div className="flex flex-wrap gap-1.5">
                        <EstadoPedido estado={pedido.estado} />
                        {pedido.estado_pago && <EstadoPedido estado={pedido.estado_pago} />}
                        {pedido.requiere_compra && <BadgeRequiereCompra />}
                      </div>
                    </td>
                    <td className="px-5 py-3 text-right">
                      {pedido.estado_pago === "pendiente_de_pago" ? (
                        <button
                          type="button"
                          onClick={() => setPedidoAPagar(pedido)}
                          className="inline-flex h-8 items-center gap-1.5 rounded-lg border border-border bg-card px-2.5 text-xs font-medium text-primary transition-colors duration-150 hover:bg-fila-hover"
                        >
                          <CreditCard className="size-3.5" strokeWidth={1.75} aria-hidden="true" />
                          Registrar pago
                        </button>
                      ) : (
                        <span className="text-xs text-muted-foreground">—</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <NuevoPedido
        abierto={panelAbierto}
        onCerrar={() => setPanelAbierto(false)}
        onGuardado={guardado}
      />
      <RegistrarPagoContado
        pedido={pedidoAPagar}
        onCerrar={() => setPedidoAPagar(null)}
        onGuardado={pagoRegistrado}
      />
      <Toast mensaje={aviso} onCerrar={() => setAviso(null)} />
    </>
  );
}

function Chip({
  activo,
  onClick,
  children,
}: {
  activo: boolean;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      type="button"
      aria-pressed={activo}
      onClick={onClick}
      className={cn(
        "inline-flex h-9 items-center gap-1.5 rounded-full px-3 text-[13px] font-medium transition-colors duration-150",
        activo ? "bg-secondary text-secondary-foreground" : "bg-muted text-foreground hover:bg-border-soft",
      )}
    >
      {children}
    </button>
  );
}
