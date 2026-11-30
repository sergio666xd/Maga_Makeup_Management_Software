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
│   ├── auth.py               # Verifica JWT de Supabase y rol (dependencias de FastAPI)
│   ├── modelos/              # Tablas mapeadas con SQLAlchemy
│   ├── schemas/              # Entradas y salidas Pydantic por módulo
│   ├── reglas/               # Reglas de negocio puras (sin base de datos)
│   │   ├── constantes.py
│   │   ├── pedido.py         # total, cuota inicial (RN01)
│   │   ├── inventario.py     # disponibilidad y faltantes
│   │   ├── envio.py          # RN02, RN03
│   │   └── cartera.py        # deuda, abonos, cierre (RN05, RN07, RN08)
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
│       └── supabase/         # clientes de Supabase solo para Auth
├── supabase/
│   ├── config.toml
│   ├── migrations/           # SQL versionado (única forma de cambiar el esquema)
│   └── seed.sql              # datos ficticios para desarrollo
├── docs/
├── next.config.ts  package.json  pyproject.toml  uv.lock  vercel.json
└── .env.example
```

## Modelo de datos (propuesta inicial)

Cada HU crea las tablas que necesita en su migración. Esta es la forma acordada para que no choquen. Dinero en `bigint` (pesos), fechas en `timestamptz`.

**Las migraciones se aplican solas en cada despliegue de producción.** `pnpm build` corre primero `scripts/migrate.mjs`, que aplica a `DATABASE_URL` las migraciones de `supabase/migrations/` que falten, cada una en su transacción, y las registra en `supabase_migrations.schema_migrations` (la misma tabla de la CLI de Supabase). Si una falla, el build falla y el despliegue no sale. Los builds de preview y los locales no migran, para que un PR sin fusionar no cambie la base de producción. A mano: `pnpm db:migrate` (usa la `DATABASE_URL` de `.env.local`).

| Tabla | Columnas principales | HU |
| --- | --- | --- |
| `users` | `id`, `document` (único, solo números, 5–12 dígitos), `name`, `role` (`admin` \| `duena` \| `contador`), `password_hash` (Argon2id), `must_change_password`, `is_active`, `failed_attempts`, `locked_until`, `created_at` | SETUP |
| `clientes` | `id`, `nombre`, `telefono` (único, obligatorio), `centro_comercial`, `local`, `direccion`, `acepta_whatsapp`, `creado_en` | HU01, HU13 |
| `productos` | `id`, `referencia` (única), `nombre`, `valor_venta`, `existencia` (≥ 0) | HU02, HU07 |
| `proveedores` | `id`, `nombre`, `telefono` (único), `creado_en` | HU06 |
| `proveedor_productos` | `proveedor_id`, `producto_id` | HU06 |
| `pedidos` | `id`, `consecutivo` (serial), `cliente_id`, `modalidad_pago` (`contado` \| `credito`), `estado`, `estado_pago`, `total`, `cuota_inicial`, `requiere_compra`, `modalidad_entrega` (`domicilio` \| `bodega`), `direccion_entrega`, `fecha_entrega_acordada`, `costo_envio`, `mensajero_id`, `creado_en` | HU01–HU05, HU08, HU09 |
| `detalle_pedido` | `pedido_id`, `producto_id`, `cantidad` (> 0), `valor_unitario` | HU01, HU03 |
| `pagos` | `id`, `pedido_id`, `tipo` (`cuota_inicial` \| `contado`), `valor`, `fecha`, `medio`, `comprobante`, `registrado_por` | HU04, HU09 |
| `compras` | `id`, `proveedor_id`, `pedido_id` (opcional), `fecha`, `estado` | HU05, HU07 |
| `detalle_compra` | `compra_id`, `producto_id`, `cantidad_comprada`, `cantidad_recibida`, `calidad` (`aprobada` \| `rechazada`), `observaciones`, `precio_compra` | HU07 |
| `mensajeros` | `id`, `nombre`, `telefono` | HU08 |
| `deudas` | `id`, `pedido_id` (único), `cliente_id`, `valor_total`, `saldo`, `estado` (`abierta` \| `cerrada`), `creada_en`, `cerrada_en` | HU10, HU16 |
| `abonos` | `id`, `deuda_id`, `valor` (> 0), `fecha`, `medio`, `comprobante`, `registrado_por` | HU14 |
| `envios_estado_cuenta` | `id`, `cliente_id`, `fecha`, `saldo_enviado`, `whatsapp_message_id`, `estado_entrega` (`sent` \| `delivered` \| `read` \| `failed`) | HU12 |
| `notificaciones` | `id`, `cliente_id`, `pedido_id`, `plantilla`, `whatsapp_message_id`, `estado_entrega`, `creado_en` | ADR 0002 |

Vistas derivadas (no se guardan a mano, así se cumple RN07):

- `lista_deudores`: clientes con suma de `saldo` de deudas abiertas > 0, con teléfono, local y saldo (HU13, HU16).
- `movimientos_estado_cuenta`: unión de deudas (cargos) y abonos por cliente, ordenada por fecha (HU11, HU15).

`medio` admite: `efectivo`, `transferencia_bancolombia`, `transferencia_nequi`. Si es transferencia, `comprobante` es obligatorio (RN04).

## Estados del pedido

`pedidos.estado` (flujo del pedido):

| Valor | Significado | Se llega cuando |
| --- | --- | --- |
| `registrado` | Pedido guardado | Se crea un pedido que no requiere cuota inicial (HU01) |
| `esperando_cuota_inicial` | Falta pagar la cuota | Se crea un pedido a crédito con total ≥ $100.000 y cuota válida (HU04) |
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
| Dueña (`duena`) | Pedidos, clientes, cuota inicial, pagos de contado, despacho, proveedores y compras | — |
| Contador (`contador`) | Llegada de productos, cartera, deudores, abonos y envío de estados de cuenta | — |
| Administrador (`admin`) | Vista general del estado del sistema | Configuración de la Cloud API de WhatsApp, plantillas y estado del sistema: `require_role("admin")` |

`require_role("admin")` es, por ahora, el único uso previsto de `require_role`. El admin pasa cualquier `require_role`.

## Entornos y variables

| Variable | Dónde | Para qué |
| --- | --- | --- |
| `SESSION_SECRET` | Back | Firma los tokens de sesión. Al menos 32 caracteres aleatorios (`python -c "import secrets; print(secrets.token_urlsafe(48))"`). Distinto en local, Preview y Production; rotarlo cierra todas las sesiones |
| `DATABASE_URL` | Back | Conexión a Postgres. En Vercel, la del *pooler* en **modo sesión** (`*.pooler.supabase.com:5432`, la "non pooling" de la integración de Vercel). No uses `db.<ref>.supabase.co`: solo tiene IPv6 y falla desde Vercel. Acepta `postgres://` tal cual; el backend abre una conexión por petición (`NullPool`) |
| `SUPABASE_SERVICE_ROLE_KEY` | Back | Solo si se usa Storage para los PDF |
| `WHATSAPP_*` | Back | Cloud API de Meta, ver [ADR 0002](decisiones/0002-whatsapp-cloud-api.md) |

Entornos: **local** (Supabase con Docker), **preview** (un deploy de Vercel por PR) y **producción** (rama `main`). Preview y producción usan el proyecto de Supabase en la nube; la configuración de Vercel y Supabase la administra Sergio.

## Decisiones pendientes

- **PDF del estado de cuenta** (HU11): generarlo en el backend con una librería pura de Python (`fpdf2` o `reportlab`) para poder reutilizarlo en el envío por WhatsApp.
- **WhatsApp**: decidido, Cloud API de Meta con plantillas *utility* para estados de cuenta y notificaciones de pedido ([ADR 0002](decisiones/0002-whatsapp-cloud-api.md)). Código en `backend/whatsapp/`.
