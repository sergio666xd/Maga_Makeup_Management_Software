"use client";

import { useState, type FormEvent } from "react";
import { LoaderCircle } from "lucide-react";

import { api, ApiError, type MotivoAjuste, type Producto } from "@/lib/api";
import { cn } from "@/lib/utils";

import { Campo, claseBoton, claseCampo, claseCampoError, Nota, propsError } from "../formulario";

type Errores = Partial<Record<"existencia" | "motivo" | "nota" | "form", string>>;

/** Mismos textos que backend/reglas/inventario.py (MOTIVOS_AJUSTE); la API decide. */
const MOTIVOS: { valor: MotivoAjuste; texto: string; ayuda: string }[] = [
  { valor: "conteo", texto: "Conteo físico", ayuda: "Contaste y hay otra cantidad." },
  { valor: "danado", texto: "Producto dañado o vencido", ayuda: "Se retiran unidades." },
  { valor: "correccion", texto: "Corrección de un error", ayuda: "Se registró mal antes." },
  { valor: "otro", texto: "Otro", ayuda: "Cuéntalo en la nota." },
];

const MENSAJES = {
  existencia: "Escribe cuántas unidades hay ahora.",
  igual: "La existencia nueva es igual a la actual. Escribe la cantidad que hay ahora.",
  motivo: "Elige el motivo del ajuste.",
  nota: "Cuenta en pocas palabras por qué cambia la existencia.",
  red: "No pudimos guardar el ajuste. Revisa tu conexión e inténtalo de nuevo.",
};

/**
 * Ajustar la existencia a mano (sección Inventario): la cantidad que hay ahora y el motivo.
 * Queda en el historial con quién y cuándo. La llegada de compras (HU07) no pasa por aquí.
 */
export function AjustarExistencia({
  producto,
  onGuardado,
  onCancelar,
}: {
  producto: Producto;
  onGuardado: (producto: Producto) => void;
  onCancelar: () => void;
}) {
  const [existencia, setExistencia] = useState<number | null>(null);
  const [motivo, setMotivo] = useState<MotivoAjuste | null>(null);
  const [nota, setNota] = useState("");
  const [errores, setErrores] = useState<Errores>({});
  const [guardando, setGuardando] = useState(false);

  async function guardar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const nuevos: Errores = {};
    if (existencia === null) nuevos.existencia = MENSAJES.existencia;
    else if (existencia === producto.existencia) nuevos.existencia = MENSAJES.igual;
    if (!motivo) nuevos.motivo = MENSAJES.motivo;
    if (motivo === "otro" && !nota.trim()) nuevos.nota = MENSAJES.nota;
    setErrores(nuevos);
    if (Object.keys(nuevos).length > 0) return;

    setGuardando(true);
    try {
      onGuardado(
        await api.ajustarExistencia(producto.id, {
          existencia,
          motivo,
          nota: nota.trim() || null,
        }),
      );
    } catch (error) {
      if (error instanceof ApiError && error.status === 422) setErrores(error.fields);
      else if (error instanceof ApiError && error.status === 404) setErrores({ form: error.message });
      else setErrores({ form: MENSAJES.red });
      setGuardando(false);
    }
  }

  const diferencia = existencia === null ? null : existencia - producto.existencia;

  return (
    <form noValidate onSubmit={guardar} className="space-y-5">
      {errores.form && <Nota tono="error">{errores.form}</Nota>}

      <div className="rounded-lg bg-muted px-4 py-3 text-sm">
        <p className="font-medium">{producto.nombre}</p>
        <p className="mt-0.5 text-muted-foreground">
          Existencia actual{" "}
          <span className="font-medium tabular-nums text-foreground">{producto.existencia}</span>
        </p>
      </div>

      <Campo
        id="ajuste-existencia"
        etiqueta="¿Cuántas unidades hay ahora?"
        obligatorio
        error={errores.existencia}
      >
        <input
          {...propsError("ajuste-existencia", errores.existencia)}
          inputMode="numeric"
          autoComplete="off"
          value={existencia ?? ""}
          onChange={(e) => {
            const digitos = e.target.value.replace(/\D/g, "");
            setExistencia(digitos ? Number(digitos) : null);
            setErrores((x) => ({ ...x, existencia: undefined }));
          }}
          className={cn(
            claseCampo,
            "text-right tabular-nums",
            errores.existencia && claseCampoError,
          )}
        />
      </Campo>
      {diferencia !== null && diferencia !== 0 && (
        <p className="-mt-3 text-[12.5px] text-muted-foreground">
          {diferencia > 0 ? "Suben" : "Bajan"}{" "}
          <span className="font-medium tabular-nums text-foreground">{Math.abs(diferencia)}</span>{" "}
          {Math.abs(diferencia) === 1 ? "unidad" : "unidades"}.
          {existencia === 0 && " Quedará agotado."}
        </p>
      )}

      <fieldset aria-describedby={errores.motivo ? "ajuste-motivo-error" : undefined}>
        <legend className="mb-1.5 text-[12.5px] font-medium">
          Motivo <span className="font-normal text-muted-foreground">(obligatorio)</span>
        </legend>
        <div className="grid gap-2 sm:grid-cols-2">
          {MOTIVOS.map((opcion) => (
            <label
              key={opcion.valor}
              className={cn(
                "relative flex cursor-pointer flex-col rounded-lg border px-3 py-2.5 text-sm transition-colors duration-150 has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-ring",
                motivo === opcion.valor
                  ? "border-primary bg-estado-marca"
                  : "border-border hover:bg-muted",
                errores.motivo && "border-destructive",
              )}
            >
              <input
                type="radio"
                name="ajuste-motivo"
                value={opcion.valor}
                checked={motivo === opcion.valor}
                onChange={() => {
                  setMotivo(opcion.valor);
                  setErrores((x) => ({ ...x, motivo: undefined, nota: undefined }));
                }}
                className="sr-only"
              />
              <span className="font-medium">{opcion.texto}</span>
              <span className="text-[12.5px] text-muted-foreground">{opcion.ayuda}</span>
            </label>
          ))}
        </div>
        {errores.motivo && (
          <p id="ajuste-motivo-error" className="mt-1.5 text-[12.5px] text-estado-error-foreground">
            {errores.motivo}
          </p>
        )}
      </fieldset>

      <Campo
        id="ajuste-nota"
        etiqueta="Nota"
        obligatorio={motivo === "otro"}
        error={errores.nota}
        ayuda={motivo === "otro" ? undefined : "Opcional."}
      >
        <textarea
          {...propsError("ajuste-nota", errores.nota)}
          rows={3}
          maxLength={300}
          value={nota}
          onChange={(e) => {
            setNota(e.target.value);
            setErrores((x) => ({ ...x, nota: undefined }));
          }}
          className={cn(claseCampo, "h-auto py-2.5", errores.nota && claseCampoError)}
        />
      </Campo>

      <div className="flex flex-col-reverse gap-2 pt-2 sm:flex-row sm:justify-end">
        <button type="button" onClick={onCancelar} className={claseBoton.secundario}>
          Cancelar
        </button>
        <button type="submit" disabled={guardando} className={claseBoton.principal}>
          {guardando && (
            <LoaderCircle className="size-[18px] animate-spin" strokeWidth={2} aria-hidden="true" />
          )}
          {guardando ? "Guardando…" : "Guardar ajuste"}
        </button>
      </div>
    </form>
  );
}
