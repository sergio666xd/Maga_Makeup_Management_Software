"use client";

import { useEffect, useState, type FormEvent } from "react";
import { Banknote, Building2, LoaderCircle, Smartphone } from "lucide-react";

import {
  api,
  ApiError,
  type MedioPago,
  type Pedido,
  type PedidoEnLista,
} from "@/lib/api";
import { formatearPesos, formatearTelefono } from "@/lib/formato";
import { cn } from "@/lib/utils";

import {
  Campo,
  claseBoton,
  claseCampo,
  claseCampoError,
  Nota,
  propsError,
} from "../formulario";
import { PanelLateral } from "../panel-lateral";

type Errores = Record<string, string>;

const MENSAJES = {
  valor: "Escribe un valor mayor a $0.",
  fecha: "Elige la fecha del pago.",
  medio: "Elige el medio de pago.",
  comprobante: "Escribe el número de comprobante de la transferencia.",
  red: "No pudimos registrar el pago. Revisa tu conexión e inténtalo de nuevo.",
};

const MEDIOS: { valor: MedioPago; texto: string; icono: typeof Banknote }[] = [
  { valor: "efectivo", texto: "Efectivo", icono: Banknote },
  { valor: "transferencia_bancolombia", texto: "Transferencia Bancolombia", icono: Building2 },
  { valor: "transferencia_nequi", texto: "Transferencia Nequi", icono: Smartphone },
];

function fechaHoyColombia(): string {
  // Fecha actual en zona America/Bogota (UTC-5) en formato YYYY-MM-DD.
  const ahora = new Date(Date.now() - 5 * 60 * 60 * 1000);
  return ahora.toISOString().slice(0, 10);
}

