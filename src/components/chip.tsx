import type { ReactNode } from "react";

import { cn } from "@/lib/utils";

/** Chip de filtro arriba de una lista (docs/diseno.md, "Tablas y listas"). El activo es ciruela. */
export function Chip({
  activo,
  onClick,
  children,
}: {
  activo: boolean;
  onClick: () => void;
  children: ReactNode;
}) {
  return (
    <button
      type="button"
      aria-pressed={activo}
      onClick={onClick}
      className={cn(
        "inline-flex h-9 items-center gap-1.5 rounded-full px-3 text-[13px] font-medium transition-colors duration-150",
        activo ? "bg-secondary text-secondary-foreground" : "bg-muted text-foreground hover:bg-border-soft",
      )}
    >
      {children}
    </button>
  );
}
