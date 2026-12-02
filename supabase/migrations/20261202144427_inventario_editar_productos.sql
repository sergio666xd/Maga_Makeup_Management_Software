-- Inventario · Editar productos, varios proveedores por producto, ajustes de existencia y
-- desactivar. No es una HU del backlog: lo pidió Sergio el 2 dic 2026 para la sección Inventario.
--
-- 1. Un mismo producto (nombre + marca + peso) puede venir de varios proveedores y comprarse a
--    precios distintos: `producto_proveedores` guarda un precio de compra por proveedor. Así no se
--    crea un producto repetido por cada proveedor. HU06 (registrar proveedor con sus productos)
--    debe usar esta misma tabla.
-- 2. `productos.precio_compra` pasa a ser el precio de referencia: el más alto de sus proveedores
--    (lo mantiene el backend). Se usa para avisar si se vende por debajo del costo.
-- 3. `productos.proveedor_id` se elimina: su dato pasa a `producto_proveedores`.
-- 4. `productos.activo`: desactivar en lugar de borrar (los pedidos guardados lo siguen viendo).
-- 5. `ajustes_inventario`: cada cambio manual de existencia, con motivo, quién y cuándo.

-- 1 · Proveedores y precios de compra de cada producto ------------------------------------
create table public.producto_proveedores (
  id uuid primary key default gen_random_uuid(),
  producto_id uuid not null references public.productos (id) on delete cascade,
  -- null: precio sin proveedor conocido (máximo uno por producto, por el índice único).
  proveedor_id uuid references public.proveedores (id),
  precio_compra bigint not null,
  actualizado_en timestamptz not null default now(),
  constraint producto_proveedores_precio_positivo check (precio_compra > 0),
  constraint producto_proveedores_unico unique nulls not distinct (producto_id, proveedor_id)
);

create index producto_proveedores_proveedor on public.producto_proveedores (proveedor_id);

comment on table public.producto_proveedores is
  'Precio de compra de cada producto según el proveedor. Un producto tiene al menos uno. '
  'HU06 (registrar proveedor con sus productos) usa esta tabla.';
comment on column public.producto_proveedores.proveedor_id is
  'Null: precio sin proveedor conocido. Máximo uno por producto.';

alter table public.producto_proveedores enable row level security;

-- El proveedor y el precio que ya tenía cada producto pasan a la tabla nueva.
insert into public.producto_proveedores (producto_id, proveedor_id, precio_compra)
select id, proveedor_id, precio_compra
from public.productos;

alter table public.productos drop column proveedor_id;

comment on column public.productos.precio_compra is
  'Precio de compra de referencia: el más alto de producto_proveedores (lo mantiene el backend).';

-- 4 · Desactivar productos -------------------------------------------------------------
alter table public.productos
  add column activo boolean not null default true;

comment on column public.productos.activo is
  'False: desactivado. No aparece en Nuevo pedido; los pedidos ya guardados no cambian.';

-- 5 · Ajustes manuales de existencia ---------------------------------------------------
create table public.ajustes_inventario (
  id uuid primary key default gen_random_uuid(),
  producto_id uuid not null references public.productos (id) on delete cascade,
  existencia_anterior integer not null,
  existencia_nueva integer not null,
  motivo text not null,
  nota text,
  usuario_id uuid references public.users (id),
  creado_en timestamptz not null default now(),
  constraint ajustes_inventario_existencias_no_negativas
    check (existencia_anterior >= 0 and existencia_nueva >= 0),
  constraint ajustes_inventario_cambia_algo check (existencia_anterior <> existencia_nueva),
  constraint ajustes_inventario_motivo_valido
    check (motivo in ('conteo', 'danado', 'correccion', 'otro')),
  constraint ajustes_inventario_otro_con_nota
    check (motivo <> 'otro' or btrim(coalesce(nota, '')) <> '')
);

create index ajustes_inventario_producto on public.ajustes_inventario (producto_id, creado_en desc);

comment on table public.ajustes_inventario is
  'Cambios manuales de existencia desde Inventario (conteo, producto dañado, corrección u otro). '
  'La llegada de compras (HU07) no pasa por aquí.';

alter table public.ajustes_inventario enable row level security;
