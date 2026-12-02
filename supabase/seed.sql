-- Datos ficticios para desarrollo local (pnpm supabase db reset).
-- Las cuentas iniciales (Dueña, Contador y Administrador) las crea la migración
-- 20261130011500_initial_users.sql con la clave temporal; otras, con
--   uv run python -m backend.scripts.create_user --document <n> --name "<nombre>" --role duena

-- HU01 · Clientes, un proveedor y productos ficticios (teléfonos inventados, no reales).
-- Las imágenes de estos productos no existen en el almacenamiento: la interfaz muestra un ícono.
insert into public.clientes (nombre, telefono, direccion_trabajo, direccion_residencia, numero_local, acepta_whatsapp)
values
  ('Laura Gómez', '3000000001', 'CC Monterrey, piso 2', 'Calle 10 # 43-20, Medellín', '214', true),
  ('Camila Restrepo', '3000000002', 'CC Unicentro, pasillo 3', 'Carrera 70 # 1-10, Medellín', '120', false),
  ('Valentina Ríos', '3000000003', 'CC Palacio Nacional, sótano', 'Calle 50 # 80-15, Bello', null, true)
on conflict (telefono) do nothing;

insert into public.proveedores (nombre, telefono)
values ('Distribuidora de ejemplo', '3000000100')
on conflict (telefono) do nothing;

insert into public.productos (nombre, marca, peso, precio_compra, valor_venta, existencia, imagen_ruta)
select p.nombre, p.marca, p.peso, p.precio_compra, p.valor_venta, p.existencia, p.imagen_ruta
from (values
  ('Labial mate', 'Marca A', '4 g', 12000, 25000, 10, 'seed/labial-mate.png'),
  ('Base líquida', 'Marca B', '30 ml', 30000, 55000, 6, 'seed/base-liquida.png'),
  ('Polvo compacto', 'Marca B', '10 g', 20000, 38000, 0, 'seed/polvo-compacto.png'),
  ('Pestañina', 'Marca C', '8 ml', 15000, 29000, 12, 'seed/pestanina.png'),
  ('Delineador líquido', 'Marca C', '2 ml', 9000, 18000, 4, 'seed/delineador.png'),
  ('Rubor en polvo', 'Marca A', '5 g', 14000, 27000, 7, 'seed/rubor.png'),
  ('Corrector', 'Marca D', '6 ml', 11000, 22000, 3, 'seed/corrector.png'),
  ('Desmaquillante', 'Marca D', '120 ml', 10000, 19000, 9, 'seed/desmaquillante.png')
) as p (nombre, marca, peso, precio_compra, valor_venta, existencia, imagen_ruta)
on conflict do nothing;

-- Cada producto con su precio de compra en el proveedor de ejemplo (producto_proveedores).
insert into public.producto_proveedores (producto_id, proveedor_id, precio_compra)
select pr.id, (select id from public.proveedores where telefono = '3000000100'), pr.precio_compra
from public.productos pr
where pr.imagen_ruta like 'seed/%'
on conflict do nothing;
