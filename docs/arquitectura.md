# Arquitectura

Decisión de stack: [decisiones/0001-stack.md](decisiones/0001-stack.md). Contexto del negocio: [CONTEXTO.md](CONTEXTO.md).

## Vista general

```
                     Un solo proyecto de Vercel
 ┌──────────────────────────────────────────────────────────────────┐
 │                                                                  │
 │  Navegador ──▶ Next.js (src/)  ──fetch /api/* + cookie──▶ FastAPI │
 │   Dueña /       páginas, formularios,                (api/index.py│
 │   Contador      pantalla de inicio de sesión          + backend/) │
 │                                                          │       │
 └──────────────────────────────────────────────────────────┼───────┘
                                                            │ SQL (SQLAlchemy + psycopg)
                                                            ▼
                                                     Supabase Postgres
                                                     (migraciones en supabase/migrations)
```

- **Next.js** solo pinta pantallas y llama a la API. No usa supabase-js.
- **FastAPI** tiene toda la lógica: valida, aplica las reglas de negocio y escribe en la base de datos. También maneja el inicio de sesión ([ADR 0003](decisiones/0003-login-propio.md)): verifica en cada petición el JWT de la cookie de sesión y lee el rol (`admin`, `duena` o `contador`) de la tabla `users`.
- **Postgres** guarda los datos. RLS está activo en todas las tablas y sin políticas para `anon`, de modo que nadie puede leer datos de negocio con la llave pública; el backend entra con su propia conexión.

### Enrutamiento

| Entorno | `/` y páginas | `/api/*` |
| --- | --- | --- |
| Local | `next dev` en `:3000` | `next.config.ts` reescribe a `http://127.0.0.1:8000/api/*` (uvicorn) |
| Vercel | Next.js | `vercel.json` envía `/api/(.*)` a la función Python `api/index.py` |

Por eso **todas** las rutas de FastAPI empiezan con `/api` y Next.js no define rutas propias bajo `/api`. Validado en Vercel el 29 nov 2026: `/` sirve Next.js y `/api/health` y `/api/docs` llegan a FastAPI (`x-matched-path: /api/index`).

### Despliegue en Vercel

- Proyecto `maga-makeup` (equipo de Sergio), conectado al repositorio. Producción sale de `main` y cada PR tiene su preview.
- Framework **Next.js** (fijado en `vercel.json`). Vercel detecta `api/index.py` como función Python e instala sus dependencias desde `pyproject.toml` (Python 3.12, por `requires-python`).
- `api/index.py` solo importa `app` de `backend.main`; todo el código del backend vive en `backend/`.
- Las variables de entorno se cargan en *Project Settings → Environment Variables* (ver la tabla de abajo). Por ahora no hace falta ninguna: se agregan cuando llegue Supabase.

## Estructura de carpetas

```
.
├── api/
│   └── index.py              # Punto de entrada para Vercel: expone `app` de backend.main
├── backend/                  # Paquete Python (FastAPI)
│   ├── main.py               # Crea la app, CORS, incluye routers con prefijo /api
│   ├── config.py             # Variables de entorno (pydantic-settings)
│   ├── db.py                 # Engine y sesión de SQLAlchemy
│   ├── auth.py               # Sesión propia (ADR 0003): JWT en cookie y rol
│   ├── modelos/              # Tablas mapeadas con SQLAlchemy
│   ├── schemas/              # Entradas y salidas Pydantic por módulo
│   ├── reglas/               # Reglas de negocio puras (sin base de datos)
│   │   ├── constantes.py
│   │   ├── pedido.py         # total, cuota inicial (RN01)
│   │   ├── inventario.py     # disponibilidad y faltantes
│   │   ├── envio.py          # RN02, RN03 (quién paga el envío)
│   │   └── cartera.py        # generar deuda (HU10); abonos y cierre (RN05, RN07, RN08)
│   ├── servicios/            # Casos de uso: reglas + base de datos en una transacción
│   ├── whatsapp/             # Cloud API de Meta: cliente, plantillas, webhook (ADR 0002)
│   ├── routers/              # Endpoints por módulo
│   │   ├── clientes.py  pedidos.py  inventario.py  proveedores.py
│   │   ├── compras.py   despacho.py  cartera.py   estados_cuenta.py
│   └── tests/
│       ├── reglas/           # pruebas unitarias por HU y escenario
│       └── api/              # pruebas de endpoints
├── src/                      # Next.js
│   ├── app/
│   │   ├── login/
│   │   └── (panel)/          # rutas protegidas
│   │       ├── pedidos/  clientes/  inventario/  proveedores/
│   │       ├── compras/  despacho/  cartera/
│   ├── components/
│   │   └── ui/               # componentes shadcn/ui (compartidos)
│   └── lib/
│       ├── api.ts            # cliente de la API con el token de sesión
│       ├── formato.ts        # formato de pesos y fechas
├── supabase/
│   ├── migrations/           # SQL versionado (única forma de cambiar el esquema)
│   └── seed.sql              # datos ficticios para desarrollo
├── docs/
├── next.config.ts  package.json  pyproject.toml  uv.lock  vercel.json
└── .env.example
```

