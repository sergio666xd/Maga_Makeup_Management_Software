/** Formatos de la interfaz (docs/diseno.md, sección 7). Úsalos siempre: nada de formatos a mano. */

const pesos = new Intl.NumberFormat("es-CO", {
  style: "currency",
  currency: "COP",
  maximumFractionDigits: 0,
});

const ZONA = "America/Bogota";

const fechaCorta = new Intl.DateTimeFormat("es-CO", {
  day: "numeric",
  month: "short",
  timeZone: ZONA,
});

const hora = new Intl.DateTimeFormat("es-CO", {
  hour: "numeric",
  minute: "2-digit",
  hour12: true,
  timeZone: ZONA,
});

const fechaLarga = new Intl.DateTimeFormat("es-CO", {
  weekday: "long",
  day: "numeric",
  month: "long",
  timeZone: ZONA,
});

/** $ 25.000 (pesos enteros, sin decimales). */
export function formatearPesos(valor: number): string {
  return pesos.format(valor);
}

/** "27 nov" para tablas. */
export function formatearFechaCorta(fecha: string | Date): string {
  const partes = fechaCorta.formatToParts(new Date(fecha));
  const dia = partes.find((p) => p.type === "day")?.value ?? "";
  const mes = (partes.find((p) => p.type === "month")?.value ?? "").replace(".", "");
  return `${dia} ${mes}`;
}

/** "24 nov 2026" para documentos que abarcan varios meses (p. ej. el estado de cuenta). */
export function formatearFechaConAnio(fecha: string | Date): string {
  const anio = new Intl.DateTimeFormat("es-CO", { year: "numeric", timeZone: ZONA }).format(
    new Date(fecha),
  );
  return `${formatearFechaCorta(fecha)} ${anio}`;
}

/** "29 nov, 9:45 p. m." para tablas que necesitan la hora (p. ej. registro del pedido). */
export function formatearFechaHora(fecha: string | Date): string {
  const partes = hora.formatToParts(new Date(fecha));
  const valor = (tipo: Intl.DateTimeFormatPartTypes) =>
    partes.find((p) => p.type === tipo)?.value ?? "";
  const periodo = valor("dayPeriod").replace(/\s+/g, " ");
  return `${formatearFechaCorta(fecha)}, ${valor("hour")}:${valor("minute")} ${periodo}`.trim();
}

/** "Sábado 28 de noviembre" para encabezados. */
export function formatearFechaLarga(fecha: string | Date): string {
  const texto = fechaLarga.format(new Date(fecha)).replace(",", "");
  return texto.charAt(0).toUpperCase() + texto.slice(1);
}

/** 300 555 0112 (grupos 3-3-4). Si no son 10 dígitos, lo deja como está. */
export function formatearTelefono(telefono: string): string {
  const digitos = telefono.replace(/\D/g, "");
  if (digitos.length !== 10) return telefono;
  return `${digitos.slice(0, 3)} ${digitos.slice(3, 6)} ${digitos.slice(6)}`;
}

/** Solo los dígitos de lo que se escribe en un campo de monto ("50.000" → 50000). */
export function leerMonto(texto: string): number | null {
  const digitos = texto.replace(/\D/g, "");
  return digitos ? Number(digitos) : null;
}

/** Separador de miles mientras se escribe en un campo de monto (50000 → "50.000"). */
export function mostrarMonto(valor: number | null): string {
  return valor === null ? "" : new Intl.NumberFormat("es-CO").format(valor);
}
