"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { CircleAlert, LoaderCircle } from "lucide-react";

import { api, ApiError } from "@/lib/api";

import { PasswordField } from "./password-field";

type Errors = {
  current_password?: string;
  new_password?: string;
  repeat?: string;
  form?: string;
};

// The rules are checked by the API; these messages only cover empty fields and the repeat.
const MESSAGES = {
  current: "Escribe tu clave actual.",
  new: "Escribe tu clave nueva.",
  repeat: "Las claves no coinciden.",
  network: "No pudimos conectar. Revisa tu conexión e inténtalo de nuevo.",
};

export function ChangePasswordForm() {
  const router = useRouter();
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [repeat, setRepeat] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [errors, setErrors] = useState<Errors>({});

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const found: Errors = {};
    if (!current) found.current_password = MESSAGES.current;
    if (!next) found.new_password = MESSAGES.new;
    else if (repeat !== next) found.repeat = MESSAGES.repeat;
    setErrors(found);
    if (Object.keys(found).length > 0) return;

    setSubmitting(true);
    try {
      await api.changePassword(current, next);
      router.replace("/");
      router.refresh();
    } catch (error) {
      if (error instanceof ApiError && error.status === 422) {
        setErrors({
          current_password: error.fields.current_password,
          new_password: error.fields.new_password,
        });
      } else if (error instanceof ApiError && error.status === 401) {
        router.replace("/login");
        return;
      } else {
        setErrors({ form: MESSAGES.network });
      }
      setSubmitting(false);
    }
  }

  return (
    <section
      aria-labelledby="change-password-title"
      className="w-full max-w-md rounded-xl bg-card p-5 shadow-card sm:p-7"
    >
      <h1
        id="change-password-title"
        className="font-serif text-[22px] font-semibold"
      >
        Crea tu clave
      </h1>
      <p className="mt-1 text-pretty text-sm text-muted-foreground">
        Entraste con una clave temporal. Elige una clave nueva para empezar a
        usar el sistema.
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

        <PasswordField
          id="current_password"
          label="Clave temporal"
          value={current}
          onChange={setCurrent}
          autoComplete="current-password"
          error={errors.current_password}
        />
        <PasswordField
          id="new_password"
          label="Clave nueva"
          value={next}
          onChange={setNext}
          autoComplete="new-password"
          error={errors.new_password}
          hint="Mínimo 8 caracteres."
        />
        <PasswordField
          id="repeat_password"
          label="Repite la clave nueva"
          value={repeat}
          onChange={setRepeat}
          autoComplete="new-password"
          error={errors.repeat}
        />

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
          {submitting ? "Guardando…" : "Guardar y continuar"}
        </button>
      </form>
    </section>
  );
}
