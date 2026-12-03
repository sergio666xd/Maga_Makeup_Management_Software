"use client";

import { useEffect, useRef, type ReactNode } from "react";
import { X } from "lucide-react";

import { claseBoton } from "./formulario";

/**
 * Panel lateral derecho de 480 px para formularios largos (docs/diseno.md, sección 5).
 * Usa <dialog> nativo: foco atrapado, cierre con Esc y role="dialog" sin dependencias.
 */
export function PanelLateral({
  abierto,
  titulo,
  sobretitulo,
  onCerrar,
  pie,
  children,
}: {
  abierto: boolean;
  titulo: string;
  sobretitulo?: string;
  onCerrar: () => void;
  pie?: ReactNode;
  children: ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialogo = ref.current;
    if (!dialogo) return;
    if (!abierto) {
      if (dialogo.open) dialogo.close();
      return;
    }
    if (!dialogo.open) dialogo.showModal();
    // Al navegar desde el panel (p. ej. "Ver estado de cuenta"), Next conserva la página anterior
    // oculta en vez de desmontarla y solo corre esta limpieza. Si el <dialog> modal siguiera
    // abierto, dejaría inerte toda la página nueva y ningún botón respondería (issue #30).
    return () => {
      if (dialogo.open) dialogo.close();
    };
  }, [abierto]);

  return (
    <dialog
      ref={ref}
      aria-labelledby="panel-titulo"
      onClose={() => {
        // El evento llega después de close(); si el panel ya se volvió a abrir (React monta,
        // limpia y vuelve a montar efectos en desarrollo), no se cierra por un aviso viejo.
        if (!ref.current?.open) onCerrar();
      }}
      onCancel={(evento) => {
        evento.preventDefault();
        onCerrar();
      }}
      className="panel-lateral m-0 ml-auto h-dvh max-h-dvh w-full max-w-[480px] bg-card p-0 text-foreground shadow-card"
    >
      {abierto && (
        <div className="flex h-full flex-col">
          <header className="flex items-start justify-between gap-4 border-b border-border-soft px-5 py-4">
            <div>
              {sobretitulo && (
                <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                  {sobretitulo}
                </p>
              )}
              <h2 id="panel-titulo" className="mt-1 font-serif text-[22px] font-semibold">
                {titulo}
              </h2>
            </div>
            <button
              type="button"
              onClick={onCerrar}
              aria-label="Cerrar"
              className={claseBoton.fantasma}
            >
              <X className="size-5" strokeWidth={1.5} aria-hidden="true" />
            </button>
          </header>
          <div className="flex-1 overflow-y-auto px-5 py-5">{children}</div>
          {pie && (
            <footer className="border-t border-border-soft bg-card px-5 py-4">{pie}</footer>
          )}
        </div>
      )}
    </dialog>
  );
}
