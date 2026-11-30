-- HU10 · Generar deuda. Una deuda por pedido a crédito (docs/arquitectura.md, Modelo de datos).
-- El saldo del cliente no se guarda: es la suma de los saldos de sus deudas abiertas (RN07).

create table public.deudas (
  id uuid primary key default gen_random_uuid(),
  pedido_id uuid not null unique references public.pedidos (id),
  cliente_id uuid not null references public.clientes (id),
  valor_total bigint not null,
  cuota_inicial bigint not null default 0,
  costo_envio bigint not null default 0,
  saldo bigint not null,
  estado text not null default 'abierta',
  creada_en timestamptz not null default now(),
  cerrada_en timestamptz,
  constraint deudas_valor_total_positivo check (valor_total > 0),
  constraint deudas_cuota_inicial_no_negativa check (cuota_inicial >= 0),
  constraint deudas_costo_envio_no_negativo check (costo_envio >= 0),
  constraint deudas_saldo_no_negativo check (saldo >= 0),
  constraint deudas_saldo_maximo check (saldo <= valor_total + costo_envio - cuota_inicial),
  constraint deudas_estado_valido check (estado in ('abierta', 'cerrada'))
);

create index deudas_cliente_id_idx on public.deudas (cliente_id);
create index deudas_abiertas_idx on public.deudas (creada_en) where estado = 'abierta';

comment on table public.deudas is
  'Deudas de pedidos a crédito (HU10). saldo inicial = valor_total + costo_envio - cuota_inicial.';
comment on column public.deudas.valor_total is 'Total del pedido (productos), sin envío.';
comment on column public.deudas.cuota_inicial is 'Cuota inicial pagada (HU04); 0 si no hubo.';
comment on column public.deudas.costo_envio is
  'Envío cargado al cliente: solo si compró menos de 2 unidades (RN03); 0 si lo asume la Dueña.';

alter table public.deudas enable row level security;
