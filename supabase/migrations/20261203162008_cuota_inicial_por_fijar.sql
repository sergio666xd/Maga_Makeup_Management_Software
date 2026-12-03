-- Estado nuevo del pedido: `cuota_inicial_por_fijar` (decisión de Sergio, 3 dic 2026).
--
-- Un pedido a crédito desde $100.000 requiere cuota inicial (RN01). La Dueña puede fijar el valor
-- de la cuota al registrar el pedido o después (HU04):
--   - sin cuota fijada  → `cuota_inicial_por_fijar` (Cuota inicial por fijar)
--   - con cuota fijada  → `esperando_cuota_inicial` (Esperando cuota inicial: falta su pago)
--   - cuota pagada      → `cuota_inicial_abonada` (se genera la deuda, HU10)
--
-- Los pedidos ya guardados en `esperando_cuota_inicial` sin valor de cuota pasan al estado nuevo.

alter table public.pedidos drop constraint pedidos_estado_valido;

alter table public.pedidos add constraint pedidos_estado_valido check (estado in (
  'registrado', 'cuota_inicial_por_fijar', 'esperando_cuota_inicial', 'cuota_inicial_abonada',
  'autorizado', 'listo_para_recoger', 'despachado', 'entregado', 'cerrado'
));

update public.pedidos
set estado = 'cuota_inicial_por_fijar'
where estado = 'esperando_cuota_inicial' and cuota_inicial is null;
