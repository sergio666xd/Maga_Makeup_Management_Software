/**
 * API client (FastAPI under /api). The frontend never queries business tables directly:
 * everything goes through here. The session travels on its own in the httpOnly cookie the
 * backend sets on login (ADR 0003); the frontend never sees the token.
 */

export type Health = {
  status: "ok";
  service: string;
  version: string;
};

export type Role = "admin" | "duena" | "contador";

export type CurrentUser = {
  document: string;
  name: string;
  role: Role;
  /** Logged in with the temporary password: must change it before using the system. */
  must_change_password: boolean;
};

/** How each role is written in the interface (docs/diseno.md). */
export const ROLE_LABEL: Record<Role, string> = {
  admin: "Administrador",
  duena: "Dueña",
  contador: "Contador",
};

/** Where someone with a temporary password is sent (src/app/change-password). */
export const CHANGE_PASSWORD_PATH = "/change-password";

type ValidationError = { loc: (string | number)[]; msg: string };

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
    /** 422 errors by field, e.g. { document: "Escribe tu número de documento..." }. */
    public readonly fields: Record<string, string> = {},
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/api${path}`, {
    credentials: "same-origin",
    ...init,
    headers: { Accept: "application/json", ...init?.headers },
  });
  if (!response.ok) {
    let message = `La API respondió ${response.status}`;
    const fields: Record<string, string> = {};
    try {
      const body = (await response.json()) as {
        detail?: string | ValidationError[];
      };
      if (typeof body.detail === "string") message = body.detail;
      if (Array.isArray(body.detail)) {
        for (const error of body.detail)
          fields[String(error.loc.at(-1))] = error.msg;
      }
    } catch {
      // Not JSON: keep the generic message.
    }
    throw new ApiError(response.status, message, fields);
  }
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

export const api = {
  health: (init?: RequestInit) => request<Health>("/health", init),
  me: (init?: RequestInit) => request<CurrentUser>("/me", init),
  login: (document: string, password: string) =>
    request<CurrentUser>("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ document, password }),
    }),
  changePassword: (currentPassword: string, newPassword: string) =>
    request<CurrentUser>("/auth/password", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        current_password: currentPassword,
        new_password: newPassword,
      }),
    }),
  logout: () => request<void>("/auth/logout", { method: "POST" }),
};
