import { ApiStatus } from "@/components/api-status";
import { Welcome } from "@/components/welcome";

export default function HomePage() {
  return (
    <div className="grid gap-8 lg:grid-cols-[1.4fr_1fr] lg:items-start">
      <Welcome />
      <ApiStatus />
    </div>
  );
}
