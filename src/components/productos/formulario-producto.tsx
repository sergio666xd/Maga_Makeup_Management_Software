"use client";

import { useEffect, useState, type FormEvent } from "react";
import { ImagePlus, LoaderCircle } from "lucide-react";

import {
  api,
  ApiError,
  type Id,
  type Producto,
  type ProductoNuevo,
  type Proveedor,
} from "@/lib/api";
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

type Errores = Partial<Record<keyof ProductoNuevo | "form", string>>;

const TAMANO_MAX = 2 * 1024 * 1024;
const TIPOS = ["image/jpeg", "image/png", "image/webp"];

// Los mensajes que cuentan son los de la API (backend/schemas/productos.py).
export const MENSAJES = {
  nombre: "Escribe el nombre del producto.",
  marca: "Escribe la marca del producto.",
  precio_compra: "Escribe a qué precio se compró.",
  valor_venta: "Escribe a qué precio se va a vender.",
  existencia: "Escribe cuántas unidades hay en inventario.",
  imagen: "Agrega una imagen del producto.",
  imagenTipo: "La imagen debe ser JPG, PNG o WebP.",
  imagenTamano: "La imagen pesa más de 2 MB. Elige una más liviana.",
  red: "No pudimos guardar el producto. Revisa tu conexión e inténtalo de nuevo.",
};

function leerComoDataUrl(archivo: File): Promise<string> {
  return new Promise((resolver, rechazar) => {
    const lector = new FileReader();
    lector.onload = () => resolver(String(lector.result));
    lector.onerror = () => rechazar(lector.error);
    lector.readAsDataURL(archivo);
  });
}

/**
 * Imagen del producto: vista previa, tipo y tamaño (JPG, PNG o WebP de máximo 2 MB).
 * Al editar, `actual` muestra la imagen guardada hasta que se elige otra.
 */
export function CampoImagen({
  valor,
  actual,
  obligatorio = true,
  error,
  onCambio,
  onError,
}: {
  valor: string | null;
  actual?: string;
  obligatorio?: boolean;
  error?: string;
  onCambio: (dataUrl: string) => void;
  onError: (mensaje: string) => void;
}) {
  async function elegir(archivo: File | undefined) {
    if (!archivo) return;
    if (!TIPOS.includes(archivo.type)) return onError(MENSAJES.imagenTipo);
    if (archivo.size > TAMANO_MAX) return onError(MENSAJES.imagenTamano);
    onCambio(await leerComoDataUrl(archivo));
  }

  // La imagen guardada puede no cargar (p. ej. datos de prueba sin archivo): se muestra el ícono.
  const [falloActual, setFalloActual] = useState(false);
  const vista = valor ?? (falloActual ? undefined : actual);
  return (
    <Campo
      id="producto-imagen"
      etiqueta="Imagen"
      obligatorio={obligatorio}
      error={error}
      ayuda="JPG, PNG o WebP de máximo 2 MB."
    >
      <label
        className={cn(
          "relative flex cursor-pointer items-center gap-3 rounded-lg border border-dashed border-input p-3 text-sm transition-colors duration-150 hover:bg-muted has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-ring",
          error && "border-destructive",
        )}
      >
        {vista ? (
          // eslint-disable-next-line @next/next/no-img-element -- vista previa local o imagen privada de la API
          <img
            src={vista}
            alt=""
            onError={() => setFalloActual(true)}
            className="size-14 rounded-md object-cover"
          />
        ) : (
          <span className="flex size-14 items-center justify-center rounded-md bg-muted">
            <ImagePlus className="size-5 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />
          </span>
        )}
        <span className="font-medium">
          {valor || actual ? "Cambiar imagen" : "Elegir imagen"}
        </span>
        <input
          {...propsError("producto-imagen", error)}
          type="file"
          accept={TIPOS.join(",")}
          onChange={(e) => void elegir(e.target.files?.[0])}
          className="sr-only"
        />
      </label>
    </Campo>
  );
}

/** Aviso de producto repetido con el botón para abrir el que ya existe (sección Inventario). */
export function AvisoRepetido({
  mensaje,
  onAbrir,
}: {
  mensaje: string;
  onAbrir: () => void;
}) {
  return (
    <div className="space-y-2 rounded-lg bg-estado-advertencia px-3 py-2.5 text-[13px] text-estado-advertencia-foreground">
      <p className="text-pretty">
        {mensaje} Si llegó de otro proveedor, ábrelo y agrégale el proveedor con su precio.
      </p>
      <button type="button" onClick={onAbrir} className={claseBoton.secundario}>
        Abrir producto
      </button>
    </div>
  );
}

