-- HU12 · Enviar estado de cuenta por WhatsApp (RN06, RN07).
-- Registra cada envío de estado de cuenta realizado a un cliente con saldo pendiente.
-- RLS activado y sin políticas: solo el backend entra con su propia conexión.

create table public.envios_estado_cuenta (
  id uuid primary key default gen_random_uuid(),
  cliente_id uuid not null references public.clientes (id) on delete cascade,
  fecha timestamptz not null default now(),
  saldo_enviado bigint not null,
  whatsapp_message_id text,
  estado_entrega text not null default 'sent',
  constraint envios_estado_cuenta_saldo_positivo check (saldo_enviado > 0),
  constraint envios_estado_cuenta_estado_valido check (
    estado_entrega in ('sent', 'delivered', 'read', 'failed')
  )
);

create index envios_estado_cuenta_cliente_fecha_idx
  on public.envios_estado_cuenta (cliente_id, fecha desc);

comment on table public.envios_estado_cuenta is
  'Historial de envíos de estado de cuenta en PDF por WhatsApp (HU12, ADR 0002).';

alter table public.envios_estado_cuenta enable row level security;
