"use client";

import { useCallback, useEffect, useState, type ReactNode } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  CircleAlert,
  FileDown,
  LoaderCircle,
  ReceiptText,
  RotateCw,
  Send,
  UserX,
} from "lucide-react";

import {
  api,
  ApiError,
  type CompraEstadoCuenta,
  type EstadoCuenta as Estado,
} from "@/lib/api";
import {
  formatearFechaConAnio,
  formatearFechaHora,
  formatearPesos,
  formatearTelefono,
} from "@/lib/formato";
import { cn } from "@/lib/utils";

import { claseBoton, Nota, Toast } from "../formulario";
import { EstadoDeuda } from "./estado-deuda";

type Carga =
  | { tipo: "cargando" }
  | { tipo: "listo"; estado: Estado }
  | { tipo: "no_existe" }
  | { tipo: "error" };

const MEDIOS: Record<string, string> = {
  efectivo: "Efectivo",
  transferencia_bancolombia: "Transferencia Bancolombia",
  transferencia_nequi: "Transferencia Nequi",
};

/**
 * Estado de cuenta de un cliente (HU11, HU12): compras a crédito con su valor, la cuota inicial,
 * los abonos y el saldo, exportarlo a PDF o enviarlo por WhatsApp si tiene saldo pendiente.
 */
