-- SETUP · First accounts of the system: Dueña, Contador and Admin (ADR 0003).
-- They are created with a temporary password that each person must change on their first
-- login (must_change_password). Until they change it, the API only allows /api/me, the
-- password change and logout. The temporary password is in docs/arquitectura.md.

alter table public.users
  add column must_change_password boolean not null default false;

alter table public.users drop constraint users_role_valid;
alter table public.users
  add constraint users_role_valid check (role in ('admin', 'duena', 'contador'));

comment on table public.users is
  'Admin, Dueña y Contador. Las tres cuentas iniciales vienen de la migración 20261130011500; '
  'otras se crean con backend/scripts/create_user.py (no hay registro público).';

-- Only the first time: if a document already exists, it is left as it is.
insert into public.users (document, name, role, password_hash, must_change_password)
values
  ('1111111111', 'Dueña', 'duena', '$argon2id$v=19$m=65536,t=3,p=4$wADvVnWzU8T4T2B87lJhWQ$B6GpB0OE901WA9vmxZt13629aU7tLWVBIWUdT4//fng', true),
  ('2222222222', 'Contador', 'contador', '$argon2id$v=19$m=65536,t=3,p=4$wADvVnWzU8T4T2B87lJhWQ$B6GpB0OE901WA9vmxZt13629aU7tLWVBIWUdT4//fng', true),
  ('3333333333', 'Administrador', 'admin', '$argon2id$v=19$m=65536,t=3,p=4$wADvVnWzU8T4T2B87lJhWQ$B6GpB0OE901WA9vmxZt13629aU7tLWVBIWUdT4//fng', true)
on conflict (document) do nothing;
