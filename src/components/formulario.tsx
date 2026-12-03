"use client";

import { useEffect, type ReactNode } from "react";
import { CircleAlert, CircleCheck, Info, TriangleAlert } from "lucide-react";

import { leerMonto, mostrarMonto } from "@/lib/formato";
import { cn } from "@/lib/utils";

/** Piezas comunes de formularios (docs/diseno.md, "Formularios" y "Avisos"). */

export const claseCampo =
  "block h-[42px] w-full rounded-lg border border-input bg-card px-3 text-sm transition-colors duration-150 placeholder:text-muted-foreground/70 focus-visible:border-ring";
export const claseCampoError = "border-destructive";

export const claseBoton = {
  principal:
    "inline-flex h-10 items-center justify-center gap-2 rounded-lg bg-primary px-4 text-sm font-medium text-primary-foreground transition-[background-color,transform] duration-150 hover:bg-primary-hover active:scale-[0.96] disabled:pointer-events-none disabled:opacity-70",
  secundario:
    "inline-flex h-10 items-center justify-center gap-2 rounded-lg border border-border bg-card px-3 text-sm font-medium transition-[background-color,transform] duration-150 hover:bg-muted active:scale-[0.96] disabled:pointer-events-none disabled:opacity-60",
  fantasma:
    "inline-flex size-10 items-center justify-center rounded-lg text-muted-foreground transition-colors duration-150 hover:bg-muted hover:text-foreground",
};

export function Campo({
  id,
  etiqueta,
  obligatorio,
  error,
  ayuda,
  children,
  className,
}: {
  id: string;
  etiqueta: string;
  obligatorio?: boolean;
  error?: string;
  ayuda?: string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <div className={className}>
      <label htmlFor={id} className="mb-1.5 block text-[12.5px] font-medium">
        {etiqueta}
        {obligatorio && (
          <span className="font-normal text-muted-foreground"> (obligatorio)</span>
        )}
      </label>
      {children}
      {error ? (
        <p id={`${id}-error`} className="mt-1.5 text-[12.5px] text-estado-error-foreground">
          {error}
        </p>
      ) : (
        ayuda && (
          <p id={`${id}-ayuda`} className="mt-1.5 text-[12.5px] text-muted-foreground">
            {ayuda}
          </p>
        )
      )}
    </div>
  );
}

/** Props de accesibilidad para el input dentro de <Campo>. */
export function propsError(id: string, error?: string) {
  return {
    id,
    "aria-invalid": Boolean(error),
    "aria-describedby": error ? `${id}-error` : undefined,
  };
}

/** Campo de pesos: solo dígitos, con separador de miles mientras se escribe. */
export function CampoMonto({
  id,
  valor,
  onCambio,
  error,
}: {
  id: string;
  valor: number | null;
  onCambio: (valor: number | null) => void;
  error?: string;
}) {
  return (
    <div className="relative">
      <span className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-sm text-muted-foreground">
        $
      </span>
      <input
        {...propsError(id, error)}
        inputMode="numeric"
        autoComplete="off"
        value={mostrarMonto(valor)}
        onChange={(e) => onCambio(leerMonto(e.target.value))}
        className={cn(claseCampo, "pl-7 text-right tabular-nums", error && claseCampoError)}
      />
    </div>
  );
}

/** Opciones cortas y excluyentes (Contado / Crédito): control segmentado, no un select. */
export function ControlSegmentado<T extends string>({
  nombre,
  etiqueta,
  opciones,
  valor,
  onCambio,
  error,
}: {
  nombre: string;
  etiqueta: string;
  opciones: { valor: T; texto: string }[];
  valor: T | null;
  onCambio: (valor: T) => void;
  error?: string;
}) {
  return (
    <fieldset aria-describedby={error ? `${nombre}-error` : undefined}>
      <legend className="mb-1.5 text-[12.5px] font-medium">
        {etiqueta} <span className="font-normal text-muted-foreground">(obligatorio)</span>
      </legend>
      <div
        className={cn(
          "grid gap-1 rounded-lg bg-muted p-1",
          opciones.length === 2 ? "grid-cols-2" : "grid-cols-3",
          error && "ring-1 ring-destructive",
        )}
      >
        {/* `relative`: el radio `sr-only` es absoluto; sin esto se ubica arriba del panel y, al
            recibir el foco, el navegador desplaza el panel y esconde su encabezado. */}
        {opciones.map((opcion) => (
          <label
            key={opcion.valor}
            className={cn(
              "relative flex h-10 cursor-pointer items-center justify-center rounded-md text-sm font-medium transition-colors duration-150 has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-ring",
              valor === opcion.valor
                ? "bg-card text-foreground shadow-card"
                : "text-muted-foreground hover:text-foreground",
            )}
          >
            <input
              type="radio"
              name={nombre}
              value={opcion.valor}
              checked={valor === opcion.valor}
              onChange={() => onCambio(opcion.valor)}
              className="sr-only"
            />
            {opcion.texto}
          </label>
        ))}
      </div>
      {error && (
        <p id={`${nombre}-error`} className="mt-1.5 text-[12.5px] text-estado-error-foreground">
          {error}
        </p>
      )}
    </fieldset>
  );
}

const NOTAS = {
  informacion: {
    clase: "bg-estado-informacion text-estado-informacion-foreground",
    Icono: Info,
  },
  advertencia: {
    clase: "bg-estado-advertencia text-estado-advertencia-foreground",
    Icono: TriangleAlert,
  },
  error: { clase: "bg-estado-error text-estado-error-foreground", Icono: CircleAlert },
};

/** Nota en línea que explica una regla en el momento. */
export function Nota({
  tono = "informacion",
  children,
}: {
  tono?: keyof typeof NOTAS;
  children: ReactNode;
}) {
  const { clase, Icono } = NOTAS[tono];
  return (
    <p
      role={tono === "error" ? "alert" : undefined}
      className={cn("flex items-start gap-2 rounded-lg px-3 py-2.5 text-[13px]", clase)}
    >
      <Icono className="mt-0.5 size-4 shrink-0" strokeWidth={2} aria-hidden="true" />
      <span className="text-pretty">{children}</span>
    </p>
  );
}

/** Toast abajo al centro: dice qué pasó. Se cierra solo a los 5 segundos. */
export function Toast({ mensaje, onCerrar }: { mensaje: string | null; onCerrar: () => void }) {
  useEffect(() => {
    if (!mensaje) return;
    const temporizador = setTimeout(onCerrar, 5000);
    return () => clearTimeout(temporizador);
  }, [mensaje, onCerrar]);

  return (
    <div
      role="status"
      aria-live="polite"
      className="pointer-events-none fixed inset-x-0 bottom-[calc(5.5rem+env(safe-area-inset-bottom))] z-50 md:bottom-6 flex justify-center px-4"
    >
      {mensaje && (
        <p className="toast-entra flex max-w-md items-start gap-2 rounded-xl bg-secondary px-4 py-3 text-sm text-secondary-foreground shadow-card">
          <CircleCheck className="mt-0.5 size-[18px] shrink-0" strokeWidth={2} aria-hidden="true" />
          {mensaje}
        </p>
      )}
    </div>
  );
}
