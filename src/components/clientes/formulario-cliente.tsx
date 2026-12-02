"use client";

import { useState, type FormEvent } from "react";
import { LoaderCircle } from "lucide-react";

import { api, ApiError, type Cliente, type ClienteNuevo } from "@/lib/api";
import { cn } from "@/lib/utils";

import { Campo, claseBoton, claseCampo, claseCampoError, Nota, propsError } from "../formulario";

type Errores = Partial<Record<keyof ClienteNuevo | "form", string>>;

// Los mensajes que cuentan son los de la API; estos solo evitan una llamada.
const MENSAJES = {
  nombre: "Escribe el nombre del cliente.",
  telefono: "El teléfono es obligatorio.",
  direccion_trabajo: "Escribe la dirección de trabajo.",
  direccion_residencia: "Escribe la dirección de residencia.",
  red: "No pudimos guardar el cliente. Revisa tu conexión e inténtalo de nuevo.",
};

/**
 * Registrar un cliente nuevo sin salir del pedido (HU01, E3 y E4). Con `cliente`, corrige sus
 * datos con las mismas validaciones (sección Clientes).
 */
export function FormularioCliente({
  telefonoInicial = "",
  cliente,
  textoCancelar = "Volver al pedido",
  onGuardado,
  onCancelar,
}: {
  telefonoInicial?: string;
  cliente?: Cliente;
  textoCancelar?: string;
  onGuardado: (cliente: Cliente) => void;
  onCancelar: () => void;
}) {
  const [datos, setDatos] = useState<ClienteNuevo>(() =>
    cliente
      ? {
          nombre: cliente.nombre,
          telefono: cliente.telefono,
          direccion_trabajo: cliente.direccion_trabajo,
          direccion_residencia: cliente.direccion_residencia,
          numero_local: cliente.numero_local ?? "",
          acepta_whatsapp: cliente.acepta_whatsapp,
        }
      : {
          nombre: "",
          telefono: telefonoInicial,
          direccion_trabajo: "",
          direccion_residencia: "",
          numero_local: "",
          acepta_whatsapp: false,
        },
  );
  const [errores, setErrores] = useState<Errores>({});
  const [guardando, setGuardando] = useState(false);

  function cambiar<K extends keyof ClienteNuevo>(campo: K, valor: ClienteNuevo[K]) {
    setDatos((anterior) => ({ ...anterior, [campo]: valor }));
  }

  async function guardar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const nuevos: Errores = {};
    if (!datos.nombre.trim()) nuevos.nombre = MENSAJES.nombre;
    if (!datos.telefono.trim()) nuevos.telefono = MENSAJES.telefono;
    if (!datos.direccion_trabajo.trim()) nuevos.direccion_trabajo = MENSAJES.direccion_trabajo;
    if (!datos.direccion_residencia.trim())
      nuevos.direccion_residencia = MENSAJES.direccion_residencia;
    setErrores(nuevos);
    if (Object.keys(nuevos).length > 0) return;

    setGuardando(true);
    try {
      const limpios = { ...datos, numero_local: datos.numero_local || null };
      onGuardado(
        await (cliente
          ? api.actualizarCliente(cliente.id, limpios)
          : api.registrarCliente(limpios)),
      );
    } catch (error) {
      if (error instanceof ApiError && error.status === 422) setErrores(error.fields);
      else if (error instanceof ApiError && error.status === 409)
        setErrores({ telefono: error.message });
      else setErrores({ form: MENSAJES.red });
      setGuardando(false);
    }
  }

  const texto = (campo: "nombre" | "direccion_trabajo" | "direccion_residencia") => ({
    ...propsError(`cliente-${campo}`, errores[campo]),
    value: datos[campo],
    onChange: (e: React.ChangeEvent<HTMLInputElement>) => cambiar(campo, e.target.value),
    className: cn(claseCampo, errores[campo] && claseCampoError),
  });

  return (
    <form noValidate onSubmit={guardar} className="space-y-4">
      {errores.form && <Nota tono="error">{errores.form}</Nota>}

      <Campo id="cliente-nombre" etiqueta="Nombre" obligatorio error={errores.nombre}>
        <input {...texto("nombre")} autoComplete="off" />
      </Campo>

      <Campo
        id="cliente-telefono"
        etiqueta="Teléfono"
        obligatorio
        error={errores.telefono}
        ayuda="Celular de 10 dígitos. Es el identificador del cliente."
      >
        <input
          {...propsError("cliente-telefono", errores.telefono)}
          type="tel"
          inputMode="tel"
          value={datos.telefono}
          onChange={(e) => cambiar("telefono", e.target.value)}
          className={cn(claseCampo, "tabular-nums", errores.telefono && claseCampoError)}
        />
      </Campo>

      <Campo
        id="cliente-direccion_trabajo"
        etiqueta="Dirección de trabajo"
        obligatorio
        error={errores.direccion_trabajo}
        ayuda="Con el centro comercial, por ejemplo: CC Monterrey, piso 2."
      >
        <input {...texto("direccion_trabajo")} />
      </Campo>

      <Campo
        id="cliente-numero_local"
        etiqueta="Número de local"
        error={errores.numero_local ?? undefined}
      >
        <input
          {...propsError("cliente-numero_local", errores.numero_local)}
          value={datos.numero_local ?? ""}
          onChange={(e) => cambiar("numero_local", e.target.value)}
          className={cn(claseCampo, "sm:max-w-40")}
        />
      </Campo>

      <Campo
        id="cliente-direccion_residencia"
        etiqueta="Dirección de residencia"
        obligatorio
        error={errores.direccion_residencia}
      >
        <input {...texto("direccion_residencia")} />
      </Campo>

      <label className="flex cursor-pointer items-start gap-3 rounded-lg border border-border px-3 py-3 text-sm">
        <input
          type="checkbox"
          checked={datos.acepta_whatsapp}
          onChange={(e) => cambiar("acepta_whatsapp", e.target.checked)}
          className="mt-0.5 size-4 accent-primary"
        />
        <span>
          Acepta recibir su estado de cuenta y avisos por WhatsApp
          <span className="block text-[12.5px] text-muted-foreground">
            Pregúntale antes de marcarlo.
          </span>
        </span>
      </label>

      <div className="flex flex-col-reverse gap-2 pt-2 sm:flex-row sm:justify-end">
        <button type="button" onClick={onCancelar} className={claseBoton.secundario}>
          {textoCancelar}
        </button>
        <button type="submit" disabled={guardando} className={claseBoton.principal}>
          {guardando && (
            <LoaderCircle className="size-[18px] animate-spin" strokeWidth={2} aria-hidden="true" />
          )}
          {guardando ? "Guardando…" : cliente ? "Guardar cambios" : "Guardar cliente"}
        </button>
      </div>
    </form>
  );
}
