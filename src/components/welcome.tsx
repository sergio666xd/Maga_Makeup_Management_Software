"use client";

import { ROLE_LABEL } from "@/lib/api";

import { useCurrentUser } from "./session-panel";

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
        Aquí vas a encontrar los pedidos, el inventario y la cartera a medida que cada parte
        del sistema esté lista.
      </p>
    </div>
  );
}
