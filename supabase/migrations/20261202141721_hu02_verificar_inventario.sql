-- HU02 · Verificar inventario al guardar el pedido.
-- Cada producto del pedido guarda la existencia que había al registrarlo y las unidades que
-- faltaban: así el pedido muestra lo que se verificó ese día aunque la existencia cambie después,
-- y HU05 sabe cuánto comprar. `pedidos.requiere_compra` ya existe (migración de HU01).
-- Los pedidos anteriores a HU02 quedan con estas columnas en null (no se verificaron).
-- No se crean tablas: detalle_pedido ya tiene RLS activado.

alter table public.detalle_pedido
  add column existencia_al_registrar integer,
  add column faltantes integer,
  add constraint detalle_pedido_existencia_al_registrar_no_negativa
    check (existencia_al_registrar >= 0),
  add constraint detalle_pedido_faltantes_no_negativos check (faltantes >= 0),
  add constraint detalle_pedido_faltantes_hasta_cantidad check (faltantes <= cantidad);

comment on column public.detalle_pedido.existencia_al_registrar is
  'Existencia del producto cuando se guardó el pedido (HU02).';
comment on column public.detalle_pedido.faltantes is
  'Unidades que faltaban para cubrir la cantidad pedida al guardar el pedido (HU02).';
