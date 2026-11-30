// Applies the pending SQL migrations in supabase/migrations to DATABASE_URL.
//
// It runs in Vercel's production build (`pnpm build`), before `next build`, so every
// production deploy leaves the database with the migrations of the code it ships.
// - Preview and local builds skip it: previews would apply unmerged migrations to the
//   production database. Run it by hand with `pnpm db:migrate` (needs DATABASE_URL).
// - It records what it applied in supabase_migrations.schema_migrations, the same table
//   the Supabase CLI uses, so `supabase db push` and this script see the same history.
// - Each migration runs in its own transaction. If one fails, the build fails and the
//   deploy doesn't go out with a schema it doesn't have.
// - An advisory lock keeps two builds from migrating at the same time.

import { readdir, readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

import postgres from "postgres";

const MIGRATIONS_DIR = path.join(
  path.dirname(fileURLToPath(import.meta.url)),
  "..",
  "supabase",
  "migrations",
);
const LOCK_ID = 727274; // Any constant; only this script uses it.
const FILE_PATTERN = /^(\d+)_(.+)\.sql$/;

const isManual = process.argv.includes("--manual");
const isVercel = Boolean(process.env.VERCEL);
const isProduction = process.env.VERCEL_ENV === "production";

if (isVercel && !isProduction) {
  console.log(`[migrate] ${process.env.VERCEL_ENV} build: migrations skipped.`);
  process.exit(0);
}
if (!isVercel && !isManual) {
  console.log("[migrate] Local build: migrations skipped (use pnpm db:migrate).");
  process.exit(0);
}
if (!process.env.DATABASE_URL) {
  console.error("[migrate] DATABASE_URL is missing: can't apply migrations.");
  process.exit(1);
}

// The backend accepts "postgresql+psycopg://"; this client only wants "postgresql://".
const databaseUrl = process.env.DATABASE_URL.replace(/^postgres(ql)?\+\w+:/, "postgresql:");

const sql = postgres(databaseUrl, {
  max: 1,
  prepare: false, // Works with Supabase's pooler too.
  onnotice: () => {},
});

try {
  const files = (await readdir(MIGRATIONS_DIR))
    .filter((name) => FILE_PATTERN.test(name))
    .sort();

  await sql`select pg_advisory_lock(${LOCK_ID})`;
  await sql`create schema if not exists supabase_migrations`;
  await sql`
    create table if not exists supabase_migrations.schema_migrations (
      version text primary key,
      statements text[],
      name text
    )`;

  const applied = new Set(
    (await sql`select version from supabase_migrations.schema_migrations`).map(
      (row) => row.version,
    ),
  );
  const pending = files.filter((name) => !applied.has(name.match(FILE_PATTERN)[1]));

  if (pending.length === 0) console.log("[migrate] Database up to date.");
  for (const file of pending) {
    const [, version, name] = file.match(FILE_PATTERN);
    const body = await readFile(path.join(MIGRATIONS_DIR, file), "utf8");
    await sql.begin(async (tx) => {
      await tx.unsafe(body);
      await tx`
        insert into supabase_migrations.schema_migrations (version, statements, name)
        values (${version}, ${[body]}, ${name})`;
    });
    console.log(`[migrate] Applied ${file}`);
  }
} catch (error) {
  console.error("[migrate] Failed:", error.message);
  process.exitCode = 1;
} finally {
  await sql.end({ timeout: 5 });
}
