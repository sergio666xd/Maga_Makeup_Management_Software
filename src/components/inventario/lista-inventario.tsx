"use client";

import { useCallback, useEffect, useState } from "react";
import { CircleAlert, LoaderCircle, Package, PackagePlus, RotateCw, Search, X } from "lucide-react";

import { api, type Producto } from "@/lib/api";
import { formatearPesos } from "@/lib/formato";
import { cn } from "@/lib/utils";

import { Chip } from "../chip";
import { BadgeInventario } from "../estado-pedido";
import { claseBoton, claseCampo, Toast } from "../formulario";
import { PanelLateral } from "../panel-lateral";
import { FormularioProducto } from "../productos/formulario-producto";
import { ImagenProducto } from "../productos/imagen-producto";

type Carga =
  | { tipo: "cargando" }
  | { tipo: "listo"; consulta: string; productos: Producto[] }
  | { tipo: "error" };

type Filtro = "todos" | "agotados";

/** HU02 · E4: texto exacto del escenario. */
const NO_ENCONTRADO = "Producto no encontrado";

/**
 * Sección Inventario (HU02, E3 y E4): todos los productos con su existencia, un buscador por
 * nombre, marca o peso y el filtro de agotados. Las existencias solo se consultan aquí: suben
 * con la llegada de productos (HU07). "Agotado" lo decide el backend.
 */
