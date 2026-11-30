"use client";

import { useState } from "react";
import { ImageOff } from "lucide-react";

import { cn } from "@/lib/utils";

/** Miniatura del producto. La imagen viene de la API (bucket privado); si falla, un ícono. */
export function ImagenProducto({
  src,
  nombre,
  className,
}: {
  src: string;
  nombre: string;
  className?: string;
}) {
  const [fallo, setFallo] = useState(false);

  return (
    <span
      className={cn(
        "flex size-11 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-muted",
        className,
      )}
    >
      {fallo ? (
        <ImageOff
          className="size-[18px] text-muted-foreground"
          strokeWidth={1.5}
          aria-label={`Sin imagen de ${nombre}`}
        />
      ) : (
        // eslint-disable-next-line @next/next/no-img-element -- imagen privada servida por la API
        <img
          src={src}
          alt={nombre}
          loading="lazy"
          onError={() => setFallo(true)}
          className="size-full object-cover"
        />
      )}
    </span>
  );
}
