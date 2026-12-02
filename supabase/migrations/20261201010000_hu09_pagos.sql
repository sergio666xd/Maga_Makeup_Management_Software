-- HU09 · Registrar pago de contado (y base para cuota inicial de HU04).
-- Registra pagos asociados a un pedido. Dinero en bigint (pesos), fechas en timestamptz.
-- RLS activado y sin políticas: solo el backend entra con su propia conexión.

create table public.pagos (
  id uuid primary key default gen_random_uuid(),
  pedido_id uuid not null references public.pedidos (id) on delete cascade,
  tipo text not null,
  valor bigint not null,
  fecha timestamptz not null,
  medio text not null,
  comprobante text,
  registrado_por uuid references public.users (id),
  creado_en timestamptz not null default now(),
  constraint pagos_tipo_valido check (tipo in ('cuota_inicial', 'contado')),
  constraint pagos_valor_positivo check (valor > 0),
  constraint pagos_medio_valido check (
    medio in ('efectivo', 'transferencia_bancolombia', 'transferencia_nequi')
  ),
  -- RN04: si el pago es por transferencia, el número de comprobante es obligatorio.
  constraint pagos_comprobante_transferencia check (
    medio = 'efectivo' or (comprobante is not null and btrim(comprobante) <> '')
  )
);

-- Un pedido de contado solo puede tener un pago de tipo 'contado'.
create unique index pagos_pedido_contado_unico
  on public.pagos (pedido_id)
  where tipo = 'contado';

create index pagos_pedido_id_idx on public.pagos (pedido_id);

comment on table public.pagos is
  'Pagos de pedidos: de contado (HU09) y cuota inicial (HU04).';

alter table public.pagos enable row level security;
