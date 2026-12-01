// Rebuilds the LOCAL database: drops everything, applies supabase/migrations and seed.sql.
// It refuses any DATABASE_URL that isn't on this machine, so it can't touch the cloud.
// Usage: pnpm db:reset (reads DATABASE_URL from .env.local).

import { spawnSync } from "node:child_process";
import { readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

import postgres from "postgres";

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const LOCAL_HOSTS = new Set(["127.0.0.1", "localhost", "::1", "[::1]"]);

if (!process.env.DATABASE_URL) {
  console.error("[db:reset] DATABASE_URL is missing (copy .env.example to .env.local).");
  process.exit(1);
}
const databaseUrl = process.env.DATABASE_URL.replace(/^postgres(ql)?\+\w+:/, "postgresql:");
const host = new URL(databaseUrl).hostname;
if (!LOCAL_HOSTS.has(host)) {
  console.error(`[db:reset] Refusing to reset ${host}: only a local database can be reset.`);
  process.exit(1);
}

const sql = postgres(databaseUrl, { max: 1, onnotice: () => {} });
try {
  await sql.unsafe(`
    drop schema if exists public cascade;
    drop schema if exists storage cascade;
    drop schema if exists supabase_migrations cascade;
    create schema public;
  `);
  await sql.unsafe(await readFile(path.join(ROOT, "scripts/local-db/supabase-stub.sql"), "utf8"));
} finally {
  await sql.end({ timeout: 5 });
}
console.log("[db:reset] Local database emptied.");

const migrate = spawnSync(process.execPath, [path.join(ROOT, "scripts/migrate.mjs"), "--manual"], {
  stdio: "inherit",
});
if (migrate.status !== 0) process.exit(migrate.status ?? 1);

const seed = postgres(databaseUrl, { max: 1, onnotice: () => {} });
try {
  await seed.unsafe(await readFile(path.join(ROOT, "supabase/seed.sql"), "utf8"));
  console.log("[db:reset] Applied supabase/seed.sql");
} finally {
  await seed.end({ timeout: 5 });
}
