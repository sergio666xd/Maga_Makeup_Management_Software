"use client";

import { useCallback, useEffect, useState } from "react";
import { ChevronRight, CircleAlert, RotateCw, Search, UserPlus, Users, X } from "lucide-react";

import { api, type Cliente, type ClienteEnLista, type Id, type Pedido } from "@/lib/api";
import { formatearPesos, formatearTelefono } from "@/lib/formato";
import { cn } from "@/lib/utils";

import { Chip } from "../chip";
import { claseBoton, claseCampo, Toast } from "../formulario";
import { PanelLateral } from "../panel-lateral";
import { avisoPedidoRegistrado } from "../pedidos/aviso-pedido";
import { NuevoPedido } from "../pedidos/nuevo-pedido";
import { FormularioCliente } from "./formulario-cliente";
import { PanelCliente } from "./panel-cliente";

type Carga =
  | { tipo: "cargando" }
  | { tipo: "listo"; clientes: ClienteEnLista[] }
  | { tipo: "error" };

type Filtro = "todos" | "con_saldo";

/** Quita tildes y mayúsculas para buscar "maria" y encontrar "María". */
function normalizar(texto: string): string {
  return texto.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();
}

function coincide(cliente: ClienteEnLista, texto: string): boolean {
  const buscado = normalizar(texto.trim());
  if (!buscado) return true;
  const digitos = buscado.replace(/\D/g, "");
  if (digitos && digitos.length === buscado.replace(/\s/g, "").length)
    return cliente.telefono.includes(digitos);
  return normalizar(cliente.nombre).includes(buscado);
}

/**
 * Sección Clientes (sin HU; docs/diseno.md, sección 5): todos los clientes con su saldo,
 * un buscador por nombre o teléfono, registrar un cliente y el panel de cada cliente.
 */
