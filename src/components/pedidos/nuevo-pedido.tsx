"use client";

import { useEffect, useState, type FormEvent } from "react";
import { LoaderCircle, Minus, Plus, Search, Trash2, UserPlus, PackagePlus } from "lucide-react";

import {
  api,
  ApiError,
  type CalculoPedido,
  type Cliente,
  type ModalidadEntrega,
  type ModalidadPago,
  type Pedido,
  type Producto,
} from "@/lib/api";
import { formatearPesos, formatearTelefono } from "@/lib/formato";
import { cn } from "@/lib/utils";

import { FormularioCliente } from "../clientes/formulario-cliente";
import { BadgeInventario, nombreEstado } from "../estado-pedido";
import {
  Campo,
  claseBoton,
  claseCampo,
  claseCampoError,
  ControlSegmentado,
  Nota,
  propsError,
} from "../formulario";
import { PanelLateral } from "../panel-lateral";
import { FormularioProducto } from "../productos/formulario-producto";
import { ImagenProducto } from "../productos/imagen-producto";

type Linea = { producto: Producto; cantidad: number | null };
type Vista = "pedido" | "cliente" | "producto";
type Busqueda = "inicial" | "buscando" | "no_existe" | "error";
type Errores = Record<string, string>;

// Los mensajes que cuentan son los de la API (backend/schemas/pedidos.py).
const MENSAJES = {
  cliente_id: "Selecciona un cliente.",
  lineas: "Agrega al menos un producto.",
  cantidad: "La cantidad debe ser mayor a 0.",
  modalidad_pago: "Elige la modalidad de pago: contado o crédito.",
  telefono: "Escribe el teléfono del cliente.",
  busqueda: "No pudimos buscar. Revisa tu conexión e inténtalo de nuevo.",
  red: "No pudimos guardar el pedido. Revisa tu conexión e inténtalo de nuevo.",
  calculo: "No pudimos confirmar el total. Se vuelve a calcular al guardar.",
};

/** Respuesta del backend junto con el pedido que se mandó a calcular (HU03). */
type Calculo =
  | { firma: string; firmaLineas: string; resultado: CalculoPedido }
  | { firma: string; firmaLineas: string; error: string };

/**
 * Panel "Nuevo pedido" (HU01, HU03): cliente, productos, pago y entrega, con el total.
 * Con `clienteInicial` abre con ese cliente ya elegido (sección Clientes); se puede cambiar.
 */
