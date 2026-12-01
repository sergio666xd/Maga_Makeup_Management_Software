// Creates an empty migration: supabase/migrations/<UTC timestamp>_<name>.sql
// Usage: pnpm db:new hu04_cuota_inicial

import { writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const name = process.argv[2];
if (!name || !/^[a-z0-9_]+$/.test(name)) {
  console.error("Usage: pnpm db:new <name>  (lowercase letters, digits and _)");
  process.exit(1);
}
const stamp = new Date().toISOString().replace(/\D/g, "").slice(0, 14);
const file = path.join(
  path.dirname(fileURLToPath(import.meta.url)),
  "..",
  "supabase",
  "migrations",
  `${stamp}_${name}.sql`,
);
await writeFile(file, "-- Toda tabla nueva lleva RLS activado en esta misma migración.\n", { flag: "wx" });
console.log(`Created ${path.relative(process.cwd(), file)}`);
