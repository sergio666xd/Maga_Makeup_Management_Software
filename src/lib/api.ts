/**
 * Cliente de la API (FastAPI bajo /api). El frontend no consulta tablas de negocio
 * con supabase-js: todo pasa por aquí. Cuando llegue el login, este módulo
 * agregará `Authorization: Bearer <access_token>` a cada llamada.
 */

export type Salud = {
  estado: "ok";
  servicio: string;
  version: string;
};

export class ErrorApi extends Error {
  constructor(
    public readonly status: number,
    message: string,
  ) {
    super(message);
    this.name = "ErrorApi";
  }
}

async function pedir<T>(ruta: string, init?: RequestInit): Promise<T> {
  const respuesta = await fetch(`/api${ruta}`, {
    ...init,
    headers: { Accept: "application/json", ...init?.headers },
  });
  if (!respuesta.ok) {
    throw new ErrorApi(respuesta.status, `La API respondió ${respuesta.status}`);
  }
  return (await respuesta.json()) as T;
}

export const api = {
  salud: (init?: RequestInit) => pedir<Salud>("/salud", init),
};
