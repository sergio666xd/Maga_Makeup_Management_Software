"use client";

import { useEffect, useState, type FormEvent } from "react";
import { LoaderCircle, Plus, Trash2 } from "lucide-react";

import {
  api,
  ApiError,
  type Id,
  type Producto,
  type ProductoEditado,
  type Proveedor,
} from "@/lib/api";
import { formatearPesos } from "@/lib/formato";
import { cn } from "@/lib/utils";

import {
  Campo,
  CampoMonto,
  claseBoton,
  claseCampo,
  claseCampoError,
  Nota,
  propsError,
} from "../formulario";
import { AvisoRepetido, CampoImagen, MENSAJES } from "./formulario-producto";

type Fila = ProductoEditado["proveedores"][number] & { clave: number };
type Errores = Partial<Record<keyof ProductoEditado | "form" | `precio-${number}`, string>>;

const SIN_PROVEEDOR = "Sin proveedor";
const FALTA_PRECIO = MENSAJES.precio_compra;

let siguienteClave = 0;
function fila(datos: Omit<Fila, "clave">): Fila {
  siguienteClave += 1;
  return { ...datos, clave: siguienteClave };
}

/**
 * Editar un producto (sección Inventario): nombre, marca, peso, precio de venta, imagen y los
 * proveedores con su precio de compra. La existencia no se edita aquí: se ajusta con motivo.
 * Las reglas (un precio al menos, sin repetidos, el más alto como referencia) las decide la API;
 * aquí solo se avisan antes de guardar.
 */