/** Panel lateral para confirmar y registrar el pago de un pedido de contado (HU09, RN04). */
export function RegistrarPagoContado({
  pedido,
  onCerrar,
  onGuardado,
}: {
  pedido: PedidoEnLista | null;
  onCerrar: () => void;
  onGuardado: (pedidoActualizado: Pedido) => void;
}) {
  const [valorTexto, setValorTexto] = useState("");
  const [fecha, setFecha] = useState(fechaHoyColombia);
  const [medio, setMedio] = useState<MedioPago | null>(null);
  const [comprobante, setComprobante] = useState("");
  const [errores, setErrores] = useState<Errores>({});
  const [guardando, setGuardando] = useState(false);

  useEffect(() => {
    if (!pedido) return;
    setValorTexto(String(pedido.total));
    setFecha(fechaHoyColombia());
    setMedio(null);
    setComprobante("");
    setErrores({});
    setGuardando(false);
  }, [pedido]);

  const esTransferencia =
    medio === "transferencia_bancolombia" || medio === "transferencia_nequi";

  async function guardar(evento?: FormEvent) {
    evento?.preventDefault();
    if (!pedido) return;

    const valorNumero = valorTexto ? Number(valorTexto) : 0;
    const nuevos: Errores = {};
    if (!valorNumero || valorNumero <= 0) nuevos.valor = MENSAJES.valor;
    if (!fecha.trim()) nuevos.fecha = MENSAJES.fecha;
    if (!medio) nuevos.medio = MENSAJES.medio;
    if (esTransferencia && !comprobante.trim()) {
      nuevos.comprobante = MENSAJES.comprobante;
    }

    setErrores(nuevos);
    if (Object.keys(nuevos).length > 0) return;

    setGuardando(true);
    try {
      const actualizado = await api.registrarPagoContado(pedido.id, {
        valor: valorNumero,
        fecha: `${fecha}T12:00:00-05:00`,
        medio,
        comprobante: esTransferencia ? comprobante.trim() : null,
      });
      onGuardado(actualizado);
    } catch (error) {
      if (error instanceof ApiError && error.status === 422) {
        setErrores(error.fields);
      } else if (error instanceof ApiError) {
        setErrores({ form: error.message });
      } else {
        setErrores({ form: MENSAJES.red });
      }
      setGuardando(false);
    }
  }

  const pie = pedido ? (
    <div className="flex items-center justify-end gap-3">
      <button
        type="button"
        onClick={onCerrar}
        disabled={guardando}
        className={claseBoton.secundario}
      >
        Cancelar
      </button>
      <button
        type="submit"
        form="form-pago-contado"
        disabled={guardando}
        className={cn(claseBoton.principal, "h-11")}
      >
        {guardando && (
          <LoaderCircle
            className="size-[18px] animate-spin"
            strokeWidth={2}
            aria-hidden="true"
          />
        )}
        {guardando ? "Registrando…" : "Confirmar pago"}
      </button>
    </div>
  ) : undefined;

  return (
    <PanelLateral
      abierto={pedido !== null}
      onCerrar={onCerrar}
      sobretitulo="Pago de contado"
      titulo={pedido ? `Pedido #${pedido.consecutivo}` : "Registrar pago"}
      pie={pie}
    >
      {pedido && (
        <form
          id="form-pago-contado"
          noValidate
          onSubmit={guardar}
          className="space-y-6"
        >
          {errores.form && <Nota tono="error">{errores.form}</Nota>}

          {/* Resumen del pedido */}
          <div className="flex items-start justify-between gap-3 rounded-lg bg-muted px-3.5 py-3">
            <div className="min-w-0 text-sm">
              <p className="font-medium">{pedido.cliente.nombre}</p>
              <p className="tabular-nums text-muted-foreground">
                {formatearTelefono(pedido.cliente.telefono)}
              </p>
            </div>
            <div className="text-right">
              <p className="text-xs text-muted-foreground">Total pedido</p>
              <p className="font-serif text-lg font-semibold tabular-nums">
                {formatearPesos(pedido.total)}
              </p>
            </div>
          </div>

          {/* 1. Valor */}
          <Campo
            id="pago-valor"
            etiqueta="Valor recibido (COP)"
            obligatorio
            error={errores.valor || undefined}
          >
            <input
              {...propsError("pago-valor", errores.valor || undefined)}
              type="text"
              inputMode="numeric"
              value={valorTexto}
              onChange={(e) => {
                const digitos = e.target.value.replace(/\D/g, "");
                setValorTexto(digitos);
                setErrores((prev) => ({ ...prev, valor: "" }));
              }}
              className={cn(
                claseCampo,
                "tabular-nums",
                errores.valor && claseCampoError,
              )}
            />
            {valorTexto && Number(valorTexto) > 0 && (
              <p className="mt-1 text-xs tabular-nums text-muted-foreground">
                {formatearPesos(Number(valorTexto))}
              </p>
            )}
          </Campo>

          {/* 2. Fecha */}
          <Campo
            id="pago-fecha"
            etiqueta="Fecha del pago"
            obligatorio
            error={errores.fecha || undefined}
          >
            <input
              {...propsError("pago-fecha", errores.fecha || undefined)}
              type="date"
              value={fecha}
              onChange={(e) => {
                setFecha(e.target.value);
                setErrores((prev) => ({ ...prev, fecha: "" }));
              }}
              className={cn(
                claseCampo,
                "tabular-nums",
                errores.fecha && claseCampoError,
              )}
            />
          </Campo>

          {/* 3. Medio de pago (RN04) */}
          <fieldset className="space-y-2">
            <legend className="text-[12.5px] font-medium">
              Medio de pago <span className="text-primary">*</span>
            </legend>
            <div className="grid grid-cols-1 gap-2">
              {MEDIOS.map((opcion) => {
                const Icono = opcion.icono;
                const seleccionado = medio === opcion.valor;
                return (
                  <label
                    key={opcion.valor}
                    className={cn(
                      "flex cursor-pointer items-center gap-3 rounded-lg border px-3.5 py-2.5 text-sm font-medium transition-colors duration-150",
                      seleccionado
                        ? "border-primary bg-primary/5 text-foreground"
                        : "border-border bg-card text-foreground hover:bg-fila-hover",
                    )}
                  >
                    <input
                      type="radio"
                      name="medio_pago"
                      className="sr-only"
                      checked={seleccionado}
                      onChange={() => {
                        setMedio(opcion.valor);
                        setErrores((prev) => ({
                          ...prev,
                          medio: "",
                          comprobante: "",
                        }));
                      }}
                    />
                    <Icono
                      className={cn(
                        "size-[18px] shrink-0",
                        seleccionado ? "text-primary" : "text-muted-foreground",
                      )}
                      strokeWidth={1.75}
                      aria-hidden="true"
                    />
                    <span>{opcion.texto}</span>
                  </label>
                );
              })}
            </div>
            {errores.medio && (
              <p className="text-[12.5px] text-estado-error-foreground">
                {errores.medio}
              </p>
            )}
          </fieldset>

          {/* 4. Comprobante obligatorio si es transferencia (RN04) */}
          {esTransferencia && (
            <Campo
              id="pago-comprobante"
              etiqueta="Número de comprobante"
              obligatorio
              error={errores.comprobante || undefined}
            >
              <input
                {...propsError(
                  "pago-comprobante",
                  errores.comprobante || undefined,
                )}
                type="text"
                placeholder="Ej. 00482910"
                value={comprobante}
                onChange={(e) => {
                  setComprobante(e.target.value);
                  setErrores((prev) => ({ ...prev, comprobante: "" }));
                }}
                className={cn(
                  claseCampo,
                  "tabular-nums",
                  errores.comprobante && claseCampoError,
                )}
              />
            </Campo>
          )}
        </form>
      )}
    </PanelLateral>
  );
}
