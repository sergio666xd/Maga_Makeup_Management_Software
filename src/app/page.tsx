import { EstadoApi } from "@/components/estado-api";
import { LogoMaga } from "@/components/logo-maga";

export default function Inicio() {
  return (
    <div className="mx-auto flex w-full max-w-[1240px] flex-1 flex-col px-4 py-6 sm:px-8 sm:py-8">
      <header>
        <LogoMaga />
      </header>

      <main className="flex flex-1 items-center py-12">
        <div className="grid w-full gap-10 lg:grid-cols-[1.4fr_1fr] lg:items-center">
          <div className="max-w-xl">
            <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
              Sistema de gestión
            </p>
            <h1 className="mt-3 text-balance font-serif text-[30px] font-semibold leading-tight sm:text-4xl">
              Pedidos, inventario y cartera en un solo lugar
            </h1>
            <p className="mt-4 text-pretty text-muted-foreground">
              La Dueña registra los pedidos que llegan por llamada o WhatsApp y el
              Contador lleva las deudas, los abonos y los estados de cuenta de cada
              cliente.
            </p>
            <p className="mt-6 rounded-lg bg-accent px-4 py-3 text-sm text-pretty">
              Estamos construyendo el sistema. El inicio de sesión para la Dueña y el
              Contador llega en las próximas entregas.
            </p>
          </div>

          <EstadoApi />
        </div>
      </main>

      <footer className="border-t border-border-soft pt-4 text-xs text-muted-foreground">
        Equipo 2.6 · Ingeniería de Software, UNAL Medellín
      </footer>
    </div>
  );
}
