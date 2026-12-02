"use client";

import { ROLE_LABEL, type Role } from "@/lib/api";

import { useCurrentUser } from "./session-panel";

/** Qué prioriza el Inicio de cada rol (docs/diseno.md, "Paneles por rol"). */
const ENFOQUE: Record<Role, string> = {
  duena: "Esto es lo que espera por ti hoy en pedidos e inventario.",
  contador: "Así va la cartera: lo que hay por cobrar y las deudas que piden seguimiento.",
  admin: "Primero el estado del sistema; debajo, la cartera como la ve el Contador.",
};

export function Welcome() {
  const user = useCurrentUser();

  if (!user) {
    return (
      <div className="space-y-3" aria-label="Cargando tu perfil">
        <div className="h-4 w-28 animate-pulse rounded bg-muted" />
        <div className="h-9 w-72 animate-pulse rounded bg-muted" />
        <div className="h-4 w-96 max-w-full animate-pulse rounded bg-muted" />
      </div>
    );
  }

  const firstName = user.name.split(" ")[0];

  return (
    <div className="max-w-xl">
      <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
        Inicio · {ROLE_LABEL[user.role]}
      </p>
      <h1 className="mt-3 text-balance font-serif text-[30px] font-semibold leading-tight">
        Hola, {firstName}
      </h1>
      <p className="mt-4 text-pretty text-muted-foreground">
        {ENFOQUE[user.role]}
      </p>
    </div>
  );
}