export function EstadoCuenta({ clienteId }: { clienteId: string }) {
  const [carga, setCarga] = useState<Carga>({ tipo: "cargando" });

  const cargar = useCallback(
    async (signal?: AbortSignal) => {
      setCarga({ tipo: "cargando" });
      try {
        const estado = await api.estadoDeCuenta(clienteId, { signal, cache: "no-store" });
        setCarga({ tipo: "listo", estado });
      } catch (error) {
        if (signal?.aborted) return;
        // 404: no existe; 422: el enlace no trae un identificador válido.
        if (error instanceof ApiError && (error.status === 404 || error.status === 422)) {
          setCarga({ tipo: "no_existe" });
        } else {
          setCarga({ tipo: "error" });
        }
      }
    },
    [clienteId],
  );

  useEffect(() => {
    const control = new AbortController();
    // eslint-disable-next-line react-hooks/set-state-in-effect -- carga inicial desde la API
    void cargar(control.signal);
    return () => control.abort();
  }, [cargar]);

  return (
    <>
      <Link
        href="/cartera"
        className="-ml-2 inline-flex min-h-10 items-center gap-1.5 rounded-lg px-2 text-sm text-muted-foreground transition-colors duration-150 hover:text-foreground"
      >
        <ArrowLeft className="size-4" strokeWidth={1.5} aria-hidden="true" />
        Cartera
      </Link>

      {carga.tipo === "cargando" && <EsqueletoEstadoCuenta />}

      {carga.tipo === "no_existe" && (
        <Aviso
          icono={<UserX className="size-8 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />}
          titulo="No encontramos este cliente"
          texto="Puede que el enlace esté incompleto. Búscalo de nuevo desde Cartera."
        >
          <Link href="/cartera" className={cn(claseBoton.secundario, "mt-4")}>
            Ir a Cartera
          </Link>
        </Aviso>
      )}

      {carga.tipo === "error" && (
        <div
          role="alert"
          className="mt-6 flex flex-wrap items-center justify-between gap-3 rounded-xl bg-card p-5 shadow-card"
        >
          <p className="flex items-center gap-2 text-sm">
            <CircleAlert
              className="size-5 shrink-0 text-estado-error-foreground"
              strokeWidth={1.5}
              aria-hidden="true"
            />
            No pudimos cargar el estado de cuenta.
          </p>
          <button type="button" onClick={() => void cargar()} className={claseBoton.secundario}>
            <RotateCw className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
            Reintentar
          </button>
        </div>
      )}

      {carga.tipo === "listo" && <Contenido estado={carga.estado} clienteId={clienteId} />}
    </>
  );
}

function Contenido({ estado, clienteId }: { estado: Estado; clienteId: string }) {
  const [ultimoEnvioLocal, setUltimoEnvioLocal] = useState<string | null>(null);
  const sinMovimientos = estado.situacion === "sin_movimientos";
  const sinSaldo = estado.saldo_total <= 0;
  const ultimoEnvio = ultimoEnvioLocal ?? estado.ultimo_envio ?? null;

  return (
    <>
      <div className="mt-2 flex flex-wrap items-end justify-between gap-4">
        <div className="min-w-0">
          <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
            Estado de cuenta
          </p>
          <h1 className="mt-2 text-balance break-words font-serif text-[30px] font-semibold leading-tight">
            {estado.cliente.nombre}
          </h1>
          <p className="mt-2 text-sm text-muted-foreground">
            <span className="whitespace-nowrap tabular-nums">
              {formatearTelefono(estado.cliente.telefono)}
            </span>{" "}
            · Consultado el{" "}
            <time dateTime={estado.fecha_consulta} className="whitespace-nowrap tabular-nums">
              {formatearFechaHora(estado.fecha_consulta)}
            </time>
            {ultimoEnvio ? (
              <>
                {" "}
                · Último envío el{" "}
                <time
                  dateTime={ultimoEnvio}
                  className="whitespace-nowrap font-medium tabular-nums text-foreground"
                >
                  {formatearFechaHora(ultimoEnvio)}
                </time>
              </>
            ) : (
              !sinMovimientos && <> · Sin envíos previos</>
            )}
          </p>
        </div>
        <AccionesEstadoCuenta
          clienteId={clienteId}
          sinMovimientos={sinMovimientos}
          sinSaldo={sinSaldo}
          onEnviado={setUltimoEnvioLocal}
        />
      </div>

      {estado.situacion === "sin_movimientos" ? (
        <Aviso
          icono={<ReceiptText className="size-8 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />}
          titulo="Sin movimientos"
          texto="Este cliente no tiene compras a crédito ni deudas registradas, así que no hay estado de cuenta que mostrar o exportar."
        />
      ) : (
        <>
          <section
            aria-label="Saldo pendiente"
            className="mt-6 flex flex-wrap items-center justify-between gap-3 rounded-xl bg-card p-5 shadow-card"
          >
            <div>
              <p className="text-xs font-medium text-muted-foreground">Saldo pendiente</p>
              <p className="mt-1 font-serif text-[34px] font-semibold leading-none tabular-nums">
                {formatearPesos(estado.saldo_total)}
              </p>
            </div>
            <div className="sm:text-right">
              <EstadoDeuda estado={estado.situacion} />
              <p className="mt-1.5 text-xs text-muted-foreground">
                <span className="tabular-nums">{estado.compras.length}</span>{" "}
                {estado.compras.length === 1 ? "compra a crédito" : "compras a crédito"}
              </p>
            </div>
          </section>

          {estado.situacion === "al_dia" && (
            <div className="mt-4">
              <Nota>El cliente está al día: todas sus deudas quedaron en $0 y están cerradas.</Nota>
            </div>
          )}

          <ol aria-label="Compras" className="mt-6 space-y-4">
            {estado.compras.map((compra) => (
              <Compra key={compra.deuda_id} compra={compra} />
            ))}
          </ol>
        </>
      )}
    </>
  );
}

function Compra({ compra }: { compra: CompraEstadoCuenta }) {
  return (
    <li className="rounded-xl bg-card shadow-card">
      <div className="flex flex-wrap items-center justify-between gap-2 px-4 pt-4 md:px-5">
        <h2 className="font-serif text-[19px] font-semibold">
          <span className="tabular-nums">Pedido #{compra.pedido_consecutivo}</span>
          <span className="font-sans text-sm font-normal text-muted-foreground">
            {" "}
            ·{" "}
            <time dateTime={compra.fecha_compra} className="whitespace-nowrap tabular-nums">
              {formatearFechaConAnio(compra.fecha_compra)}
            </time>
          </span>
        </h2>
        <EstadoDeuda estado={compra.estado} />
      </div>

      {/* Celular: tarjetas con todos los datos de cada producto. */}
      <ul className="mt-3 divide-y divide-border-soft border-y border-border-soft md:hidden">
        {compra.productos.map((linea) => (
          <li key={linea.producto_id} className="flex items-start justify-between gap-3 px-4 py-3 text-sm">
            <div className="min-w-0">
              <p className="break-words font-medium">{linea.nombre}</p>
              <p className="break-words text-xs text-muted-foreground">
                {[linea.marca, linea.peso].filter(Boolean).join(" · ")}
              </p>
              <p className="text-xs tabular-nums text-muted-foreground">
                {linea.cantidad} × {formatearPesos(linea.valor_unitario)}
              </p>
            </div>
            <p className="shrink-0 font-medium tabular-nums">{formatearPesos(linea.subtotal)}</p>
          </li>
        ))}
      </ul>

      {/* Escritorio: tabla. */}
      <div className="mt-3 hidden md:block">
        {/* Columnas fijas: todas las compras quedan alineadas entre sí. */}
        <table className="w-full table-fixed text-sm">
          <thead>
            <tr className="text-left text-xs text-muted-foreground">
              <th scope="col" className="px-5 py-2 font-medium">Producto</th>
              <th scope="col" className="w-24 px-3 py-2 text-right font-medium">Cantidad</th>
              <th scope="col" className="w-36 px-3 py-2 text-right font-medium">Valor unitario</th>
              <th scope="col" className="w-36 px-5 py-2 text-right font-medium">Subtotal</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border-soft border-y border-border-soft">
            {compra.productos.map((linea) => (
              <tr key={linea.producto_id}>
                <td className="px-5 py-2.5">
                  <p className="break-words font-medium">{linea.nombre}</p>
                  <p className="break-words text-xs text-muted-foreground">
                    {[linea.marca, linea.peso].filter(Boolean).join(" · ")}
                  </p>
                </td>
                <td className="px-3 py-2.5 text-right tabular-nums">{linea.cantidad}</td>
                <td className="px-3 py-2.5 text-right tabular-nums">
                  {formatearPesos(linea.valor_unitario)}
                </td>
                <td className="px-5 py-2.5 text-right tabular-nums">
                  {formatearPesos(linea.subtotal)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <dl className="space-y-1.5 px-4 py-4 text-sm md:ml-auto md:max-w-sm md:px-5">
        <Fila etiqueta="Productos" valor={formatearPesos(compra.valor_total)} />
        {compra.costo_envio > 0 && <Fila etiqueta="Envío" valor={formatearPesos(compra.costo_envio)} />}
        <Fila etiqueta="Valor de la compra" valor={formatearPesos(compra.valor_compra)} fuerte />
        {compra.cuota_inicial > 0 && (
          <Fila etiqueta="Cuota inicial pagada" valor={`−${formatearPesos(compra.cuota_inicial)}`} />
        )}
        {compra.abonos.length === 0 ? (
          <Fila etiqueta="Abonos" valor="Sin abonos" />
        ) : (
          compra.abonos.map((abono) => (
            <Fila
              key={abono.id}
              etiqueta={`Abono · ${formatearFechaConAnio(abono.fecha)} · ${MEDIOS[abono.medio] ?? abono.medio}`}
              valor={`−${formatearPesos(abono.valor)}`}
            />
          ))
        )}
        <div className="border-t border-border-soft pt-1.5">
          <Fila etiqueta="Saldo" valor={formatearPesos(compra.saldo)} fuerte />
        </div>
      </dl>
    </li>
  );
}

function Fila({ etiqueta, valor, fuerte }: { etiqueta: string; valor: string; fuerte?: boolean }) {
  return (
    <div className="flex items-baseline justify-between gap-4">
      <dt className={cn("min-w-0 break-words", fuerte ? "font-medium" : "text-muted-foreground")}>
        {etiqueta}
      </dt>
      <dd className={cn("shrink-0 tabular-nums", fuerte && "font-medium")}>{valor}</dd>
    </div>
  );
}

function AccionesEstadoCuenta({
  clienteId,
  sinMovimientos,
  sinSaldo,
  onEnviado,
}: {
  clienteId: string;
  sinMovimientos: boolean;
  sinSaldo: boolean;
  onEnviado: (fecha: string) => void;
}) {
  const [exportando, setExportando] = useState(false);
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);
  const cerrarAviso = useCallback(() => setAviso(null), []);

  async function exportar() {
    setExportando(true);
    setError(null);
    try {
      const { contenido, nombre } = await api.estadoDeCuentaPdf(clienteId);
      const url = URL.createObjectURL(contenido);
      const enlace = document.createElement("a");
      enlace.href = url;
      enlace.download = nombre;
      document.body.append(enlace);
      enlace.click();
      enlace.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      setAviso("Descargamos el estado de cuenta en PDF.");
    } catch (causa) {
      setError(
        causa instanceof ApiError && causa.status === 409
          ? causa.message
          : "No pudimos generar el PDF. Intenta de nuevo.",
      );
    } finally {
      setExportando(false);
    }
  }

  async function enviarPorWhatsApp() {
    setEnviando(true);
    setError(null);
    try {
      const envio = await api.enviarEstadoCuenta(clienteId);
      onEnviado(envio.fecha);
      setAviso("Enviamos el estado de cuenta en PDF por WhatsApp.");
    } catch (causa) {
      setError(
        causa instanceof ApiError
          ? causa.message
          : "No pudimos enviar el estado de cuenta por WhatsApp. Intenta de nuevo.",
      );
    } finally {
      setEnviando(false);
    }
  }

  return (
    <div className="flex flex-col items-start gap-2 md:items-end">
      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={() => void exportar()}
          disabled={sinMovimientos || exportando}
          aria-describedby={sinMovimientos ? "acciones-estado-motivo" : undefined}
          className={claseBoton.secundario}
        >
          {exportando ? (
            <LoaderCircle className="size-[18px] animate-spin" strokeWidth={1.5} aria-hidden="true" />
          ) : (
            <FileDown className="size-[18px]" strokeWidth={1.5} aria-hidden="true" />
          )}
          {exportando ? "Generando PDF…" : "Exportar PDF"}
        </button>

        <button
          type="button"
          onClick={() => void enviarPorWhatsApp()}
          disabled={sinSaldo || enviando}
          aria-describedby={sinSaldo ? "acciones-estado-motivo" : undefined}
          className={claseBoton.principal}
        >
          {enviando ? (
            <LoaderCircle className="size-[18px] animate-spin" strokeWidth={2} aria-hidden="true" />
          ) : (
            <Send className="size-[18px]" strokeWidth={1.75} aria-hidden="true" />
          )}
          {enviando ? "Enviando…" : "Enviar por WhatsApp"}
        </button>
      </div>

      {sinMovimientos ? (
        <p id="acciones-estado-motivo" className="text-[12.5px] text-muted-foreground">
          No hay movimientos para exportar ni enviar.
        </p>
      ) : (
        sinSaldo && (
          <p id="acciones-estado-motivo" className="text-[12.5px] text-muted-foreground">
            Al día: no tiene saldo pendiente para enviar por WhatsApp.
          </p>
        )
      )}

      {error && <Nota tono="error">{error}</Nota>}
      <Toast mensaje={aviso} onCerrar={cerrarAviso} />
    </div>
  );
}

function Aviso({
  icono,
  titulo,
  texto,
  children,
}: {
  icono: ReactNode;
  titulo: string;
  texto: string;
  children?: ReactNode;
}) {
  return (
    <div className="mt-6 flex flex-col items-center rounded-xl bg-card px-5 py-14 text-center shadow-card">
      {icono}
      <p className="mt-3 font-serif text-xl font-semibold">{titulo}</p>
      <p className="mt-1 max-w-sm text-pretty text-sm text-muted-foreground">{texto}</p>
      {children}
    </div>
  );
}

/** Forma del contenido mientras carga (docs/diseno.md, "Estados obligatorios"). */
export function EsqueletoEstadoCuenta() {
  return (
    <div aria-label="Cargando estado de cuenta" className="mt-2">
      <div className="h-3 w-28 animate-pulse rounded bg-muted" />
      <div className="mt-3 h-8 w-64 max-w-full animate-pulse rounded-lg bg-muted" />
      <div className="mt-3 h-4 w-72 max-w-full animate-pulse rounded bg-muted" />
      <div className="mt-6 h-24 animate-pulse rounded-xl bg-muted" />
      {Array.from({ length: 2 }, (_, i) => (
        <div key={i} className="mt-4 h-48 animate-pulse rounded-xl bg-muted" />
      ))}
    </div>
  );
}
