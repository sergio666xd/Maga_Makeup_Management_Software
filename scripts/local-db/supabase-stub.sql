-- Solo para el Postgres local (compose.yaml). En Supabase estos objetos ya existen.
-- Algunas migraciones tocan esquemas propios de Supabase (por ejemplo, crean el bucket
-- "productos" en storage.buckets). Aquí se crea lo mínimo para que corran igual.
-- Si una migración nueva usa otro objeto de Supabase, agrégalo aquí.
create schema if not exists storage;

create table if not exists storage.buckets (
  id text primary key,
  name text not null,
  public boolean default false,
  file_size_limit bigint,
  allowed_mime_types text[]
);
