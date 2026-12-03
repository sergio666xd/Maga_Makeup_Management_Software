"use client";

import { useCallback, useEffect, useState, type ComponentType, type ReactNode } from "react";
import Link from "next/link";
import {
  Banknote,
  ChevronRight,
  CircleAlert,
  CircleCheck,
  Clock,
  HandCoins,
  PackageX,
  RotateCw,
  ShoppingCart,
  type LucideProps,
} from "lucide-react";

import { api, type Inicio, type Role } from "@/lib/api";
import { formatearPesos, formatearTelefono } from "@/lib/formato";
import { cn } from "@/lib/utils";

import { ApiStatus } from "../api-status";
import { DemoSprint1 } from "../demo-sprint1";
import { claseBoton } from "../formulario";
import { useCurrentUser } from "../session-panel";
import { Welcome } from "../welcome";

type Carga = { tipo: "cargando" } | { tipo: "listo"; inicio: Inicio } | { tipo: "error" };

type Pendiente = {
  clave: string;
  cuantos: number;
  texto: (n: number) => string;
  ruta: string;
  Icono: ComponentType<LucideProps>;
};

const plural = (n: number, uno: string, varios: string) => (n === 1 ? uno : varios);

/**
 * Los pendientes de "Requiere tu atención", en el orden de cada rol. Cada HU nueva agrega aquí lo
 * que le pide atención a cada rol (CLAUDE.md, "Panel de cada rol"; docs/diseno.md).
 */
function pendientesDe(rol: Role, d: Inicio): Pendiente[] {
  const cuotaPorFijar: Pendiente = {
    clave: "cuota-por-fijar",
    cuantos: d.cuota_inicial_por_fijar,
    texto: (n) => `${plural(n, "pedido", "pedidos")} sin cuota inicial fijada`,
    ruta: "/pedidos?filtro=cuota_inicial_por_fijar",
    Icono: HandCoins,
  };
  const cuota: Pendiente = {
    clave: "cuota",
    cuantos: d.esperando_cuota_inicial,
    texto: (n) => `${plural(n, "pedido espera", "pedidos esperan")} el pago de la cuota inicial`,
    ruta: "/pedidos?filtro=esperando_cuota_inicial",
    Icono: HandCoins,
  };
  const contado: Pendiente = {
    clave: "contado",
    cuantos: d.contado_sin_pagar,
    texto: (n) => `${plural(n, "pedido", "pedidos")} de contado sin pago confirmado`,
    ruta: "/pedidos?filtro=pendiente_de_pago",
    Icono: Banknote,
  };
  const compra: Pendiente = {
    clave: "compra",
    cuantos: d.requieren_compra,
    texto: (n) => `${plural(n, "pedido necesita", "pedidos necesitan")} compra al proveedor`,
    ruta: "/pedidos?filtro=requiere_compra",
    Icono: ShoppingCart,
  };
  const agotados: Pendiente = {
    clave: "agotados",
    cuantos: d.productos_agotados,
    texto: (n) => plural(n, "producto agotado", "productos agotados"),
    ruta: "/inventario?filtro=agotados",
    Icono: PackageX,
  };
  const antiguas: Pendiente = {
    clave: "antiguas",
    cuantos: d.deudas_antiguas,
    texto: (n) => `${plural(n, "deuda abierta", "deudas abiertas")} hace más de 30 días`,
    ruta: "/cartera",
    Icono: Clock,
  };
  const orden = rol === "duena" ? [cuotaPorFijar, cuota, contado, compra, agotados] : [antiguas, agotados];
  return orden.filter((p) => p.cuantos > 0);
}

/**
 * Inicio por rol (docs/diseno.md, "Paneles por rol"). Los tres roles ven los mismos indicadores;
 * cambia qué aparece primero. Los conteos y saldos los calcula el backend (GET /api/inicio).
 */