export function NuevoPedido({
  abierto,
  clienteInicial = null,
  onCerrar,
  onGuardado,
}: {
  abierto: boolean;
  clienteInicial?: Cliente | null;
  onCerrar: () => void;
  onGuardado: (pedido: Pedido) => void;
}) {
  const [vista, setVista] = useState<Vista>("pedido");
  const [telefono, setTelefono] = useState("");
  const [busqueda, setBusqueda] = useState<Busqueda>("inicial");
  const [cliente, setCliente] = useState<Cliente | null>(clienteInicial);
  const [lineas, setLineas] = useState<Linea[]>([]);
  const [textoProducto, setTextoProducto] = useState("");
  const [resultados, setResultados] = useState<Producto[] | null>(null);
  const [modalidadPago, setModalidadPago] = useState<ModalidadPago | null>(null);
  const [modalidadEntrega, setModalidadEntrega] = useState<ModalidadEntrega | null>(null);
  const [direccion, setDireccion] = useState(clienteInicial?.direccion_trabajo ?? "");
  const [fecha, setFecha] = useState("");
  const [errores, setErrores] = useState<Errores>({});
  const [guardando, setGuardando] = useState(false);
  const [calculo, setCalculo] = useState<Calculo | null>(null);

  function reiniciar() {
    setVista("pedido");
    setTelefono("");
    setBusqueda("inicial");
    setCliente(clienteInicial);
    setLineas([]);
    setTextoProducto("");
    setResultados(null);
    setModalidadPago(null);
    setModalidadEntrega(null);
    setDireccion(clienteInicial?.direccion_trabajo ?? "");
    setFecha("");
    setErrores({});
    setGuardando(false);
    setCalculo(null);
  }

  function cerrar() {
    reiniciar();
    onCerrar();
  }

  // Buscar productos mientras se escribe (espera 250 ms entre teclas).
  useEffect(() => {
    const texto = textoProducto.trim();
    if (!texto) {
      setResultados(null);
      return;
    }
    const control = new AbortController();
    const temporizador = setTimeout(() => {
      api
        .buscarProductos(texto, { signal: control.signal })
        .then(setResultados)
        .catch(() => {
          if (!control.signal.aborted) setResultados([]);
        });
    }, 250);
    return () => {
      clearTimeout(temporizador);
      control.abort();
    };
  }, [textoProducto]);

  async function buscarCliente() {
    if (!telefono.trim()) {
      setErrores((e) => ({ ...e, telefono: MENSAJES.telefono }));
      return;
    }
    setBusqueda("buscando");
    setErrores((e) => ({ ...e, telefono: "", cliente_id: "" }));
    try {
      elegirCliente(await api.buscarCliente(telefono));
    } catch (error) {
      if (error instanceof ApiError && error.status === 404) setBusqueda("no_existe");
      else if (error instanceof ApiError && error.status === 422) {
        setBusqueda("inicial");
        setErrores((e) => ({ ...e, telefono: error.fields.telefono ?? error.message }));
      } else setBusqueda("error");
    }
  }

  function elegirCliente(nuevo: Cliente) {
    setCliente(nuevo);
    setBusqueda("inicial");
    setDireccion(nuevo.direccion_trabajo);
    setErrores((e) => ({ ...e, cliente_id: "" }));
    setVista("pedido");
  }

  function agregarProducto(producto: Producto) {
    setLineas((actuales) => {
      const existente = actuales.find((l) => l.producto.id === producto.id);
      if (existente)
        return actuales.map((l) =>
          l === existente ? { ...l, cantidad: (l.cantidad ?? 0) + 1 } : l,
        );
      return [...actuales, { producto, cantidad: 1 }];
    });
    setTextoProducto("");
    setResultados(null);
    setErrores((e) => ({ ...e, lineas: "" }));
    setVista("pedido");
  }

  function cambiarCantidad(indice: number, cantidad: number | null) {
    setLineas((actuales) => actuales.map((l, i) => (i === indice ? { ...l, cantidad } : l)));
  }

  // HU03: el total y la cuota inicial los decide el backend. Mientras responde, se muestra
  // un total provisional con los precios que ya tiene la pantalla.
  const lineasValidas = lineas
    .filter((l) => (l.cantidad ?? 0) > 0)
    .map((l) => ({ producto_id: l.producto.id, cantidad: l.cantidad as number }));
  const firma = JSON.stringify({ lineas: lineasValidas, modalidad_pago: modalidadPago });
  const firmaLineas = JSON.stringify(lineasValidas);
  // Solo cuenta la respuesta del pedido tal como está ahora, no la de un cambio anterior.
  const vigente = calculo?.firma === firma ? calculo : null;
  const calculoActual = vigente && "resultado" in vigente ? vigente.resultado : null;
  const errorCalculo = vigente && "error" in vigente ? vigente.error : "";
  const totalProvisional = lineas.reduce(
    (suma, l) => suma + (l.cantidad ?? 0) * l.producto.valor_venta,
    0,
  );
  const total = calculoActual?.total ?? totalProvisional;
  const requiereCuota = modalidadPago ? (calculoActual?.requiere_cuota_inicial ?? null) : null;
  // HU02: existencias según el backend. Mientras responde no se muestra nada, salvo que solo haya
  // cambiado la modalidad de pago: las existencias no dependen de ella, así que se conservan y el
  // panel no se encoge ni salta al elegir «Contado» o «Crédito».
  const calculoExistencias =
    calculo && "resultado" in calculo && calculo.firmaLineas === firmaLineas
      ? calculo.resultado
      : null;
  const existencias = new Map(calculoExistencias?.lineas.map((l) => [l.producto_id, l]) ?? []);

  // Recalcular con el backend cada vez que cambian productos, cantidades o modalidad (300 ms).
  useEffect(() => {
    const pedido = JSON.parse(firma) as Parameters<typeof api.calcularPedido>[0];
    if (pedido.lineas.length === 0) return;
    const firmaLineas = JSON.stringify(pedido.lineas);
    const control = new AbortController();
    const temporizador = setTimeout(() => {
      api
        .calcularPedido(pedido, { signal: control.signal })
        .then((resultado) => setCalculo({ firma, firmaLineas, resultado }))
        .catch((error: unknown) => {
          if (control.signal.aborted) return;
          setCalculo({
            firma,
            firmaLineas,
            error:
              error instanceof ApiError && error.status === 422
                ? (error.fields.lineas ?? MENSAJES.calculo)
                : MENSAJES.calculo,
          });
        });
    }, 300);
    return () => {
      clearTimeout(temporizador);
      control.abort();
    };
  }, [firma]);

  async function guardar(evento?: FormEvent) {
    evento?.preventDefault();
    const nuevos: Errores = {};
    if (!cliente) nuevos.cliente_id = MENSAJES.cliente_id;
    if (lineas.length === 0) nuevos.lineas = MENSAJES.lineas;
    lineas.forEach((l, i) => {
      if (!l.cantidad) nuevos[`lineas.${i}.cantidad`] = MENSAJES.cantidad;
    });
    if (!modalidadPago) nuevos.modalidad_pago = MENSAJES.modalidad_pago;
    setErrores(nuevos);
    if (Object.keys(nuevos).length > 0) return;

    setGuardando(true);
    try {
      const pedido = await api.registrarPedido({
        cliente_id: cliente?.id ?? null,
        modalidad_pago: modalidadPago,
        lineas: lineas.map((l) => ({ producto_id: l.producto.id, cantidad: l.cantidad })),
        modalidad_entrega: modalidadEntrega,
        direccion_entrega: modalidadEntrega === "domicilio" ? direccion : null,
        // La fecha se escribe en hora de Colombia (UTC-5, sin horario de verano).
        fecha_entrega_acordada: fecha ? `${fecha}:00-05:00` : null,
      });
      reiniciar();
      onGuardado(pedido);
    } catch (error) {
      if (error instanceof ApiError && error.status === 422) setErrores(error.paths);
      else setErrores({ form: MENSAJES.red });
      setGuardando(false);
    }
  }

  const pie =
    vista === "pedido" ? (
      <div className="space-y-3">
        <div className="flex items-center justify-between gap-4">
          <div className="min-w-0" aria-live="polite">
            <p className="text-xs text-muted-foreground">
              {calculoActual ? "Total" : "Total provisional"}
            </p>
            <p className="font-serif text-2xl font-semibold tabular-nums">
              {formatearPesos(total)}
            </p>
            {errorCalculo && (
              <p className="text-xs text-estado-error-foreground">{errorCalculo}</p>
            )}
          </div>
          <button
            type="submit"
            form="form-nuevo-pedido"
            disabled={guardando}
            className={cn(claseBoton.principal, "h-11")}
          >
            {guardando && (
              <LoaderCircle className="size-[18px] animate-spin" strokeWidth={2} aria-hidden="true" />
            )}
            {guardando ? "Guardando…" : "Guardar pedido"}
          </button>
        </div>
      </div>
    ) : undefined;

  return (
    <PanelLateral
      abierto={abierto}
      onCerrar={cerrar}
      sobretitulo="Pedidos"
      titulo={
        vista === "cliente"
          ? "Registrar cliente"
          : vista === "producto"
            ? "Registrar producto"
            : "Nuevo pedido"
      }
      pie={pie}
    >
      {vista === "cliente" && (
        <FormularioCliente
          telefonoInicial={telefono}
          onGuardado={elegirCliente}
          onCancelar={() => setVista("pedido")}
        />
      )}

      {vista === "producto" && (
        <FormularioProducto
          nombreInicial={textoProducto}
          onGuardado={agregarProducto}
          onCancelar={() => setVista("pedido")}
        />
      )}

      {vista === "pedido" && (
        <form id="form-nuevo-pedido" noValidate onSubmit={guardar} className="space-y-7">
          {errores.form && <Nota tono="error">{errores.form}</Nota>}

          {/* 1. Cliente */}
          <section aria-labelledby="titulo-cliente" className="space-y-3">
            <h3 id="titulo-cliente" className="text-sm font-semibold">
              Cliente
            </h3>
            {cliente ? (
              <div className="flex items-start justify-between gap-3 rounded-lg bg-muted px-3 py-3">
                <div className="min-w-0 text-sm">
                  <p className="font-medium">{cliente.nombre}</p>
                  <p className="tabular-nums text-muted-foreground">
                    {formatearTelefono(cliente.telefono)}
                  </p>
                  <p className="truncate text-muted-foreground">
                    {cliente.direccion_trabajo}
                    {cliente.numero_local && ` · Local ${cliente.numero_local}`}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    setCliente(null);
                    setTelefono("");
                  }}
                  className="shrink-0 text-sm font-medium text-primary hover:underline"
                >
                  Cambiar
                </button>
              </div>
            ) : (
              <>
                <Campo
                  id="pedido-telefono"
                  etiqueta="Teléfono del cliente"
                  obligatorio
                  error={errores.telefono || errores.cliente_id || undefined}
                >
                  <div className="flex gap-2">
                    <input
                      {...propsError(
                        "pedido-telefono",
                        errores.telefono || errores.cliente_id || undefined,
                      )}
                      type="tel"
                      inputMode="tel"
                      placeholder="300 555 0112"
                      value={telefono}
                      onChange={(e) => {
                        setTelefono(e.target.value);
                        setBusqueda("inicial");
                      }}
                      onKeyDown={(e) => {
                        if (e.key === "Enter") {
                          e.preventDefault();
                          void buscarCliente();
                        }
                      }}
                      className={cn(
                        claseCampo,
                        "tabular-nums",
                        (errores.telefono || errores.cliente_id) && claseCampoError,
                      )}
                    />
                    <button
                      type="button"
                      onClick={() => void buscarCliente()}
                      disabled={busqueda === "buscando"}
                      className={cn(claseBoton.secundario, "h-[42px] shrink-0")}
                    >
                      {busqueda === "buscando" ? (
                        <LoaderCircle className="size-[18px] animate-spin" strokeWidth={1.5} aria-hidden="true" />
                      ) : (
                        <Search className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
                      )}
                      Buscar
                    </button>
                  </div>
                </Campo>
                {busqueda === "no_existe" && (
                  <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg bg-estado-advertencia px-3 py-2.5 text-[13px] text-estado-advertencia-foreground">
                    <span>No hay un cliente con ese teléfono.</span>
                    <button
                      type="button"
                      onClick={() => setVista("cliente")}
                      className="inline-flex items-center gap-1.5 font-medium underline-offset-2 hover:underline"
                    >
                      <UserPlus className="size-4" strokeWidth={2} aria-hidden="true" />
                      Registrar cliente
                    </button>
                  </div>
                )}
                {busqueda === "error" && <Nota tono="error">{MENSAJES.busqueda}</Nota>}
              </>
            )}
          </section>

          {/* 2. Productos */}
          <section aria-labelledby="titulo-productos" className="space-y-3">
            <h3 id="titulo-productos" className="text-sm font-semibold">
              Productos
            </h3>
            <div className="relative">
              <Campo id="pedido-producto" etiqueta="Buscar por nombre, marca o peso" error={errores.lineas || undefined}>
                <input
                  {...propsError("pedido-producto", errores.lineas || undefined)}
                  type="search"
                  autoComplete="off"
                  placeholder="Labial, base, Marca A…"
                  value={textoProducto}
                  onChange={(e) => setTextoProducto(e.target.value)}
                  className={cn(claseCampo, errores.lineas && claseCampoError)}
                />
              </Campo>
              {resultados && (
                <div className="mt-2 overflow-hidden rounded-lg border border-border bg-card">
                  {resultados.length === 0 ? (
                    <p className="px-3 py-3 text-sm text-muted-foreground">
                      No hay productos con ese nombre.
                    </p>
                  ) : (
                    <ul className="max-h-64 divide-y divide-border-soft overflow-y-auto">
                      {resultados.map((producto) => (
                        <li key={producto.id}>
                          <button
                            type="button"
                            onClick={() => agregarProducto(producto)}
                            className="flex w-full items-center gap-3 px-3 py-2 text-left transition-colors duration-150 hover:bg-fila-hover"
                          >
                            <ImagenProducto src={producto.imagen_url} nombre={producto.nombre} />
                            <span className="min-w-0 flex-1">
                              <span className="block truncate text-sm font-medium">
                                {producto.nombre}
                              </span>
                              <span className="block truncate text-xs text-muted-foreground">
                                {[producto.marca, producto.peso].filter(Boolean).join(" · ")} ·{" "}
                                {producto.existencia} en inventario
                              </span>
                            </span>
                            <span className="text-sm tabular-nums">
                              {formatearPesos(producto.valor_venta)}
                            </span>
                          </button>
                        </li>
                      ))}
                    </ul>
                  )}
                  <button
                    type="button"
                    onClick={() => setVista("producto")}
                    className="flex w-full items-center gap-2 border-t border-border-soft px-3 py-2.5 text-sm font-medium text-primary transition-colors duration-150 hover:bg-fila-hover"
                  >
                    <PackagePlus className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
                    Registrar producto nuevo
                  </button>
                </div>
              )}
            </div>

            {lineas.length > 0 && (
              <ul className="divide-y divide-border-soft rounded-lg border border-border">
                {lineas.map((linea, indice) => {
                  const error = errores[`lineas.${indice}.cantidad`];
                  return (
                    <li key={linea.producto.id} className="px-3 py-3">
                      <div className="flex items-center gap-3">
                        <ImagenProducto src={linea.producto.imagen_url} nombre={linea.producto.nombre} />
                        <div className="min-w-0 flex-1">
                          <p className="truncate text-sm font-medium">{linea.producto.nombre}</p>
                          <p className="text-xs tabular-nums text-muted-foreground">
                            {formatearPesos(linea.producto.valor_venta)} c/u
                          </p>
                          <Existencia linea={existencias.get(linea.producto.id)} />
                        </div>
                        <p className="text-sm font-medium tabular-nums">
                          {formatearPesos((linea.cantidad ?? 0) * linea.producto.valor_venta)}
                        </p>
                      </div>
                      <div className="mt-2 flex items-center justify-between gap-3">
                        <div className="flex items-center gap-1">
                          <button
                            type="button"
                            aria-label={`Quitar una unidad de ${linea.producto.nombre}`}
                            onClick={() =>
                              cambiarCantidad(indice, Math.max(1, (linea.cantidad ?? 1) - 1))
                            }
                            className={claseBoton.fantasma}
                          >
                            <Minus className="size-4" strokeWidth={2} aria-hidden="true" />
                          </button>
                          <label htmlFor={`cantidad-${indice}`} className="sr-only">
                            Cantidad de {linea.producto.nombre}
                          </label>
                          <input
                            id={`cantidad-${indice}`}
                            inputMode="numeric"
                            aria-invalid={Boolean(error)}
                            value={linea.cantidad ?? ""}
                            onChange={(e) => {
                              const digitos = e.target.value.replace(/\D/g, "");
                              cambiarCantidad(indice, digitos ? Number(digitos) : null);
                            }}
                            className={cn(
                              claseCampo,
                              "h-10 w-16 text-center tabular-nums",
                              error && claseCampoError,
                            )}
                          />
                          <button
                            type="button"
                            aria-label={`Agregar una unidad de ${linea.producto.nombre}`}
                            onClick={() => cambiarCantidad(indice, (linea.cantidad ?? 0) + 1)}
                            className={claseBoton.fantasma}
                          >
                            <Plus className="size-4" strokeWidth={2} aria-hidden="true" />
                          </button>
                        </div>
                        <button
                          type="button"
                          onClick={() => setLineas((ls) => ls.filter((_, i) => i !== indice))}
                          className="inline-flex h-10 items-center gap-1.5 rounded-lg px-2 text-sm text-muted-foreground hover:text-foreground"
                        >
                          <Trash2 className="size-4" strokeWidth={1.5} aria-hidden="true" />
                          Quitar
                        </button>
                      </div>
                      {error && (
                        <p className="mt-1 text-[12.5px] text-estado-error-foreground">{error}</p>
                      )}
                    </li>
                  );
                })}
              </ul>
            )}
            {/* HU02 · E1 y E2: el resultado lo da el backend; al guardar queda registrado. */}
            {lineas.length > 0 && calculoExistencias?.requiere_compra === true && (
              <Nota tono="advertencia">
                Hay productos sin existencias suficientes: el pedido requiere compra al proveedor.
                Puedes guardarlo igual.
              </Nota>
            )}
            {lineas.length > 0 && calculoExistencias?.requiere_compra === false && (
              <Nota>Todos los productos están disponibles. No requiere compra al proveedor.</Nota>
            )}
          </section>

          {/* 3. Pago y entrega */}
          <section aria-labelledby="titulo-pago" className="space-y-4">
            <h3 id="titulo-pago" className="text-sm font-semibold">
              Pago y entrega
            </h3>
            <ControlSegmentado<ModalidadPago>
              nombre="modalidad_pago"
              etiqueta="Modalidad de pago"
              opciones={[
                { valor: "contado", texto: "Contado" },
                { valor: "credito", texto: "Crédito" },
              ]}
              valor={modalidadPago}
              onCambio={(v) => {
                setModalidadPago(v);
                setErrores((e) => ({ ...e, modalidad_pago: "" }));
              }}
              error={errores.modalidad_pago || undefined}
            />
            {/* HU03 · E3 y E4: lo decide el backend (RN01); sin modalidad no se muestra nada. */}
            {requiereCuota === true && (
              <Nota tono="advertencia">
                Este pedido requiere cuota inicial. Al guardarlo queda en «
                {nombreEstado("esperando_cuota_inicial")}» hasta que se registre la cuota.
              </Nota>
            )}
            {requiereCuota === false && <Nota>Este pedido no requiere cuota inicial.</Nota>}
            {modalidadPago === "contado" && (
              <Nota>
                Un pedido de contado no genera deuda. Queda pendiente de pago hasta que se confirme.
              </Nota>
            )}

            <fieldset>
              <legend className="mb-1.5 text-[12.5px] font-medium">Entrega</legend>
              <div className="grid grid-cols-2 gap-1 rounded-lg bg-muted p-1">
                {(
                  [
                    { valor: "domicilio", texto: "Domicilio" },
                    { valor: "bodega", texto: "Recoger en bodega" },
                  ] as const
                ).map((opcion) => (
                  <label
                    key={opcion.valor}
                    className={cn(
                      "relative flex h-10 cursor-pointer items-center justify-center rounded-md text-sm font-medium transition-colors duration-150 has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-ring",
                      modalidadEntrega === opcion.valor
                        ? "bg-card shadow-card"
                        : "text-muted-foreground hover:text-foreground",
                    )}
                  >
                    <input
                      type="radio"
                      name="modalidad_entrega"
                      className="sr-only"
                      checked={modalidadEntrega === opcion.valor}
                      onChange={() => setModalidadEntrega(opcion.valor)}
                    />
                    {opcion.texto}
                  </label>
                ))}
              </div>
              <p className="mt-1.5 text-[12.5px] text-muted-foreground">
                Opcional. El costo del envío se calcula al despachar.
              </p>
            </fieldset>

            {modalidadEntrega === "domicilio" && (
              <Campo id="pedido-direccion" etiqueta="Dirección de entrega" error={errores.direccion_entrega || undefined}>
                <input
                  {...propsError("pedido-direccion", errores.direccion_entrega || undefined)}
                  value={direccion}
                  onChange={(e) => setDireccion(e.target.value)}
                  className={claseCampo}
                />
              </Campo>
            )}
            {modalidadEntrega && (
              <Campo
                id="pedido-fecha"
                etiqueta="Fecha y hora acordadas"
                error={errores.fecha_entrega_acordada || undefined}
              >
                <input
                  {...propsError("pedido-fecha", errores.fecha_entrega_acordada || undefined)}
                  type="datetime-local"
                  value={fecha}
                  onChange={(e) => setFecha(e.target.value)}
                  className={cn(claseCampo, "tabular-nums")}
                />
              </Campo>
            )}
          </section>
        </form>
      )}
    </PanelLateral>
  );
}

/** Existencia de un producto del pedido (HU02): Disponible, o la existencia y lo que falta. */
function Existencia({ linea }: { linea?: CalculoPedido["lineas"][number] }) {
  if (!linea) return null;
  if (linea.disponible) {
    return (
      <p className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-muted-foreground">
        <BadgeInventario valor="disponible" />
        <span className="tabular-nums">{linea.existencia} en inventario</span>
      </p>
    );
  }
  return (
    <p className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-muted-foreground">
      <BadgeInventario valor={linea.existencia > 0 ? "requiere_compra" : "agotado"} />
      <span className="tabular-nums">
        Existencia {linea.existencia} · Faltan {linea.faltantes}
      </span>
    </p>
  );
}
