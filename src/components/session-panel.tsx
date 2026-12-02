"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { useRouter } from "next/navigation";
import { CircleAlert, LogOut } from "lucide-react";

import {
  api,
  ApiError,
  CHANGE_PASSWORD_PATH,
  ROLE_LABEL,
  type CurrentUser,
} from "@/lib/api";

import { LogoMaga } from "./logo-maga";
import { MenuPanel } from "./menu-panel";

type SessionState =
  | { kind: "loading" }
  | { kind: "ok"; user: CurrentUser }
  | { kind: "error"; message: string };

const CurrentUserContext = createContext<CurrentUser | null>(null);

/** Logged-in user; null while it loads. Only inside the panel. */
export function useCurrentUser(): CurrentUser | null {
  return useContext(CurrentUserContext);
}

/** Loads the user from the API and draws the panel's top bar. */
export function SessionPanel({ children }: { children: ReactNode }) {
  const router = useRouter();
  const [state, setState] = useState<SessionState>({ kind: "loading" });

  const logout = useCallback(async () => {
    try {
      await api.logout();
    } catch {
      // Leave the panel even if the network fails; the cookie expires on its own.
    }
    router.replace("/login");
    router.refresh();
  }, [router]);

  useEffect(() => {
    const controller = new AbortController();
    api
      .me({ signal: controller.signal })
      .then((user) => {
        if (user.must_change_password) {
          router.replace(CHANGE_PASSWORD_PATH);
          return;
        }
        setState({ kind: "ok", user });
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) return;
        if (error instanceof ApiError && error.status === 401) {
          void logout();
          return;
        }
        setState({
          kind: "error",
          message:
            "No pudimos cargar tu perfil. Revisa tu conexión e inténtalo de nuevo.",
        });
      });
    return () => controller.abort();
  }, [logout, router]);

  return (
    <div className="mx-auto flex w-full max-w-[1240px] flex-1 flex-col px-4 py-6 sm:px-8 sm:py-8">
      <header className="flex items-center justify-between gap-4">
        <LogoMaga />
        <div className="flex items-center gap-3">
          {state.kind === "loading" && (
            <div className="hidden h-9 w-32 animate-pulse rounded-lg bg-muted sm:block" />
          )}
          {state.kind === "ok" && (
            <div className="hidden text-right leading-tight sm:block">
              <p className="text-sm font-medium">{state.user.name}</p>
              <p className="text-xs text-muted-foreground">
                {ROLE_LABEL[state.user.role]}
              </p>
            </div>
          )}
          <button
            type="button"
            onClick={() => void logout()}
            aria-label="Cerrar sesión"
            className="inline-flex h-11 min-w-11 shrink-0 items-center justify-center gap-2 whitespace-nowrap rounded-lg border border-border bg-card px-3 text-sm font-medium transition-[background-color,transform] duration-150 hover:bg-muted active:scale-[0.96] sm:h-10"
          >
            <LogOut
              className="size-[18px]"
              strokeWidth={1.5}
              aria-hidden="true"
            />
            <span className="hidden sm:inline">Cerrar sesión</span>
          </button>
        </div>
      </header>

      <MenuPanel />

      <main className="flex-1 pb-[calc(6rem+env(safe-area-inset-bottom))] pt-6 md:py-8">
        {state.kind === "error" ? (
          <div
            role="alert"
            className="flex max-w-xl items-start gap-3 rounded-xl bg-card p-5 shadow-card"
          >
            <CircleAlert
              className="mt-0.5 size-5 shrink-0 text-estado-error-foreground"
              strokeWidth={1.5}
              aria-hidden="true"
            />
            <p className="text-pretty text-sm">{state.message}</p>
          </div>
        ) : (
          // Children always render (with a skeleton while the user loads) so navigation
          // between panel sections stays instant.
          <CurrentUserContext.Provider
            value={state.kind === "ok" ? state.user : null}
          >
            {children}
          </CurrentUserContext.Provider>
        )}
      </main>
    </div>
  );
}