export function InicioPorRol() {
  const usuario = useCurrentUser();
  const [carga, setCarga] = useState<Carga>({ tipo: "cargando" });

  const cargar = useCallback(async (signal?: AbortSignal) => {
    setCarga({ tipo: "cargando" });
    try {
      setCarga({ tipo: "listo", inicio: await api.inicio({ signal, cache: "no-store" }) });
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

  const rol = usuario?.role;

  return (
    <div className="space-y-8">
      <Welcome />

      {rol === "admin" && <ApiStatus />}

      {carga.tipo === "error" && (
        <div
          role="alert"
          className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-card p-5 shadow-card"
        >
          <p className="flex items-center gap-2 text-sm">
            <CircleAlert className="size-5 shrink-0 text-estado-error-foreground" strokeWidth={1.5} aria-hidden="true" />
            No pudimos cargar tu resumen.
          </p>
          <button type="button" onClick={() => void cargar()} className={claseBoton.secundario}>
            <RotateCw className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
            Reintentar
          </button>
        </div>
      )}

      {(carga.tipo === "cargando" || !rol) && carga.tipo !== "error" && <Esqueleto />}

      {carga.tipo === "listo" && rol && (
        <>
          <Indicadores d={carga.inicio} />
          <Atencion pendientes={pendientesDe(rol, carga.inicio)} />
          {rol === "duena" ? <SeccionesDuena d={carga.inicio} /> : <SeccionesContador d={carga.inicio} />}
        </>
      )}

      {rol === "admin" && <DemoSprint1 />}
    </div>
  );
}

function Esqueleto() {
  return (
    <div className="space-y-8" aria-label="Cargando tu resumen">
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {Array.from({ length: 4 }, (_, i) => (
          <div key={i} className={cn("h-[104px] animate-pulse rounded-xl bg-muted", i === 0 && "col-span-2 md:col-span-1")} />
        ))}
      </div>
      <div className="h-40 animate-pulse rounded-xl bg-muted" />
    </div>
  );
}

function Indicador({
  titulo,
  valor,
  detalle,
  ancho = false,
}: {
  titulo: string;
  valor: string;
  detalle: string;
  ancho?: boolean;
}) {
  return (
    <div className={cn("min-w-0 rounded-xl bg-card p-4 shadow-card", ancho && "col-span-2 md:col-span-1")}>
      <p className="text-xs font-medium text-muted-foreground">{titulo}</p>
      <p className="mt-2 whitespace-nowrap font-serif text-[26px] font-semibold leading-none tabular-nums">
        {valor}
      </p>
      <p className="mt-2 text-xs text-muted-foreground">{detalle}</p>
    </div>
  );
}

/** Los mismos cuatro indicadores para los tres roles. */
function Indicadores({ d }: { d: Inicio }) {
  return (
    <section aria-label="Indicadores" className="grid grid-cols-2 gap-3 md:grid-cols-4">
      <Indicador
        ancho
        titulo="Cartera por cobrar"
        valor={formatearPesos(d.cartera_por_cobrar)}
        detalle="Saldo de las deudas abiertas"
      />
      <Indicador
        titulo="Clientes con saldo"
        valor={String(d.clientes_con_saldo)}
        detalle={plural(d.clientes_con_saldo, "Debe algo", "Deben algo")}
      />
      <Indicador
        titulo="Pedidos en curso"
        valor={String(d.pedidos_en_curso)}
        detalle="Sin entregar ni cerrar"
      />
      <Indicador
        ancho
        titulo="Productos agotados"
        valor={String(d.productos_agotados)}
        detalle="Activos con existencia 0"
      />
    </section>
  );
}

function Atencion({ pendientes }: { pendientes: Pendiente[] }) {
  return (
    <section aria-labelledby="atencion" className="rounded-xl bg-card shadow-card">
      <h2 id="atencion" className="px-5 pt-5 font-serif text-xl font-semibold">
        Requiere tu atención
      </h2>
      {pendientes.length === 0 ? (
        <p className="flex items-center gap-2 px-5 pb-5 pt-3 text-sm text-muted-foreground">
          <CircleCheck className="size-5 shrink-0 text-estado-exito-foreground" strokeWidth={1.5} aria-hidden="true" />
          Todo al día: no hay pendientes para ti.
        </p>
      ) : (
        <ul className="mt-3 divide-y divide-border-soft border-t border-border-soft">
          {pendientes.map(({ clave, cuantos, texto, ruta, Icono }) => (
            <li key={clave}>
              <Link
                href={ruta}
                className="flex items-center gap-3 px-5 py-3 text-sm transition-colors duration-150 hover:bg-fila-hover"
              >
                <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-estado-marca text-estado-marca-foreground">
                  <Icono className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
                </span>
                <span className="min-w-0 flex-1 break-words">
                  <span className="font-semibold tabular-nums">{cuantos}</span> {texto(cuantos)}
                </span>
                <ChevronRight className="size-[18px] shrink-0 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />
              </Link>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

function Tarjeta({
  titulo,
  enlace,
  children,
}: {
  titulo: string;
  enlace: { ruta: string; texto: string };
  children: ReactNode;
}) {
  return (
    <section aria-label={titulo} className="min-w-0 rounded-xl bg-card shadow-card">
      <div className="flex flex-wrap items-baseline justify-between gap-2 px-5 pt-5">
        <h2 className="font-serif text-xl font-semibold">{titulo}</h2>
        <Link href={enlace.ruta} className="text-sm font-medium text-primary hover:underline">
          {enlace.texto}
        </Link>
      </div>
      {children}
    </section>
  );
}

function Vacio({ children }: { children: ReactNode }) {
  return <p className="px-5 pb-5 pt-3 text-sm text-muted-foreground">{children}</p>;
}

function SeccionesDuena({ d }: { d: Inicio }) {
  return (
    <div className="grid gap-8 lg:grid-cols-2 lg:items-start">
      <Tarjeta titulo="Productos agotados" enlace={{ ruta: "/inventario?filtro=agotados", texto: "Ver inventario" }}>
        {d.agotados.length === 0 ? (
          <Vacio>Ningún producto activo está agotado.</Vacio>
        ) : (
          <ul className="mt-3 divide-y divide-border-soft border-t border-border-soft">
            {d.agotados.map((p) => (
              <li key={p.id} className="px-5 py-3 text-sm">
                <p className="break-words font-medium">{p.nombre}</p>
                <p className="break-words text-xs text-muted-foreground">{p.marca}</p>
              </li>
            ))}
          </ul>
        )}
      </Tarjeta>

      <section aria-labelledby="accesos" className="rounded-xl bg-card p-5 shadow-card">
        <h2 id="accesos" className="font-serif text-xl font-semibold">
          Accesos rápidos
        </h2>
        <div className="mt-4 flex flex-wrap gap-2">
          <Link href="/pedidos" className={claseBoton.principal}>
            Pedidos
          </Link>
          <Link href="/clientes" className={claseBoton.secundario}>
            Clientes
          </Link>
          <Link href="/inventario" className={claseBoton.secundario}>
            Inventario
          </Link>
          <Link href="/cartera" className={claseBoton.secundario}>
            Cartera
          </Link>
        </div>
      </section>
    </div>
  );
}

function SeccionesContador({ d }: { d: Inicio }) {
  return (
    <div className="grid gap-8 lg:grid-cols-2 lg:items-start">
      <Tarjeta titulo="Clientes con más saldo" enlace={{ ruta: "/cartera", texto: "Ver cartera" }}>
        {d.mayor_saldo.length === 0 ? (
          <Vacio>Nadie debe nada: todas las deudas están cerradas.</Vacio>
        ) : (
          <ul className="mt-3 divide-y divide-border-soft border-t border-border-soft">
            {d.mayor_saldo.map(({ cliente, saldo, deudas }) => (
              <li key={cliente.id}>
                <Link
                  href={`/cartera/clientes/${cliente.id}`}
                  className="flex items-start justify-between gap-3 px-5 py-3 text-sm transition-colors duration-150 hover:bg-fila-hover"
                >
                  <span className="min-w-0">
                    <span className="block break-words font-medium">{cliente.nombre}</span>
                    <span className="block text-xs text-muted-foreground">
                      <span className="whitespace-nowrap tabular-nums">{formatearTelefono(cliente.telefono)}</span> ·{" "}
                      <span className="tabular-nums">{deudas}</span> {plural(deudas, "deuda", "deudas")}
                    </span>
                  </span>
                  <span className="shrink-0 font-medium tabular-nums">{formatearPesos(saldo)}</span>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </Tarjeta>

      <Tarjeta titulo="Deudas de más de 30 días" enlace={{ ruta: "/cartera", texto: "Ver cartera" }}>
        {d.deudas_antiguas_lista.length === 0 ? (
          <Vacio>Ninguna deuda abierta pasa de 30 días.</Vacio>
        ) : (
          <ul className="mt-3 divide-y divide-border-soft border-t border-border-soft">
            {d.deudas_antiguas_lista.map((deuda) => (
              <li key={deuda.id}>
                <Link
                  href={`/cartera/clientes/${deuda.cliente.id}`}
                  className="flex items-start justify-between gap-3 px-5 py-3 text-sm transition-colors duration-150 hover:bg-fila-hover"
                >
                  <span className="min-w-0">
                    <span className="block break-words font-medium">{deuda.cliente.nombre}</span>
                    <span className="block text-xs text-muted-foreground">
                      Pedido <span className="tabular-nums">#{deuda.pedido_id}</span> · hace{" "}
                      <span className="tabular-nums">{deuda.dias}</span> días
                    </span>
                  </span>
                  <span className="shrink-0 font-medium tabular-nums">{formatearPesos(deuda.saldo)}</span>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </Tarjeta>
    </div>
  );
}
