import type { Metadata } from "next";
import { Suspense } from "react";

import { LoginForm } from "@/components/login-form";
import { LogoMaga } from "@/components/logo-maga";

export const metadata: Metadata = {
  title: "Iniciar sesión · Maga Make Up",
};

export default function LoginPage() {
  return (
    <div className="mx-auto flex w-full max-w-[1240px] flex-1 flex-col px-4 py-6 sm:px-8 sm:py-8">
      <header>
        <LogoMaga />
      </header>

      <main className="flex flex-1 items-center py-10">
        <div className="grid w-full gap-10 lg:grid-cols-[1.3fr_1fr] lg:items-center">
          <div className="max-w-xl">
            <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
              Sistema de gestión
            </p>
            <h1 className="mt-3 text-balance font-serif text-[30px] font-semibold leading-tight sm:text-4xl">
              Pedidos, inventario y cartera en un solo lugar
            </h1>
            <p className="mt-4 hidden text-pretty text-muted-foreground sm:block">
              La Dueña registra los pedidos que llegan por llamada o WhatsApp y el
              Contador lleva las deudas, los abonos y los estados de cuenta de cada
              cliente.
            </p>
          </div>

          <Suspense>
            <LoginForm />
          </Suspense>
        </div>
      </main>
    </div>
  );
}
