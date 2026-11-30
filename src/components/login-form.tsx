"use client";

import { useState, type FormEvent } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { CircleAlert, Eye, EyeOff, LoaderCircle } from "lucide-react";

import { api, ApiError, CHANGE_PASSWORD_PATH } from "@/lib/api";
import { cn } from "@/lib/utils";

type Errors = { document?: string; password?: string; form?: string };

// Validation and credential messages come from the API; these are fallbacks.
const MESSAGES = {
  document: "Escribe tu número de documento, solo números.",
  password: "Escribe tu clave.",
  network: "No pudimos conectar. Revisa tu conexión e inténtalo de nuevo.",
};

/** Only internal paths are allowed as the post-login destination. */
function safeNext(next: string | null): string {
  // Only paths inside the app: "//host" and "/\\host" would leave the site.
  return next &&
    next.startsWith("/") &&
    !next.startsWith("//") &&
    !next.includes("\\")
    ? next
    : "/";
}

export function LoginForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [document, setDocument] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [errors, setErrors] = useState<Errors>({});

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    // Quick check before calling the API; the backend's validation is the one that counts.
    const next: Errors = {};
    if (!document.trim()) next.document = MESSAGES.document;
    if (!password) next.password = MESSAGES.password;
    setErrors(next);
    if (next.document || next.password) return;

    setSubmitting(true);
    try {
      const user = await api.login(document, password);
      router.replace(
        user.must_change_password
          ? CHANGE_PASSWORD_PATH
          : safeNext(searchParams.get("next")),
      );
      router.refresh();
    } catch (error) {
      if (error instanceof ApiError && error.status === 422) {
        setErrors({
          document: error.fields.document,
          password: error.fields.password,
        });
      } else if (
        error instanceof ApiError &&
        (error.status === 401 || error.status === 429)
      ) {
        setErrors({ form: error.message });
      } else {
        setErrors({ form: MESSAGES.network });
      }
      setSubmitting(false);
    }
  }

  return (
    <section
      aria-labelledby="login-title"
      className="w-full rounded-xl bg-card p-5 shadow-card sm:p-7 lg:max-w-md lg:justify-self-end"
    >
      <h2 id="login-title" className="font-serif text-[22px] font-semibold">
        Iniciar sesión
      </h2>
      <p className="mt-1 text-sm text-muted-foreground">
        Entra con tu número de documento y tu clave.
      </p>

      <form noValidate onSubmit={handleSubmit} className="mt-6 space-y-5">
        {errors.form && (
          <p
            role="alert"
            className="flex items-start gap-2 rounded-lg bg-estado-error px-3 py-2.5 text-sm text-estado-error-foreground"
          >
            <CircleAlert
              className="mt-0.5 size-4 shrink-0"
              strokeWidth={2}
              aria-hidden="true"
            />
            {errors.form}
          </p>
        )}

        <div>
          <label htmlFor="document" className="text-[12.5px] font-medium">
            Número de documento
          </label>
          <input
            id="document"
            name="document"
            inputMode="numeric"
            autoComplete="username"
            value={document}
            onChange={(e) => setDocument(e.target.value)}
            aria-invalid={Boolean(errors.document)}
            aria-describedby={errors.document ? "document-error" : undefined}
            className={cn(inputClass, errors.document && inputErrorClass)}
          />
          {errors.document && (
            <p id="document-error" className={errorTextClass}>
              {errors.document}
            </p>
          )}
        </div>

        <div>
          <label htmlFor="password" className="text-[12.5px] font-medium">
            Clave
          </label>
          <div className="relative">
            <input
              id="password"
              name="password"
              type={showPassword ? "text" : "password"}
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              aria-invalid={Boolean(errors.password)}
              aria-describedby={errors.password ? "password-error" : undefined}
              className={cn(
                inputClass,
                "pr-12",
                errors.password && inputErrorClass,
              )}
            />
            <button
              type="button"
              onClick={() => setShowPassword((v) => !v)}
              aria-label={showPassword ? "Ocultar clave" : "Mostrar clave"}
              aria-pressed={showPassword}
              className="absolute right-1 top-1.5 inline-flex size-10 items-center justify-center rounded-md text-muted-foreground transition-colors duration-150 hover:text-foreground"
            >
              {showPassword ? (
                <EyeOff
                  className="size-[18px]"
                  strokeWidth={1.5}
                  aria-hidden="true"
                />
              ) : (
                <Eye
                  className="size-[18px]"
                  strokeWidth={1.5}
                  aria-hidden="true"
                />
              )}
            </button>
          </div>
          {errors.password && (
            <p id="password-error" className={errorTextClass}>
              {errors.password}
            </p>
          )}
        </div>

        <button
          type="submit"
          disabled={submitting}
          className="inline-flex h-11 w-full items-center justify-center gap-2 rounded-lg bg-primary px-4 text-sm font-medium text-primary-foreground transition-[background-color,transform] duration-150 hover:bg-primary-hover active:scale-[0.96] disabled:pointer-events-none disabled:opacity-70"
        >
          {submitting && (
            <LoaderCircle
              className="size-[18px] animate-spin"
              strokeWidth={2}
              aria-hidden="true"
            />
          )}
          {submitting ? "Entrando…" : "Iniciar sesión"}
        </button>

        <p className="text-pretty text-xs text-muted-foreground">
          Si olvidaste tu clave, pide que te la restablezcan desde la
          administración del sistema.
        </p>
      </form>
    </section>
  );
}

const inputClass =
  "mt-1.5 block h-[42px] w-full rounded-lg border border-input bg-card px-3 text-sm tabular-nums transition-colors duration-150 focus-visible:border-ring";
const inputErrorClass = "border-destructive";
const errorTextClass = "mt-1.5 text-[12.5px] text-estado-error-foreground";