export function EditarProducto({
  producto,
  onGuardado,
  onCancelar,
  onAbrirExistente,
}: {
  producto: Producto;
  onGuardado: (producto: Producto) => void;
  onCancelar: () => void;
  onAbrirExistente: (id: Id) => void;
}) {
  const [datos, setDatos] = useState({
    nombre: producto.nombre,
    marca: producto.marca,
    peso: producto.peso ?? "",
    valor_venta: producto.valor_venta as number | null,
    imagen: null as string | null,
  });
  const [filas, setFilas] = useState<Fila[]>(() =>
    producto.proveedores.map((p) =>
      fila({ proveedor_id: p.proveedor_id, precio_compra: p.precio_compra }),
    ),
  );
  const [catalogo, setCatalogo] = useState<Proveedor[]>([]);
  const [errores, setErrores] = useState<Errores>({});
  const [existente, setExistente] = useState<Id | null>(null);
  const [guardando, setGuardando] = useState(false);

  useEffect(() => {
    const control = new AbortController();
    api
      .proveedores({ signal: control.signal })
      .then(setCatalogo)
      .catch(() => {
        // Sin la lista se pueden cambiar los precios de los proveedores que ya tiene.
      });
    return () => control.abort();
  }, []);

  function cambiar<K extends keyof typeof datos>(campo: K, valor: (typeof datos)[K]) {
    setDatos((anterior) => ({ ...anterior, [campo]: valor }));
  }

  function cambiarFila(clave: number, cambios: Partial<Fila>) {
    setFilas((actuales) => actuales.map((f) => (f.clave === clave ? { ...f, ...cambios } : f)));
    setErrores((e) => ({ ...e, proveedores: undefined }));
  }

  // Proveedores elegibles en una fila: los que no están en otra fila. "Sin proveedor", máximo uno.
  function opciones(actual: Fila) {
    const usados = new Set(filas.filter((f) => f.clave !== actual.clave).map((f) => f.proveedor_id));
    return {
      sinProveedor: !usados.has(null),
      proveedores: catalogo.filter((p) => !usados.has(p.id)),
    };
  }

  const libres = catalogo.filter((p) => !filas.some((f) => f.proveedor_id === p.id));
  const puedeAgregar = libres.length > 0 || !filas.some((f) => f.proveedor_id === null);

  function agregarFila() {
    const proveedor = libres[0]?.id ?? null;
    setFilas((actuales) => [...actuales, fila({ proveedor_id: proveedor, precio_compra: null })]);
  }

  async function guardar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const nuevos: Errores = {};
    if (!datos.nombre.trim()) nuevos.nombre = MENSAJES.nombre;
    if (!datos.marca.trim()) nuevos.marca = MENSAJES.marca;
    if (!datos.valor_venta) nuevos.valor_venta = MENSAJES.valor_venta;
    filas.forEach((f, i) => {
      if (!f.precio_compra) nuevos[`precio-${i}`] = FALTA_PRECIO;
    });
    setErrores(nuevos);
    setExistente(null);
    if (Object.keys(nuevos).length > 0) return;

    setGuardando(true);
    try {
      onGuardado(
        await api.editarProducto(producto.id, {
          nombre: datos.nombre,
          marca: datos.marca,
          peso: datos.peso.trim() || null,
          valor_venta: datos.valor_venta,
          proveedores: filas.map(({ proveedor_id, precio_compra }) => ({
            proveedor_id,
            precio_compra,
          })),
          imagen: datos.imagen,
        }),
      );
    } catch (error) {
      if (error instanceof ApiError && error.status === 422) {
        const porRuta: Errores = { ...error.fields };
        for (const [ruta, mensaje] of Object.entries(error.paths)) {
          const coincide = /^proveedores\.(\d+)\.precio_compra$/.exec(ruta);
          if (coincide) porRuta[`precio-${Number(coincide[1])}`] = mensaje;
        }
        setErrores(porRuta);
      } else if (error instanceof ApiError && error.status === 409) {
        setErrores({ nombre: error.message });
        setExistente(error.existenteId);
      } else if (error instanceof ApiError && error.status === 503) {
        setErrores({ form: error.message });
      } else {
        setErrores({ form: MENSAJES.red });
      }
      setGuardando(false);
    }
  }

  const precios = filas.map((f) => f.precio_compra ?? 0).filter((p) => p > 0);
  const referencia = precios.length > 0 ? Math.max(...precios) : null;
  const vendePorDebajo =
    referencia !== null && datos.valor_venta !== null && datos.valor_venta < referencia;
  const cambioPrecioVenta = datos.valor_venta !== producto.valor_venta;

  return (
    <form noValidate onSubmit={guardar} className="space-y-4">
      {errores.form && <Nota tono="error">{errores.form}</Nota>}

      <Campo id="producto-nombre" etiqueta="Nombre" obligatorio error={errores.nombre}>
        <input
          {...propsError("producto-nombre", errores.nombre)}
          value={datos.nombre}
          onChange={(e) => cambiar("nombre", e.target.value)}
          className={cn(claseCampo, errores.nombre && claseCampoError)}
        />
      </Campo>
      {existente && (
        <AvisoRepetido
          mensaje="Ya hay otro producto con ese nombre, marca y peso."
          onAbrir={() => onAbrirExistente(existente)}
        />
      )}

      <div className="grid gap-4 sm:grid-cols-[1fr_9rem]">
        <Campo id="producto-marca" etiqueta="Marca" obligatorio error={errores.marca}>
          <input
            {...propsError("producto-marca", errores.marca)}
            value={datos.marca}
            onChange={(e) => cambiar("marca", e.target.value)}
            className={cn(claseCampo, errores.marca && claseCampoError)}
          />
        </Campo>
        <Campo id="producto-peso" etiqueta="Peso" ayuda="Ej. 30 ml">
          <input
            id="producto-peso"
            value={datos.peso}
            onChange={(e) => cambiar("peso", e.target.value)}
            className={claseCampo}
          />
        </Campo>
      </div>

      <Campo
        id="producto-valor_venta"
        etiqueta="¿A qué precio se va a vender?"
        obligatorio
        error={errores.valor_venta}
      >
        <CampoMonto
          id="producto-valor_venta"
          valor={datos.valor_venta}
          onCambio={(v) => cambiar("valor_venta", v)}
          error={errores.valor_venta}
        />
      </Campo>
      {cambioPrecioVenta && (
        <Nota>Los pedidos ya registrados conservan el precio con el que se guardaron.</Nota>
      )}

      <fieldset aria-describedby={errores.proveedores ? "proveedores-error" : undefined}>
        <legend className="text-[12.5px] font-medium">
          Proveedores y precios de compra{" "}
          <span className="font-normal text-muted-foreground">(al menos uno)</span>
        </legend>
        <p className="mt-0.5 text-[12.5px] text-muted-foreground">
          Si el producto llega de varios proveedores, agrégalos aquí en vez de registrarlo otra vez.
        </p>

        <ul className="mt-3 space-y-3">
          {filas.map((f, i) => {
            const { sinProveedor, proveedores } = opciones(f);
            const idProveedor = `proveedor-${f.clave}`;
            const idPrecio = `precio-${f.clave}`;
            const errorPrecio = errores[`precio-${i}`];
            const nombreActual =
              producto.proveedores.find((p) => p.proveedor_id === f.proveedor_id)
                ?.proveedor_nombre ?? SIN_PROVEEDOR;
            return (
              <li
                key={f.clave}
                className="grid grid-cols-[1fr_auto] items-end gap-x-2 gap-y-2 rounded-lg border border-border-soft p-3 sm:grid-cols-[1fr_9rem_auto]"
              >
                <Campo id={idProveedor} etiqueta="Proveedor">
                  <select
                    id={idProveedor}
                    value={f.proveedor_id ?? ""}
                    onChange={(e) =>
                      cambiarFila(f.clave, {
                        proveedor_id: e.target.value ? Number(e.target.value) : null,
                      })
                    }
                    className={claseCampo}
                  >
                    {(sinProveedor || f.proveedor_id === null) && (
                      <option value="">{SIN_PROVEEDOR}</option>
                    )}
                    {f.proveedor_id && !proveedores.some((p) => p.id === f.proveedor_id) && (
                      <option value={f.proveedor_id}>{nombreActual}</option>
                    )}
                    {proveedores.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.nombre}
                      </option>
                    ))}
                  </select>
                </Campo>
                <button
                  type="button"
                  onClick={() => setFilas((actuales) => actuales.filter((x) => x.clave !== f.clave))}
                  disabled={filas.length === 1}
                  aria-label={`Quitar ${f.proveedor_id ? nombreActualDe(f, catalogo, nombreActual) : "precio sin proveedor"}`}
                  className={cn(
                    claseBoton.fantasma,
                    "sm:order-last disabled:pointer-events-none disabled:opacity-40",
                  )}
                >
                  <Trash2 className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
                </button>
                <div className="col-span-2 sm:col-span-1">
                  <Campo id={idPrecio} etiqueta="Precio de compra" error={errorPrecio}>
                    <CampoMonto
                      id={idPrecio}
                      valor={f.precio_compra}
                      onCambio={(v) => {
                        cambiarFila(f.clave, { precio_compra: v });
                        setErrores((e) => ({ ...e, [`precio-${i}`]: undefined }));
                      }}
                      error={errorPrecio}
                    />
                  </Campo>
                </div>
              </li>
            );
          })}
        </ul>

        {errores.proveedores && (
          <p id="proveedores-error" className="mt-2 text-[12.5px] text-estado-error-foreground">
            {errores.proveedores}
          </p>
        )}
        {puedeAgregar && (
          <button type="button" onClick={agregarFila} className={cn(claseBoton.secundario, "mt-3")}>
            <Plus className="size-[18px]" strokeWidth={2} aria-hidden="true" />
            Agregar proveedor
          </button>
        )}
        {referencia !== null && filas.length > 1 && (
          <p className="mt-2 text-[12.5px] text-muted-foreground">
            Precio de referencia para el costo:{" "}
            <span className="font-medium tabular-nums text-foreground">
              {formatearPesos(referencia)}
            </span>{" "}
            (el más alto).
          </p>
        )}
      </fieldset>

      {vendePorDebajo && (
        <Nota tono="advertencia">
          El precio de venta es menor que el precio de compra más alto. Puedes guardarlo así si es a
          propósito.
        </Nota>
      )}

      <CampoImagen
        valor={datos.imagen}
        actual={producto.imagen_url}
        obligatorio={false}
        error={errores.imagen}
        onCambio={(imagen) => {
          cambiar("imagen", imagen);
          setErrores((e) => ({ ...e, imagen: undefined }));
        }}
        onError={(mensaje) => setErrores((e) => ({ ...e, imagen: mensaje }))}
      />

      <div className="flex flex-col-reverse gap-2 pt-2 sm:flex-row sm:justify-end">
        <button type="button" onClick={onCancelar} className={claseBoton.secundario}>
          Cancelar
        </button>
        <button type="submit" disabled={guardando} className={claseBoton.principal}>
          {guardando && (
            <LoaderCircle className="size-[18px] animate-spin" strokeWidth={2} aria-hidden="true" />
          )}
          {guardando ? "Guardando…" : "Guardar cambios"}
        </button>
      </div>
    </form>
  );
}

function nombreActualDe(f: Fila, catalogo: Proveedor[], respaldo: string): string {
  return catalogo.find((p) => p.id === f.proveedor_id)?.nombre ?? respaldo;
}
