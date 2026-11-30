import type { Metadata } from "next";

import { ChangePasswordForm } from "@/components/change-password-form";
import { LogoMaga } from "@/components/logo-maga";

export const metadata: Metadata = {
  title: "Crea tu clave · Maga Make Up",
};

export default function ChangePasswordPage() {
  return (
    <div className="mx-auto flex w-full max-w-[1240px] flex-1 flex-col px-4 py-6 sm:px-8 sm:py-8">
      <header>
        <LogoMaga />
      </header>
      <main className="flex flex-1 items-center justify-center py-10">
        <ChangePasswordForm />
      </main>
    </div>
  );
}