export function ListaClientes() {
  const [carga, setCarga] = useState<Carga>({ tipo: "cargando" });
  const [texto, setTexto] = useState("");
  const [filtro, setFiltro] = useState<Filtro>("todos");
  const [seleccionado, setSeleccionado] = useState<Id | null>(null);
  const [registrando, setRegistrando] = useState(false);
  const [pedidoPara, setPedidoPara] = useState<ClienteEnLista | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);

  const cargar = useCallback(async (signal?: AbortSignal) => {
    setCarga((actual) => (actual.tipo === "listo" ? actual : { tipo: "cargando" }));
    try {
      setCarga({ tipo: "listo", clientes: await api.clientes({ signal, cache: "no-store" }) });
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

  const clientes = carga.tipo === "listo" ? carga.clientes : [];
  const conSaldo = clientes.filter((c) => c.saldo_pendiente > 0).length;
  const visibles = clientes.filter(
    (c) => (filtro === "todos" || c.saldo_pendiente > 0) && coincide(c, texto),
  );
  const abierto = clientes.find((c) => c.id === seleccionado) ?? null;

  function registrado(cliente: Cliente) {
    setRegistrando(false);
    setAviso(`${cliente.nombre} quedó registrado.`);
    setTexto("");
    setFiltro("todos");
    void cargar();
  }

  function editado(cliente: Cliente) {
    // Se ve el cambio de una vez; la recarga trae el saldo y el orden por nombre.
    setCarga((actual) =>
      actual.tipo === "listo"
        ? {
            tipo: "listo",
            clientes: actual.clientes.map((c) => (c.id === cliente.id ? { ...c, ...cliente } : c)),
          }
        : actual,
    );
    setAviso(`Los datos de ${cliente.nombre} quedaron guardados.`);
    void cargar();
  }

  function nuevoPedido(cliente: ClienteEnLista) {
    setSeleccionado(null);
    setPedidoPara(cliente);
  }

  function volverAlCliente() {
    if (pedidoPara) setSeleccionado(pedidoPara.id);
    setPedidoPara(null);
  }

  function pedidoGuardado(pedido: Pedido) {
    setAviso(avisoPedidoRegistrado(pedido));
    void cargar();
    setSeleccionado(pedido.cliente.id);
    setPedidoPara(null);
  }

  const botonRegistrar = (
    <button type="button" onClick={() => setRegistrando(true)} className={claseBoton.principal}>
      <UserPlus className="size-[18px]" strokeWidth={2} aria-hidden="true" />
      Nuevo cliente
    </button>
  );

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
            Clientes
          </p>
          <h1 className="mt-2 text-balance font-serif text-[30px] font-semibold leading-tight">
            Clientes
          </h1>
          {carga.tipo === "listo" && clientes.length > 0 && (
            <p className="mt-2 text-sm text-muted-foreground">
              <span className="tabular-nums">{clientes.length}</span>{" "}
              {clientes.length === 1 ? "cliente" : "clientes"} ·{" "}
              <span className="tabular-nums">{conSaldo}</span> con saldo pendiente
            </p>
          )}
        </div>
        {botonRegistrar}
      </div>

      <section aria-label="Lista de clientes" className="mt-8 rounded-xl bg-card shadow-card">
        {carga.tipo === "listo" && clientes.length > 0 && (
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-soft p-4">
            <div className="flex flex-wrap gap-2" role="group" aria-label="Filtrar clientes">
              <Chip activo={filtro === "todos"} onClick={() => setFiltro("todos")}>
                Todos <span className="tabular-nums">{clientes.length}</span>
              </Chip>
              <Chip activo={filtro === "con_saldo"} onClick={() => setFiltro("con_saldo")}>
                Con saldo <span className="tabular-nums">{conSaldo}</span>
              </Chip>
            </div>

            <div className="relative w-full md:max-w-xs">
              <label htmlFor="buscar-cliente-lista" className="sr-only">
                Buscar cliente por nombre o teléfono
              </label>
              <span className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground">
                <Search className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
              </span>
              <input
                id="buscar-cliente-lista"
                type="search"
                autoComplete="off"
                enterKeyHint="search"
                placeholder="Nombre o teléfono"
                value={texto}
                onChange={(e) => setTexto(e.target.value)}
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
          </div>
        )}

        {carga.tipo === "cargando" && (
          <div className="space-y-3 p-5" aria-label="Cargando clientes">
            {Array.from({ length: 5 }, (_, i) => (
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
              No pudimos cargar los clientes.
            </p>
            <button type="button" onClick={() => void cargar()} className={claseBoton.secundario}>
              <RotateCw className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
              Reintentar
            </button>
          </div>
        )}

        {carga.tipo === "listo" && clientes.length === 0 && (
          <div className="flex flex-col items-center px-5 py-14 text-center">
            <Users className="size-8 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />
            <p className="mt-3 font-serif text-xl font-semibold">Aún no hay clientes</p>
            <p className="mt-1 max-w-sm text-pretty text-sm text-muted-foreground">
              Regístralos aquí o al tomar su primer pedido.
            </p>
            <div className="mt-5">{botonRegistrar}</div>
          </div>
        )}

        {carga.tipo === "listo" && clientes.length > 0 && visibles.length === 0 && (
          <div className="flex flex-col items-center gap-3 px-5 py-10 text-center">
            <p className="text-sm">
              {texto.trim() ? "Ningún cliente coincide con la búsqueda." : "No hay clientes con saldo pendiente."}
            </p>
            <button
              type="button"
              onClick={() => {
                setTexto("");
                setFiltro("todos");
              }}
              className={claseBoton.secundario}
            >
              Ver todos
            </button>
          </div>
        )}

        {visibles.length > 0 && (
          <ul className="divide-y divide-border-soft md:hidden">
            {visibles.map((cliente) => (
              <li key={cliente.id}>
                <button
                  type="button"
                  onClick={() => setSeleccionado(cliente.id)}
                  className="w-full space-y-1.5 px-4 py-3 text-left text-sm transition-colors duration-150 hover:bg-fila-hover"
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="break-words font-medium">{cliente.nombre}</p>
                      <p className="whitespace-nowrap text-xs tabular-nums text-muted-foreground">
                        {formatearTelefono(cliente.telefono)}
                      </p>
                    </div>
                    <Saldo valor={cliente.saldo_pendiente} />
                  </div>
                  <p className="break-words text-xs text-muted-foreground">
                    {cliente.direccion_trabajo}
                    {cliente.numero_local && ` · Local ${cliente.numero_local}`} ·{" "}
                    {cliente.acepta_whatsapp ? "Acepta WhatsApp" : "Sin WhatsApp"}
                  </p>
                </button>
              </li>
            ))}
          </ul>
        )}

        {visibles.length > 0 && (
          <div className="hidden md:block">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs text-muted-foreground">
                  <th scope="col" className="px-5 py-3 font-medium">Cliente</th>
                  <th scope="col" className="px-3 py-3 font-medium">Dirección de trabajo</th>
                  <th scope="col" className="px-3 py-3 font-medium">WhatsApp</th>
                  <th scope="col" className="px-3 py-3 text-right font-medium">Saldo pendiente</th>
                  <th scope="col" className="w-12 px-3 py-3">
                    <span className="sr-only">Abrir</span>
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border-soft border-t border-border-soft">
                {visibles.map((cliente) => (
                  <tr
                    key={cliente.id}
                    onClick={() => setSeleccionado(cliente.id)}
                    className="cursor-pointer transition-colors duration-150 hover:bg-fila-hover"
                  >
                    <td className="px-5 py-3">
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          setSeleccionado(cliente.id);
                        }}
                        className="text-left font-medium text-primary underline-offset-2 hover:underline"
                      >
                        {cliente.nombre}
                      </button>
                      <p className="whitespace-nowrap text-xs tabular-nums text-muted-foreground">
                        {formatearTelefono(cliente.telefono)}
                      </p>
                    </td>
                    <td className="px-3 py-3">
                      {cliente.direccion_trabajo}
                      {cliente.numero_local && (
                        <span className="text-muted-foreground"> · Local {cliente.numero_local}</span>
                      )}
                    </td>
                    <td className="px-3 py-3">{cliente.acepta_whatsapp ? "Sí" : "No"}</td>
                    <td className="px-3 py-3 text-right">
                      <Saldo valor={cliente.saldo_pendiente} />
                    </td>
                    <td className="px-3 py-3 text-muted-foreground">
                      <ChevronRight className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <PanelCliente
        cliente={abierto}
        onCerrar={() => setSeleccionado(null)}
        onEditado={editado}
        onNuevoPedido={nuevoPedido}
      />

      <PanelLateral
        abierto={registrando}
        onCerrar={() => setRegistrando(false)}
        sobretitulo="Clientes"
        titulo="Nuevo cliente"
      >
        <FormularioCliente
          textoCancelar="Cancelar"
          onGuardado={registrado}
          onCancelar={() => setRegistrando(false)}
        />
      </PanelLateral>

      {pedidoPara && (
        <NuevoPedido
          abierto
          clienteInicial={pedidoPara}
          onCerrar={volverAlCliente}
          onGuardado={pedidoGuardado}
        />
      )}

      <Toast mensaje={aviso} onCerrar={() => setAviso(null)} />
    </>
  );
}

function Saldo({ valor }: { valor: number }) {
  return (
    <span
      className={cn(
        "shrink-0 whitespace-nowrap font-medium tabular-nums",
        valor === 0 && "font-normal text-muted-foreground",
      )}
    >
      {formatearPesos(valor)}
    </span>
  );
}
