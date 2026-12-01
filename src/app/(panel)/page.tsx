import { ApiStatus } from "@/components/api-status";
import { DemoSprint1 } from "@/components/demo-sprint1";
import { Welcome } from "@/components/welcome";

export default function HomePage() {
  return (
    <div className="space-y-8">
      <div className="grid gap-8 lg:grid-cols-[1.4fr_1fr] lg:items-start">
        <Welcome />
        <ApiStatus />
      </div>
      <DemoSprint1 />
    </div>
  );
}
