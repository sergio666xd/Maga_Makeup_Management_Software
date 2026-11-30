-- SETUP · Users of the system (Dueña and Contador).
-- Own login in the backend with document number and password (ADR 0003).
-- Passwords are stored only as Argon2id hashes, never in plain text.

create table public.users (
  id uuid primary key default gen_random_uuid(),
  document text not null unique,
  name text not null,
  role text not null,
  password_hash text not null,
  is_active boolean not null default true,
  failed_attempts integer not null default 0,
  locked_until timestamptz,
  created_at timestamptz not null default now(),
  constraint users_document_format check (document ~ '^[0-9]{5,12}$'),
  constraint users_role_valid check (role in ('duena', 'contador')),
  constraint users_failed_attempts_non_negative check (failed_attempts >= 0)
);

comment on table public.users is
  'Dueña y Contador. Se crean con backend/scripts/create_user.py (no hay registro público).';

-- RLS on and no policies: nobody reads this table with Supabase's public keys.
-- The backend connects with its own connection (DATABASE_URL).
alter table public.users enable row level security;