/** Registrar un producto nuevo: siempre se piden el precio de compra y el de venta (HU01, E5). */
export function FormularioProducto({
  nombreInicial,
  onGuardado,
  onCancelar,
  onAbrirExistente,
  textoCancelar = "Volver al pedido",
}: {
  nombreInicial: string;
  onGuardado: (producto: Producto) => void;
  onCancelar: () => void;
  /** Sección Inventario: si ya existe, ofrece abrirlo para agregarle el proveedor. */
  onAbrirExistente?: (id: Id) => void;
  /** Texto del botón secundario: en Nuevo pedido vuelve al pedido; en Inventario, cancela. */
  textoCancelar?: string;
}) {
  const [datos, setDatos] = useState<ProductoNuevo>({
    nombre: nombreInicial,
    marca: "",
    peso: "",
    precio_compra: null,
    valor_venta: null,
    existencia: null,
    proveedor_id: null,
    imagen: null,
  });
  const [proveedores, setProveedores] = useState<Proveedor[]>([]);
  const [errores, setErrores] = useState<Errores>({});
  const [guardando, setGuardando] = useState(false);
  const [existente, setExistente] = useState<Id | null>(null);

  useEffect(() => {
    const control = new AbortController();
    api
      .proveedores({ signal: control.signal })
      .then(setProveedores)
      .catch(() => {
        // Sin la lista, el producto se puede guardar sin proveedor.
      });
    return () => control.abort();
  }, []);

  function cambiar<K extends keyof ProductoNuevo>(campo: K, valor: ProductoNuevo[K]) {
    setDatos((anterior) => ({ ...anterior, [campo]: valor }));
  }

  async function guardar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const nuevos: Errores = {};
    if (!datos.nombre.trim()) nuevos.nombre = MENSAJES.nombre;
    if (!datos.marca.trim()) nuevos.marca = MENSAJES.marca;
    if (!datos.precio_compra) nuevos.precio_compra = MENSAJES.precio_compra;
    if (!datos.valor_venta) nuevos.valor_venta = MENSAJES.valor_venta;
    if (datos.existencia === null) nuevos.existencia = MENSAJES.existencia;
    if (!datos.imagen) nuevos.imagen = MENSAJES.imagen;
    setErrores(nuevos);
    if (Object.keys(nuevos).length > 0) return;

    setGuardando(true);
    try {
      onGuardado(await api.registrarProducto({ ...datos, peso: datos.peso?.trim() || null }));
    } catch (error) {
      if (error instanceof ApiError && error.status === 422) setErrores(error.fields);
      else if (error instanceof ApiError && error.status === 409) {
        setErrores({ nombre: error.message });
        setExistente(error.existenteId);
      }
      else if (error instanceof ApiError && error.status === 503)
        setErrores({ form: error.message });
      else setErrores({ form: MENSAJES.red });
      setGuardando(false);
    }
  }

  const vendePorDebajo =
    datos.precio_compra !== null &&
    datos.valor_venta !== null &&
    datos.valor_venta < datos.precio_compra;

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
      {existente && onAbrirExistente && errores.nombre && (
        <AvisoRepetido mensaje="Este producto ya está registrado." onAbrir={() => onAbrirExistente(existente)} />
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
            value={datos.peso ?? ""}
            onChange={(e) => cambiar("peso", e.target.value)}
            className={claseCampo}
          />
        </Campo>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <Campo
          id="producto-precio_compra"
          etiqueta="¿A qué precio se compró?"
          obligatorio
          error={errores.precio_compra}
        >
          <CampoMonto
            id="producto-precio_compra"
            valor={datos.precio_compra}
            onCambio={(v) => cambiar("precio_compra", v)}
            error={errores.precio_compra}
          />
        </Campo>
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
      </div>
      {vendePorDebajo && (
        <Nota tono="advertencia">
          El precio de venta es menor que el de compra. Puedes guardarlo así si es a propósito.
        </Nota>
      )}

      <div className="grid gap-4 sm:grid-cols-2">
        <Campo
          id="producto-existencia"
          etiqueta="Cantidad en inventario"
          obligatorio
          error={errores.existencia}
        >
          <input
            {...propsError("producto-existencia", errores.existencia)}
            inputMode="numeric"
            value={datos.existencia ?? ""}
            onChange={(e) => {
              const digitos = e.target.value.replace(/\D/g, "");
              cambiar("existencia", digitos ? Number(digitos) : null);
            }}
            className={cn(
              claseCampo,
              "text-right tabular-nums",
              errores.existencia && claseCampoError,
            )}
          />
        </Campo>
        <Campo id="producto-proveedor" etiqueta="Proveedor" error={errores.proveedor_id}>
          <select
            {...propsError("producto-proveedor", errores.proveedor_id)}
            value={datos.proveedor_id ?? ""}
            onChange={(e) =>
              cambiar("proveedor_id", e.target.value ? Number(e.target.value) : null)
            }
            className={claseCampo}
          >
            <option value="">Sin proveedor</option>
            {proveedores.map((p) => (
              <option key={p.id} value={p.id}>
                {p.nombre}
              </option>
            ))}
          </select>
        </Campo>
      </div>

      <CampoImagen
        valor={datos.imagen}
        error={errores.imagen}
        onCambio={(imagen) => {
          cambiar("imagen", imagen);
          setErrores((e) => ({ ...e, imagen: undefined }));
        }}
        onError={(mensaje) => setErrores((e) => ({ ...e, imagen: mensaje }))}
      />

      <div className="flex flex-col-reverse gap-2 pt-2 sm:flex-row sm:justify-end">
        <button type="button" onClick={onCancelar} className={claseBoton.secundario}>
          {textoCancelar}
        </button>
        <button type="submit" disabled={guardando} className={claseBoton.principal}>
          {guardando && (
            <LoaderCircle className="size-[18px] animate-spin" strokeWidth={2} aria-hidden="true" />
          )}
          {guardando ? "Guardando…" : "Guardar producto"}
        </button>
      </div>
    </form>
  );
}
