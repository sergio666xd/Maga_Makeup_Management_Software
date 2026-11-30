import { cn } from "@/lib/utils";

/** Outline lotus flower from the logo de Maga Make Up (docs/diseno.md, sección 12). */
export function LotusFlower({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 64 64"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.75}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className={cn("text-chart-1", className)}
    >
      <path d="M32 12C38 22 38 34 32 44C26 34 26 22 32 12Z" />
      <path d="M32 44C24 40 18 32 18 22C26 26 31 34 32 44Z" />
      <path d="M32 44C40 40 46 32 46 22C38 26 33 34 32 44Z" />
      <path d="M32 46C22 46 12 40 8 30C18 30 27 36 32 46Z" />
      <path d="M32 46C42 46 52 40 56 30C46 30 37 36 32 46Z" />
      <path d="M14 51C24 55 40 55 50 51" />
    </svg>
  );
}

/** Full logo: flower + "Maga Make Up" in Lora on top + "CUIDADO PERSONAL" in spaced Poppins below. */
export function LogoMaga({ className }: { className?: string }) {
  return (
    <div className={cn("flex items-center gap-3", className)}>
      <LotusFlower className="size-11 shrink-0" />
      <div className="leading-none">
        <p className="whitespace-nowrap font-serif text-2xl font-semibold">Maga Make Up</p>
        <p className="mt-1 whitespace-nowrap text-[10px] font-medium tracking-[0.28em] text-muted-foreground">
          CUIDADO PERSONAL
        </p>
      </div>
    </div>
  );
}