## Modelo de datos (propuesta inicial)

Cada HU crea las tablas que necesita en su migración. Esta es la forma acordada para que no choquen. Dinero en `bigint` (pesos), fechas en `timestamptz`.

**Ids enteros ([ADR 0004](decisiones/0004-ids-enteros.md)).** Toda tabla con id usa `id bigint generated by default as identity primary key`: 1, 2, 3... Las llaves foráneas son `bigint`. Nunca UUID. El id de un pedido es su número (#1, #2...). La migración `20261203003000_integer_ids.sql` convirtió las tablas que nacieron con UUID conservando todas las relaciones. `pagos` y `envios_estado_cuenta` existen en la base de producción (aplicadas el 1 dic desde commits directos a `main` que luego se revirtieron) pero no tienen migración en `main`; esa migración también las convierte si existen.

**Las migraciones se aplican solas en cada despliegue de producción.** `pnpm build` corre primero `scripts/migrate.mjs`, que aplica a `DATABASE_URL` las migraciones de `supabase/migrations/` que falten, cada una en su transacción, y las registra en `supabase_migrations.schema_migrations` (la misma tabla de la CLI de Supabase). Si una falla, el build falla y el despliegue no sale. Los builds de preview y los locales no migran, para que un PR sin fusionar no cambie la base de producción. A mano: `pnpm db:migrate` (usa la `DATABASE_URL` de `.env.local`).

**En local la base es un Postgres 17 en Docker** (`compose.yaml`, `pnpm db:up`), no Supabase: el login es propio (ADR 0003) y las imágenes caen a `IMAGENES_DIR`, así que no hace falta nada más. `pnpm db:reset` borra la base local, crea lo mínimo de Supabase que usan las migraciones (`scripts/local-db/supabase-stub.sql`, hoy solo `storage.buckets`), aplica las migraciones con el mismo `scripts/migrate.mjs` de producción y carga `supabase/seed.sql`. Se niega a correr si `DATABASE_URL` no apunta a esta máquina. Si una migración nueva usa otro objeto propio de Supabase (roles `anon`/`authenticated`, `auth.*`, extensiones), agrégalo al stub en el mismo PR.

| Tabla | Columnas principales | HU |
| --- | --- | --- |
| `users` | `id`, `document` (único, solo números, 5–12 dígitos), `name`, `role` (`admin` \| `duena` \| `contador`), `password_hash` (Argon2id), `must_change_password`, `is_active`, `failed_attempts`, `locked_until`, `created_at` | SETUP |
| `clientes` | `id`, `nombre`, `telefono` (único, obligatorio, 10 dígitos que empiezan por 3), `direccion_trabajo` (obligatoria, incluye el centro comercial), `direccion_residencia` (obligatoria), `numero_local` (opcional), `acepta_whatsapp` (falso por defecto), `creado_en` | HU01, HU13 |
| `productos` | `id`, `nombre`, `marca`, `peso` (texto opcional, "30 ml"), `precio_compra` (precio de referencia: el **más alto** de `producto_proveedores`, > 0; lo mantiene el backend), `valor_venta` (> 0), `existencia` (≥ 0), `activo` (false: desactivado, no sale en Nuevo pedido), `imagen_ruta` (bucket privado `productos` de Supabase Storage), `creado_en`. Único por nombre + marca + peso sin importar mayúsculas | HU01, HU02, HU07, Inventario |
| `proveedores` | `id`, `nombre`, `telefono` (único), `creado_en`. HU01 crea la tabla para el proveedor opcional del producto; HU06 agrega su registro | HU01, HU06 |
| `producto_proveedores` | `id`, `producto_id`, `proveedor_id` (null: precio sin proveedor conocido), `precio_compra` (> 0), `actualizado_en`. Único por producto + proveedor (`nulls not distinct`: máximo un precio sin proveedor). Un producto tiene al menos uno. **Un mismo producto que llega de varios proveedores es un solo producto con varias filas aquí**, nunca un producto repetido. **HU06 debe usar esta tabla** para "los productos que ofrece" el proveedor (no crear otra) | Inventario, HU06, HU05, HU07 |
| `ajustes_inventario` | `id`, `producto_id`, `existencia_anterior`, `existencia_nueva` (≥ 0 y distinta de la anterior), `motivo` (`conteo`, `danado`, `correccion`, `otro`), `nota` (obligatoria si es `otro`), `usuario_id`, `creado_en`. Cambios manuales de existencia; la llegada de compras (HU07) no pasa por aquí | Inventario |
| `pedidos` | `id` (el número del pedido, #1, #2...), `cliente_id`, `modalidad_pago` (`contado` \| `credito`), `estado`, `estado_pago`, `total`, `cuota_inicial`, `requiere_compra`, `modalidad_entrega` (`domicilio` \| `bodega`), `direccion_entrega`, `fecha_entrega_acordada`, `costo_envio`, `mensajero_id`, `creado_en` | HU01–HU05, HU08, HU09 |
| `detalle_pedido` | `pedido_id`, `producto_id`, `cantidad` (> 0), `valor_unitario`, `existencia_al_registrar` (≥ 0), `faltantes` (0 a `cantidad`); las dos últimas son lo que verificó HU02 al guardar y quedan en `null` en pedidos anteriores | HU01, HU02, HU03 |
| `pagos` | `id`, `pedido_id`, `tipo` (`cuota_inicial` \| `contado`), `valor`, `fecha`, `medio`, `comprobante`, `registrado_por` | HU04, HU09 |
| `compras` | `id`, `proveedor_id`, `pedido_id` (opcional), `fecha`, `estado` | HU05, HU07 |
| `detalle_compra` | `compra_id`, `producto_id`, `cantidad_comprada`, `cantidad_recibida`, `calidad` (`aprobada` \| `rechazada`), `observaciones`, `precio_compra` | HU07 |
| `mensajeros` | `id`, `nombre`, `telefono` | HU08 |
| `deudas` | `id`, `pedido_id` (único), `cliente_id`, `valor_total` (total del pedido), `cuota_inicial` (0 si no hubo), `costo_envio` (envío cargado al cliente, RN03), `saldo` (nace en `valor_total + costo_envio − cuota_inicial`), `estado` (`abierta` \| `cerrada`), `creada_en`, `cerrada_en` | HU10, HU16 |
| `abonos` | `id`, `deuda_id`, `valor` (> 0), `fecha`, `medio`, `comprobante`, `registrado_por` | HU14 |
| `envios_estado_cuenta` | `id`, `cliente_id`, `fecha`, `saldo_enviado`, `whatsapp_message_id`, `estado_entrega` (`sent` \| `delivered` \| `read` \| `failed`) | HU12 |
| `notificaciones` | `id`, `cliente_id`, `pedido_id`, `plantilla`, `whatsapp_message_id`, `estado_entrega`, `creado_en` | ADR 0002 |

Vistas derivadas (no se guardan a mano, así se cumple RN07):

- `lista_deudores`: clientes con suma de `saldo` de deudas abiertas > 0, con teléfono, local y saldo (HU13, HU16).
- `movimientos_estado_cuenta`: unión de deudas (cargos) y abonos por cliente, ordenada por fecha (HU11, HU15).

`medio` admite: `efectivo`, `transferencia_bancolombia`, `transferencia_nequi`. Si es transferencia, `comprobante` es obligatorio (RN04).

### Registro de pedidos (HU01)

- Endpoints: `GET /api/clientes?telefono=`, `POST /api/clientes`, `GET /api/productos?q=`, `POST /api/productos`, `GET /api/productos/{id}/imagen`, `GET /api/proveedores`, `GET /api/pedidos`, `POST /api/pedidos`. Todos con `current_user`.
- El total lo calcula el backend con `calcular_total` (`backend/reglas/pedido.py`) y el precio de venta queda congelado en `detalle_pedido.valor_unitario`. Un producto repetido en el pedido se suma en una sola línea.
- El estado inicial lo decide `estado_inicial` (`backend/reglas/pedido.py`, HU03): un pedido a crédito con total ≥ $100.000 queda en `cuota_inicial_por_fijar` si se guarda sin valor de cuota, o en `esperando_cuota_inicial` si la cuota se fija al registrarlo (HU04); los demás quedan en `registrado` (contado con `estado_pago = pendiente_de_pago`).
- La respuesta de `POST /api/pedidos` incluye `requiere_cuota_inicial` (RN01).
- La imagen del producto llega en base64 dentro del JSON (JPG, PNG o WebP de máximo 2 MB) para no agregar dependencias de formularios multipart. El backend la sube al bucket privado `productos` (necesita `SUPABASE_URL` y `SUPABASE_SERVICE_ROLE_KEY`); sin ellas, en local se guarda en `IMAGENES_DIR` y en Vercel responde `503`. El navegador la pide a `/api/productos/{id}/imagen`, que exige sesión.

### Calcular total (HU03)

- `POST /api/pedidos/calculo` (`current_user`) recibe `{ "lineas": [{ "producto_id", "cantidad" }], "modalidad_pago": "contado" | "credito" | null }` y responde `{ "lineas": [{ "producto_id", "cantidad", "valor_unitario", "subtotal", "existencia", "disponible", "faltantes" }], "total", "requiere_cuota_inicial", "requiere_compra" }`. **No guarda nada.** Los campos de existencias son de HU02.
- Usa los mismos precios del catálogo y las mismas reglas que `POST /api/pedidos` (`_productos_del_pedido`, `calcular_total`, `requiere_cuota_inicial`, `verificar_inventario`), así que el total que se ve es el que se guarda.
- `requiere_cuota_inicial` es `null` mientras no se elija la modalidad de pago.
- Errores `422` igual que al guardar: `lineas` ("Agrega al menos un producto." o "Uno de los productos ya no existe…"), `cantidad` y `modalidad_pago`.
- La pantalla de nuevo pedido lo llama cada vez que cambian productos, cantidades o modalidad (espera 300 ms). Mientras responde muestra un "Total provisional" con los precios que ya tiene; si falla, lo dice y el backend vuelve a calcular al guardar.

### Verificar inventario (HU02)

- Regla en `backend/reglas/inventario.py`: un producto está *Disponible* si su existencia es mayor o igual a la cantidad pedida; si no, faltan `cantidad − existencia` unidades (todas si la existencia es 0). Un pedido **requiere compra** si al menos un producto no alcanza. `esta_agotado`: existencia 0.
- Al guardar (`POST /api/pedidos`), en la misma transacción que el pedido, se guarda en cada línea de `detalle_pedido` la `existencia_al_registrar` y los `faltantes`, y en `pedidos.requiere_compra` el resultado. Lo guardado no cambia aunque la existencia cambie después: así el pedido muestra lo que se verificó ese día y HU05 sabe cuánto comprar. Los productos repetidos se suman antes de verificar.
- **No se apartan ni se descuentan unidades** al guardar (decisión de Sergio, 2 dic 2026): dos pedidos pueden contar con las mismas unidades. La existencia baja al despachar (HU08) y sube con la llegada de productos (HU07). Ver tema abierto en [CONTEXTO.md](CONTEXTO.md).
- `PedidoSalida.lineas[]` trae `existencia_al_registrar`, `disponible` y `faltantes` (en `null` para pedidos anteriores a HU02 y en las líneas de cartera); `PedidoSalida` y `PedidoEnLista` traen `requiere_compra`. `GET /api/pedidos?requiere_compra=true|false` filtra.
- Consulta de un producto (E3, E4): `GET /api/productos?q=&agotados=&limite=` busca por nombre, marca o peso sin importar mayúsculas y devuelve `existencia` y `agotado`. `limite` va de 1 a 500 (20 por defecto, el buscador de Nuevo pedido; la sección Inventario pide 500). Sin coincidencias responde `200` con lista vacía y la pantalla muestra "Producto no encontrado".

### Inventario: editar productos, proveedores y ajustes (no es una HU)

Pedido de Sergio (2 dic 2026), migración `20261202144427_inventario_editar_productos.sql`. Escenarios en el PR; pruebas en `backend/tests/api/test_inventario_productos.py`.

- **Varios proveedores por producto.** Un producto (nombre + marca + peso) puede venir de varios proveedores a precios distintos: cada proveedor y su precio es una fila de `producto_proveedores`. Al registrar (`POST /api/productos`) se pide el primero (`precio_compra` y `proveedor_id` opcional, como en HU01); los demás se agregan al editar. `productos.proveedor_id` se eliminó: la migración pasó su dato a la tabla nueva.
- **Precio de referencia:** `productos.precio_compra` es el más alto de sus proveedores (`precio_compra_de_referencia` en `backend/reglas/producto.py`). Con él se avisa si se vende por debajo del costo.
- **Reglas de la lista** (`error_en_proveedores`): al menos un precio, sin proveedores repetidos y máximo un precio "sin proveedor". Errores `422` en el campo `proveedores`.
- Endpoints (con `current_user`):
  - `GET /api/productos/{id}`: un producto, también desactivado.
  - `PUT /api/productos/{id}`: `nombre`, `marca`, `peso`, `valor_venta`, `proveedores` (`[{proveedor_id, precio_compra}]`) e `imagen` opcional (sin ella se conserva la actual; con ella se sube con un nombre nuevo y la anterior se borra después del commit). La existencia no se edita aquí. `409` si queda igual a otro producto.
  - `POST /api/productos/{id}/ajustes` (`existencia`, `motivo`, `nota`) y `GET /api/productos/{id}/ajustes` (historial, el más reciente primero, con `motivo_texto` y `usuario_nombre`). El ajuste y la existencia nueva se guardan en una transacción, con el producto bloqueado (`with_for_update`). Reglas en `error_en_ajuste` (`backend/reglas/inventario.py`).
  - `POST /api/productos/{id}/desactivar` y `/activar`.
  - `GET /api/productos?activos=si|no|todos`: `si` por defecto (Nuevo pedido nunca ofrece un desactivado); la sección Inventario pide `todos`.
- **`409` de producto repetido** (registrar o editar) trae `existente_id`: la sección Inventario ofrece "Abrir producto" para agregarle el proveedor en vez de duplicarlo.
- **Pedidos:** un producto desactivado no entra a pedidos nuevos (`422` en `lineas`: "X está desactivado. Quítalo del pedido o reactívalo en Inventario."). Cambiar el precio de venta no cambia los pedidos guardados (cada línea guarda su `valor_unitario`).
- `ProductoSalida` cambió: `proveedor_id` y `proveedor_nombre` se reemplazaron por `proveedores` (`[{proveedor_id, proveedor_nombre, precio_compra}]`, del más alto al más bajo) y se agregó `activo`. `imagen_url` lleva `?v=` para que el navegador no muestre la imagen anterior desde su caché.
- **Para HU05 y HU07:** qué proveedor se usa en cada compra lo deciden esas HU, eligiendo entre las filas de `producto_proveedores` del producto. Si una compra llega a otro precio, se actualiza la fila de ese proveedor (y así el precio de referencia).

### Cartera: generación de la deuda (HU10)

- La deuda **no se crea desde un endpoint**. La genera `al_cambiar_estado(session, pedido, estado_nuevo)` de `backend/servicios/cartera.py`, que cambia el estado del pedido y, si corresponde según `backend/reglas/cartera.py`, crea la deuda. No hace commit: **HU04** (al registrar la cuota completa, `cuota_inicial_abonada`) y **HU08** (al registrar la entrega, `entregado`) deben llamarla dentro de su transacción en vez de asignar `pedido.estado` a mano.
- **HU08**: cuando fije `pedidos.costo_envio` de un pedido a crédito desde $100.000 (su deuda ya existe), debe llamar a `cargar_envio_a_deuda(session, pedido)` para sumar el envío que le toca al cliente.
- Endpoints (con `current_user`): `GET /api/deudas?estado=abierta|cerrada` (tabla de Cartera) y `GET /api/clientes/{id}/deudas` (deudas del cliente, la más antigua primero, con productos, saldo de cada una y `saldo_total` de las abiertas; lo usa **HU11**). Cliente inexistente: `404` "El cliente no existe.".
- Pantalla: `/cartera` con las deudas abiertas.

### Estado de cuenta (HU11)

- Endpoints (con `current_user`, los tres roles):
  - `GET /api/clientes/{id}/estado-de-cuenta`: `{ cliente, fecha_consulta, situacion, saldo_total, compras }`. Cada compra es una deuda (abierta o cerrada) con `pedido_id` (el número del pedido), `fecha_compra` (fecha del pedido), `productos`, `valor_total`, `costo_envio`, `valor_compra` (= total + envío), `cuota_inicial`, `abonos`, `saldo` y `estado`. Ordenadas por fecha de compra, la más antigua primero. `fecha_consulta` va en hora de Colombia (UTC−5).
  - `GET /api/clientes/{id}/estado-de-cuenta.pdf`: el mismo contenido en PDF (`Content-Disposition: attachment`, `estado-de-cuenta-<teléfono>-<fecha>.pdf`). `409` "El cliente no tiene movimientos: no hay estado de cuenta para exportar." si no tiene deudas.
  - `GET /api/clientes/buscar?q=`: hasta 20 clientes (`id`, `nombre`, `telefono`) cuyo nombre contiene `q` o cuyo teléfono empieza por esos dígitos; incluye clientes sin deudas. `422` en `q` si tiene menos de 2 caracteres.
  - Cliente inexistente: `404` "El cliente no existe.".
- `situacion` la decide `situacion_estado_cuenta` (`backend/reglas/cartera.py`): `sin_movimientos` (nunca tuvo deudas, E4), `al_dia` (tuvo deudas y el saldo total es $0, E3) o `con_saldo` (E1). La interfaz no la recalcula.
- **Abonos**: la lista `abonos` de cada compra va vacía hasta HU14. Cuando exista la tabla `abonos`, basta con llenarla en `_compra` (`backend/servicios/cartera.py`); la pantalla y el PDF ya muestran cada abono con fecha, medio y valor. HU15 no necesita otro endpoint: el estado de cuenta se arma en cada consulta (RN07).
- **PDF**: `backend/servicios/estado_cuenta_pdf.py` con **fpdf2** (Python puro, sin binarios). Fuente base Helvetica: cubre el español; un carácter fuera de ella (un emoji) se cambia por "?" en vez de romper la descarga. HU12 puede reutilizar `generar_pdf(estado)` para el envío por WhatsApp.
- Pantallas: buscador *Estado de cuenta* en `/cartera`, el nombre del cliente en la tabla de deudas abre su estado de cuenta, y la página `/cartera/clientes/[id]` muestra el saldo, cada compra (tabla en escritorio, tarjetas en celular) y el botón *Exportar PDF* (deshabilitado si no hay movimientos).
- La página exporta `instant = false`: es la primera ruta dinámica del panel y el menú del layout (`MenuPanel`) lee la URL con `usePathname()` fuera de `<Suspense>`. La próxima ruta dinámica (p. ej. un detalle de pedido) tendrá el mismo aviso; la solución de fondo es envolver el menú en `<Suspense>` en el layout.

### Sección Clientes (no es una HU)

Pedido de Sergio (2 dic 2026): una sección para ver a todos los clientes, corregir sus datos y llegar a sus pedidos. Se trabajó con el flujo de una HU (preguntas, plan aprobado, pruebas por escenario), pero **no está en el Product Backlog** de Notion. Pruebas en `backend/tests/api/test_clientes_seccion.py` (`test_clientes_e1_...` a `e9`).

- Endpoints (con `current_user`):
  - `GET /api/clientes/lista`: todos los clientes en orden alfabético con sus datos y `saldo_pendiente` (suma de sus deudas abiertas con `saldo_cliente`, RN07).
  - `GET /api/clientes/{id}`: datos del cliente. `404` "El cliente no existe.".
  - `PUT /api/clientes/{id}`: corrige los datos con las mismas validaciones del registro (HU01). El teléfono se puede cambiar; si es de otro cliente, `409` "Ya hay un cliente registrado con ese teléfono." (campo `telefono`). Los pedidos y deudas siguen unidos al cliente por su `id`.
  - `GET /api/pedidos?cliente_id=`: el listado de pedidos de siempre, filtrado por cliente.
- No se eliminan clientes (tienen pedidos y deudas). No hubo migración.
- Pantalla `/clientes`: tabla en escritorio y tarjetas en celular, filtro *Con saldo*, buscador por nombre o teléfono (en el navegador, sobre la lista completa) y *Nuevo cliente*. Cada cliente abre un panel lateral con sus datos, su saldo, todos sus pedidos, *Editar datos*, *Ver estado de cuenta* y *Nuevo pedido*, que abre el panel de Nuevo pedido con el cliente ya elegido (`NuevoPedido` recibe `clienteInicial`). Al guardar el pedido se vuelve al panel del cliente.
- Si se desmarca *Acepta WhatsApp*, el cliente deja de recibir mensajes (HU12 debe respetar `acepta_whatsapp`).

### Inicio por rol (no es una HU)

- `GET /api/inicio` (`current_user`) devuelve, para los tres roles por igual, los indicadores (`cartera_por_cobrar`, `clientes_con_saldo`, `pedidos_en_curso`, `productos_agotados`), los pendientes de la Dueña (`cuota_inicial_por_fijar`, `esperando_cuota_inicial`, `contado_sin_pagar`, `requieren_compra`, `agotados`) y los del Contador (`mayor_saldo`, `deudas_antiguas`, `deudas_antiguas_lista`). Solo lee.
- Qué cuenta como pendiente vive en `backend/reglas/inicio.py`: un pedido está en curso hasta *Entregado* o *Cerrado*; una deuda es antigua si sigue abierta hace más de 30 días (`DIAS_DEUDA_ANTIGUA`; con HU14 se medirá desde el último abono). Las listas cortas traen hasta 5 filas (`LIMITE_LISTA_INICIO`).
- El frontend (`src/components/inicio/inicio-por-rol.tsx`) solo decide el orden según `role`. Los pendientes enlazan a `/pedidos?filtro=cuota_inicial_por_fijar|esperando_cuota_inicial|pendiente_de_pago|requiere_compra` e `/inventario?filtro=agotados`, que abren la lista con ese filtro.
- Cada HU nueva agrega aquí sus campos (ver CLAUDE.md, "Panel de cada rol").

### Demostración del sprint 1 (no es una HU)

HU10 y HU11 dependen de estados que llegan después: *Cuota Inicial Abonada* (HU04) y *Entregado* (HU08) en el sprint 2, y el cierre de la deuda (HU14, HU16) en el sprint 3. Para mostrarlas en el despliegue (decisión del equipo para la entrega del sprint 1, 1 dic 2026):

- `backend/servicios/demo.py` crea, en una sola transacción, 3 clientes de muestra (teléfonos `3990000001`–`3990000003`, `acepta_whatsapp = false`), 3 productos con una imagen de muestra guardada en `demo/` y 5 pedidos. Los nombres no llevan etiqueta «Demo» (decisión de Sergio, 1 dic 2026, para que la demostración se vea como datos reales): los clientes se reconocen por teléfono y nombre, y los productos por la ruta de imagen `demo/`. El total y el estado inicial salen de las reglas de HU01 y HU03, y los cambios de estado pasan por `al_cambiar_estado` (HU10): **las deudas las genera el código real**.
- Lo único simulado: asignar la cuota inicial y el envío (lo harán HU04 y HU08) y cerrar en $0 la deuda de un cliente (lo harán HU14 y HU16).
- Escenarios: Laura con saldo (crédito < $100.000 entregado con envío, crédito ≥ $100.000 con cuota pagada y un pedido de contado que no genera deuda), Camila al día (deuda cerrada) y Valentina sin movimientos (pedido a crédito registrado, sin entregar).
- Endpoints, solo Administrador (`require_role()`): `GET /api/demo/sprint1` (si está cargada), `POST /api/demo/sprint1` (`409` si ya está cargada o si un cliente real usa uno de esos teléfonos) y `DELETE /api/demo/sprint1` (borra los clientes de muestra con todos sus pedidos y deudas, también los registrados en vivo, y los productos con imagen en `demo/` que ningún pedido real use).
- Pantalla: tarjeta *Datos de demostración del sprint 1* en Inicio, visible solo para el Administrador.
- **Uso**: el día de la entrega, entrar como Administrador → *Cargar* → hacer la demostración → *Borrar*. Cuando HU04, HU08, HU14 y HU16 estén en `main`, se borran `backend/servicios/demo.py`, `backend/routers/demo.py`, `backend/schemas/demo.py`, sus pruebas y `src/components/demo-sprint1.tsx`.

## Estados del pedido

`pedidos.estado` (flujo del pedido):

| Valor | Significado | Se llega cuando |
| --- | --- | --- |
| `registrado` | Pedido guardado | Se crea un pedido que no requiere cuota inicial (HU01) |
| `cuota_inicial_por_fijar` | Falta fijar el valor de la cuota | Se crea un pedido a crédito con total ≥ $100.000 sin valor de cuota (HU03) |
| `esperando_cuota_inicial` | Cuota fijada, falta su pago | La Dueña fija la cuota al registrar el pedido o después ($10.000–$100.000, HU04) |
| `cuota_inicial_abonada` | Cuota pagada completa | Se registra el pago de la cuota; se crea la deuda (HU04, HU10) |
| `autorizado` | Compra al proveedor autorizada | Requiere compra y (no requiere cuota, o ya está abonada) (HU05) |
| `listo_para_recoger` | Listo en bodega | Pasa la verificación de despacho con modalidad bodega (HU08) |
| `despachado` | Salió con el mensajero | Pasa la verificación de despacho con modalidad domicilio (HU08) |
| `entregado` | El cliente lo recibió | Se registra la entrega o la recogida; si es crédito < $100.000, se crea la deuda (HU10) |
| `cerrado` | Terminado | Contado entregado y pagado, o su deuda llegó a $0 (HU16) |

`pedidos.estado_pago` (solo pedidos de contado): `pendiente_de_pago` → `pagado` (HU09). En pedidos a crédito es `null`.

En la interfaz se muestran con su nombre legible: "Registrado", "Esperando cuota inicial", "Cuota Inicial Abonada", "Autorizado", "Listo para recoger", "Despachado", "Entregado", "Cerrado", "Pendiente de pago", "Pagado".

## Autenticación y permisos

Decisión: [ADR 0003](decisiones/0003-login-propio.md). Lo técnico de esta parte va en inglés.

1. La persona entra en `/login` con su **número de documento y su clave**. El documento acepta puntos y espacios ("1.020.304.050") y se guarda solo con números.
2. `POST /api/auth/login` (`{ "document", "password" }`) verifica la clave (hash Argon2id) y pone la cookie `maga_session` con un JWT HS256 firmado con `SESSION_SECRET`, válido 12 horas (`HttpOnly`, `Secure`, `SameSite=Lax`). Respuestas: `200` con el usuario, `401` "El documento o la clave no son correctos." (igual si el documento no existe), `422` por campo, `429` tras 5 intentos fallidos (bloqueo de 15 minutos).
3. El navegador manda la cookie solo en cada llamada a `/api/*`; `src/lib/api.ts` no maneja tokens. `POST /api/auth/logout` la borra y `GET /api/me` devuelve `document`, `name`, `role` y `must_change_password`.
4. `backend/auth.py` verifica el token y carga el usuario. Dependencias: `current_user` (endpoints del negocio) y `require_role("admin")` (configuración). Si la clave cambió o el usuario está inactivo, responde `401`. El rol `admin` pasa todos los `require_role`.
5. `src/proxy.ts` solo redirige según exista la cookie (sin ella, todo va a `/login?next=<ruta>`; con ella, `/login` va al inicio). Quien decide si la sesión es válida es la API: si `/api/me` responde `401`, el panel cierra la sesión.
6. No hay registro público. La migración `20261130011500_initial_users.sql` crea las tres cuentas iniciales con la **clave temporal `MagaMakeUp2026`**:

   | Cuenta | Documento | Rol |
   | --- | --- | --- |
   | Dueña | `1111111111` | `duena` |
   | Contador | `2222222222` | `contador` |
   | Administrador | `3333333333` | `admin` |

   Mientras `must_change_password` es verdadero, la API solo permite `/api/me`, cambiar la clave y cerrar sesión; el resto responde `403` "Cambia tu clave temporal para continuar." y el panel lleva a `/change-password`.
7. `POST /api/auth/password` (`{ "current_password", "new_password" }`) cambia la clave (mínimo 8 caracteres y distinta de la actual), quita la marca de clave temporal y entrega una cookie nueva. Errores `422` en `current_password` ("La clave actual no es correcta.") o `new_password`.
8. Para crear otra cuenta o restablecer una clave: `uv run python -m backend.scripts.create_user --document <n> --name "<nombre>" --role admin|duena|contador` (pide la clave por consola; mínimo 8 caracteres). Cambiar la clave cierra sus sesiones y quita el bloqueo.

**Permisos (decisión de Sergio, 2026-11-29):** los tres roles tienen acceso a los mismos módulos del negocio. Lo que cambia es el **enfoque del panel** de cada uno según sus funciones: qué ve primero en el inicio y qué accesos rápidos tiene. Por eso los endpoints del negocio usan `current_user`, no `require_role`. Cómo se ve cada panel: [diseno.md](diseno.md#paneles-por-rol).

| Rol | Enfoque del panel | Exclusivo del rol |
| --- | --- | --- |
| Dueña (`duena`) | Pedidos, clientes, cuota inicial, pagos de contado, despacho, proveedores, compras y llegada de productos | — |
| Contador (`contador`) | Cartera, deudores, abonos y envío de estados de cuenta | — |
| Administrador (`admin`) | Vista general del estado del sistema | Configuración de la Cloud API de WhatsApp, plantillas y estado del sistema: `require_role("admin")` |

`require_role("admin")` es, por ahora, el único uso previsto de `require_role`. El admin pasa cualquier `require_role`.

## Entornos y variables

| Variable | Dónde | Para qué |
| --- | --- | --- |
| `SESSION_SECRET` | Back | Firma los tokens de sesión. Al menos 32 caracteres aleatorios (`python -c "import secrets; print(secrets.token_urlsafe(48))"`). Distinto en local, Preview y Production; rotarlo cierra todas las sesiones |
| `DATABASE_URL` | Back | Conexión a Postgres. En Vercel, la del *pooler* en **modo sesión** (`*.pooler.supabase.com:5432`, la "non pooling" de la integración de Vercel). No uses `db.<ref>.supabase.co`: solo tiene IPv6 y falla desde Vercel. Acepta `postgres://` tal cual; el backend abre una conexión por petición (`NullPool`) |
| `SUPABASE_URL` | Back | URL del proyecto, para Supabase Storage (imágenes de productos, HU01) |
| `SUPABASE_SERVICE_ROLE_KEY` | Back | Supabase Storage: imágenes de productos (HU01) y, si se usa, PDF |
| `IMAGENES_DIR` | Back | Solo local: carpeta para las imágenes cuando no hay Supabase Storage (por defecto `.local/imagenes`) |
| `WHATSAPP_*` | Back | Cloud API de Meta, ver [ADR 0002](decisiones/0002-whatsapp-cloud-api.md) |

Entornos: **local** (solo Postgres 17 en Docker con `compose.yaml`; no se instala Supabase ni su CLI), **preview** (un deploy de Vercel por PR) y **producción** (rama `main`). Preview y producción usan el proyecto de Supabase en la nube; la configuración de Vercel y Supabase la administra Sergio.

## Decisiones pendientes

- **PDF del estado de cuenta** (HU11): se genera en el backend con `fpdf2` (librería pura de Python) para poder reutilizarlo en el envío por WhatsApp (HU12).
- **WhatsApp**: decidido, Cloud API de Meta con plantillas *utility* para estados de cuenta y notificaciones de pedido ([ADR 0002](decisiones/0002-whatsapp-cloud-api.md)). Código en `backend/whatsapp/`.