export function ListaInventario() {
  const [texto, setTexto] = useState("");
  const [consulta, setConsulta] = useState("");
  const [filtro, setFiltro] = useState<Filtro>("todos");
  const [carga, setCarga] = useState<Carga>({ tipo: "cargando" });
  const [panelAbierto, setPanelAbierto] = useState(false);
  const [aviso, setAviso] = useState<string | null>(null);

  // La búsqueda espera 300 ms después de la última tecla.
  useEffect(() => {
    const temporizador = setTimeout(() => setConsulta(texto.trim()), 300);
    return () => clearTimeout(temporizador);
  }, [texto]);

  const cargar = useCallback(async (q: string, signal?: AbortSignal) => {
    setCarga((actual) => (actual.tipo === "listo" ? actual : { tipo: "cargando" }));
    try {
      const productos = await api.inventario(q, false, { signal, cache: "no-store" });
      setCarga({ tipo: "listo", consulta: q, productos });
    } catch {
      if (!signal?.aborted) setCarga({ tipo: "error" });
    }
  }, []);

  useEffect(() => {
    const control = new AbortController();
    // eslint-disable-next-line react-hooks/set-state-in-effect -- carga desde la API
    void cargar(consulta, control.signal);
    return () => control.abort();
  }, [consulta, cargar]);

  const productos = carga.tipo === "listo" ? carga.productos : [];
  const agotados = productos.filter((p) => p.agotado).length;
  const visibles = filtro === "agotados" ? productos.filter((p) => p.agotado) : productos;
  const buscando = texto.trim() !== consulta || (carga.tipo === "listo" && carga.consulta !== consulta);
  const conBusqueda = carga.tipo === "listo" && carga.consulta !== "";

  function guardado(producto: Producto) {
    setPanelAbierto(false);
    setAviso(`${producto.nombre} quedó registrado con ${producto.existencia} en inventario.`);
    void cargar(consulta);
  }

  const botonRegistrar = (
    <button type="button" onClick={() => setPanelAbierto(true)} className={claseBoton.principal}>
      <PackagePlus className="size-[18px]" strokeWidth={2} aria-hidden="true" />
      Registrar producto
    </button>
  );

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
            Inventario
          </p>
          <h1 className="mt-2 text-balance font-serif text-[30px] font-semibold leading-tight">
            Existencias
          </h1>
          {carga.tipo === "listo" && !conBusqueda && productos.length > 0 && (
            <p className="mt-2 text-sm text-muted-foreground">
              <span className="tabular-nums">{productos.length}</span>{" "}
              {productos.length === 1 ? "producto" : "productos"} ·{" "}
              <span className="tabular-nums">{agotados}</span>{" "}
              {agotados === 1 ? "agotado" : "agotados"}
            </p>
          )}
        </div>
        {botonRegistrar}
      </div>

      <section aria-label="Productos del inventario" className="mt-8 rounded-xl bg-card shadow-card">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-soft p-4">
          <div className="flex flex-wrap gap-2" role="group" aria-label="Filtrar productos">
            <Chip activo={filtro === "todos"} onClick={() => setFiltro("todos")}>
              Todos <span className="tabular-nums">{productos.length}</span>
            </Chip>
            <Chip activo={filtro === "agotados"} onClick={() => setFiltro("agotados")}>
              Agotados <span className="tabular-nums">{agotados}</span>
            </Chip>
          </div>

          <div className="relative w-full md:max-w-xs">
            <label htmlFor="buscar-producto" className="sr-only">
              Buscar producto por nombre, marca o peso
            </label>
            <span className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground">
              {buscando ? (
                <LoaderCircle className="size-[18px] animate-spin" strokeWidth={1.5} aria-hidden="true" />
              ) : (
                <Search className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
              )}
            </span>
            <input
              id="buscar-producto"
              type="search"
              autoComplete="off"
              enterKeyHint="search"
              placeholder="Nombre, marca o peso"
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

        {carga.tipo === "cargando" && (
          <div className="space-y-3 p-5" aria-label="Cargando inventario">
            {Array.from({ length: 4 }, (_, i) => (
              <div key={i} className="h-12 animate-pulse rounded-lg bg-muted" />
            ))}
          </div>
        )}

        {carga.tipo === "error" && (
          <div role="alert" className="flex flex-wrap items-center justify-between gap-3 p-5">
            <p className="flex items-center gap-2 text-sm">
              <CircleAlert className="size-5 text-estado-error-foreground" strokeWidth={1.5} aria-hidden="true" />
              No pudimos cargar el inventario.
            </p>
            <button type="button" onClick={() => void cargar(consulta)} className={claseBoton.secundario}>
              <RotateCw className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
              Reintentar
            </button>
          </div>
        )}

        {/* E4 · Producto no encontrado: el mensaje y ninguna existencia. */}
        {carga.tipo === "listo" && conBusqueda && productos.length === 0 && (
          <div role="status" className="flex flex-col items-center gap-3 px-5 py-12 text-center">
            <Search className="size-8 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />
            <p className="font-serif text-xl font-semibold">{NO_ENCONTRADO}</p>
            <p className="max-w-sm text-pretty text-sm text-muted-foreground">
              Ningún producto registrado coincide con «{carga.consulta}». Revisa el nombre o
              regístralo.
            </p>
            <button type="button" onClick={() => setTexto("")} className={claseBoton.secundario}>
              Borrar búsqueda
            </button>
          </div>
        )}

        {carga.tipo === "listo" && !conBusqueda && productos.length === 0 && (
          <div className="flex flex-col items-center px-5 py-14 text-center">
            <Package className="size-8 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />
            <p className="mt-3 font-serif text-xl font-semibold">Aún no hay productos</p>
            <p className="mt-1 max-w-sm text-pretty text-sm text-muted-foreground">
              Registra los productos que vendes para ver sus existencias.
            </p>
            <div className="mt-5">{botonRegistrar}</div>
          </div>
        )}

        {carga.tipo === "listo" && productos.length > 0 && visibles.length === 0 && (
          <div className="flex flex-col items-center gap-3 px-5 py-10 text-center">
            <p className="text-sm">No hay productos agotados.</p>
            <button type="button" onClick={() => setFiltro("todos")} className={claseBoton.secundario}>
              Ver todos
            </button>
          </div>
        )}

        {visibles.length > 0 && (
          <ul className="divide-y divide-border-soft md:hidden">
            {visibles.map((producto) => (
              <li key={producto.id} className="flex items-start gap-3 px-4 py-3 text-sm">
                <ImagenProducto src={producto.imagen_url} nombre={producto.nombre} />
                <div className="min-w-0 flex-1 space-y-1.5">
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <p className="min-w-0 break-words font-medium">{producto.nombre}</p>
                    <BadgeInventario valor={producto.agotado ? "agotado" : "disponible"} />
                  </div>
                  <p className="break-words text-xs text-muted-foreground">
                    {[producto.marca, producto.peso].filter(Boolean).join(" · ")}
                  </p>
                  <p className="flex flex-wrap justify-between gap-x-3 text-xs text-muted-foreground">
                    <span>
                      Existencia{" "}
                      <span className="font-medium tabular-nums text-foreground">
                        {producto.existencia}
                      </span>
                    </span>
                    <span className="tabular-nums">{formatearPesos(producto.valor_venta)}</span>
                  </p>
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
                  <th scope="col" className="px-5 py-3 font-medium">Producto</th>
                  <th scope="col" className="px-3 py-3 font-medium">Marca</th>
                  <th scope="col" className="px-3 py-3 font-medium">Peso</th>
                  <th scope="col" className="px-3 py-3 text-right font-medium">Precio de venta</th>
                  <th scope="col" className="px-3 py-3 text-right font-medium">Existencia</th>
                  <th scope="col" className="px-5 py-3 font-medium">Estado</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border-soft border-t border-border-soft">
                {visibles.map((producto) => (
                  <tr key={producto.id} className="transition-colors duration-150 hover:bg-fila-hover">
                    <td className="px-5 py-3">
                      <div className="flex items-center gap-3">
                        <ImagenProducto src={producto.imagen_url} nombre={producto.nombre} />
                        <span className="font-medium">{producto.nombre}</span>
                      </div>
                    </td>
                    <td className="px-3 py-3">{producto.marca}</td>
                    <td className="px-3 py-3 text-muted-foreground">{producto.peso ?? "—"}</td>
                    <td className="whitespace-nowrap px-3 py-3 text-right tabular-nums">
                      {formatearPesos(producto.valor_venta)}
                    </td>
                    <td className="px-3 py-3 text-right font-medium tabular-nums">
                      {producto.existencia}
                    </td>
                    <td className="px-5 py-3">
                      <BadgeInventario valor={producto.agotado ? "agotado" : "disponible"} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <PanelLateral
        abierto={panelAbierto}
        onCerrar={() => setPanelAbierto(false)}
        sobretitulo="Inventario"
        titulo="Registrar producto"
      >
        {panelAbierto && (
          <FormularioProducto
            nombreInicial={texto.trim()}
            onGuardado={guardado}
            onCancelar={() => setPanelAbierto(false)}
            textoCancelar="Cancelar"
          />
        )}
      </PanelLateral>
      <Toast mensaje={aviso} onCerrar={() => setAviso(null)} />
    </>
  );
}
