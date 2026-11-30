# Graph Report - Maga_Makeup_Management_Software  (2026-11-30)

## Corpus Check
- 128 files · ~41,895 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 5, .example 1, .toml 1)

## Summary
- 1061 nodes · 2384 edges · 66 communities (48 shown, 18 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 71 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0d366c37`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- error
- backend/auth.py
- reglas/pedido.py
- test_auth.py
- nuevo-pedido.tsx
- api.ts
- cn
- lista-pedidos.tsx
- Guía de diseño de la interfaz
- steps
- test_hu01_pedidos.py
- get_session
- registrar_pedido
- servicios/cartera.py
- buscar_cliente
- servicios/errores.py
- compilerOptions
- test_pedido.py
- tokens.py
- servicios/cartera.py
- components.json
- test_hu10_deudas.py
- Contexto del proyecto Maga Make Up
- devDependencies
- routers/auth.py
- test_hu01_clientes.py
- dependencies
- package.json
- servicios/pedidos.py
- Cómo trabajamos
- Reglas de negocio
- migrate.mjs
- _add_user
- CLAUDE.md
- scripts
- NuevoPedido
- test_security.py
- 0002 · WhatsApp con la Cloud API de Meta
- Cuándo usar cada una
- pull_request_template.md
- Arquitectura
- historia-usuario.md
- NNNN · Título corto de la decisión
- app/layout.tsx
- Backlog por sprint
- 0001 · Stack: Next.js + FastAPI + Supabase en un solo proyecto de Vercel
- 0003 · Inicio de sesión propio con número de documento y clave
- Maga Make Up · Gestión de pedidos y estados de cuenta
- proxy.ts
- vercel.json
- pnpm-workspace.yaml
- AGENTS.md
- .claude/CLAUDE.md
- requiere_cuota_inicial
- maga-makeup-api
- ChangePasswordRequest
- supabase@3.2.0

## God Nodes (most connected - your core abstractions)
1. `cn()` - 27 edges
2. `get_session()` - 24 edges
3. `User` - 22 edges
4. `_pedido()` - 21 edges
5. `NuevoPedido()` - 21 edges
6. `error()` - 19 edges
7. `_cambiar()` - 19 edges
8. `Base` - 17 edges
9. `update_password()` - 17 edges
10. `CurrentUser` - 17 edges

## Surprising Connections (you probably didn't know these)
- `Convenciones` --references--> `current_user()`  [INFERRED]
  CLAUDE.md → backend/auth.py
- `Stack y comandos` --references--> `current_user()`  [INFERRED]
  CLAUDE.md → backend/auth.py
- `Cartera: generación de la deuda (HU10)` --references--> `current_user()`  [INFERRED]
  docs/arquitectura.md → backend/auth.py
- `Despliegue en Vercel` --references--> `main()`  [INFERRED]
  docs/arquitectura.md → backend/scripts/create_user.py
- `Sprint 1 · 27 nov – 2 dic 2026` --references--> `al_cambiar_estado()`  [INFERRED]
  docs/backlog.md → backend/servicios/cartera.py

## Import Cycles
- None detected.

## Communities (66 total, 18 thin omitted)

### Community 0 - "error"
Cohesion: 0.12
Nodes (8): LineaNueva, PedidoNuevo, _uuid_obligatorio(), ProductoNuevo, entero_obligatorio(), error(), texto_obligatorio(), texto_opcional()

### Community 1 - "backend/auth.py"
Cohesion: 0.12
Nodes (8): current_user(), require_role(), session_user(), me(), Health, health(), CurrentUser, Autenticación y permisos

### Community 2 - "reglas/pedido.py"
Cohesion: 0.19
Nodes (8): agrupar_lineas(), calcular_total(), estado_pago_inicial(), LineaPedido, crear_pedido(), test_hu01_e1_contado_queda_pendiente_de_pago_y_credito_sin_estado_de_pago(), test_hu01_e1_producto_repetido_suma_cantidades(), test_hu01_e1_total_es_suma_de_cantidad_por_valor_unitario()

### Community 3 - "test_auth.py"
Cohesion: 0.29
Nodes (14): _login(), test_setup_login_document_with_letters_returns_422_with_message(), test_setup_login_empty_password_returns_422_with_message(), test_setup_login_five_failed_attempts_lock_for_15_minutes(), test_setup_login_inactive_user_cannot_log_in(), test_setup_login_logout_clears_the_cookie(), test_setup_login_me_returns_the_logged_in_user(), test_setup_login_me_without_cookie_returns_401() (+6 more)

### Community 4 - "nuevo-pedido.tsx"
Cohesion: 0.09
Nodes (36): Errores, FormularioCliente(), cambiar(), texto(), MENSAJES, Campo(), CampoMonto(), claseBoton (+28 more)

### Community 5 - "api.ts"
Cohesion: 0.10
Nodes (26): PanelLayout(), HomePage(), ApiStatus(), State, CurrentUserContext, SessionPanel(), SessionState, useCurrentUser() (+18 more)

### Community 6 - "cn"
Cohesion: 0.11
Nodes (24): nextConfig, lucide-react, next, react, ChangePasswordPage(), metadata, LoginPage(), metadata (+16 more)

### Community 7 - "lista-pedidos.tsx"
Cohesion: 0.10
Nodes (28): 7. Dinero, fechas y textos, CarteraPage(), metadata, metadata, PedidosPage(), Carga, ListaDeudas(), EstadoPedido() (+20 more)

### Community 8 - "Guía de diseño de la interfaz"
Cohesion: 0.08
Nodes (24): 10. Accesibilidad, 11. Movimiento, 12. Marca, 13. Lista de revisión antes de pedir review, 1. Principios, 2. Colores, 3. Tipografía, 4. Espaciado, radios y sombras (+16 more)

### Community 9 - "steps"
Cohesion: 0.10
Nodes (23): runs-on, steps, concurrency, cancel-in-progress, group, runs-on, steps, jobs (+15 more)

### Community 10 - "test_hu01_pedidos.py"
Cohesion: 0.27
Nodes (19): _campos(), _cuantos(), _pedido(), test_hu01_contado_desde_100000_si_se_guarda(), test_hu01_credito_desde_100000_aun_no_se_puede_guardar(), test_hu01_e1_consecutivos_crecen_de_uno_en_uno(), test_hu01_e1_credito_menor_a_100000_queda_registrado(), test_hu01_e1_domicilio_sin_direccion_usa_la_de_trabajo() (+11 more)

### Community 11 - "get_session"
Cohesion: 0.06
Nodes (18): get_session(), buscar_productos(), imagen_producto(), listar_proveedores(), registrar_producto(), ProductoSalida, ProveedorSalida, ErrorAlmacen (+10 more)

### Community 13 - "servicios/cartera.py"
Cohesion: 0.06
Nodes (30): Settings, Base, Cliente, Deuda, DetallePedido, Pedido, Producto, Proveedor (+22 more)

### Community 14 - "buscar_cliente"
Cohesion: 0.13
Nodes (6): buscar_cliente(), registrar_cliente(), ClienteNuevo, ClienteSalida, buscar_por_telefono(), crear_cliente()

### Community 15 - "servicios/errores.py"
Cohesion: 0.15
Nodes (3): registrar_manejadores(), Conflicto, ErrorCampo

### Community 16 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 17 - "test_pedido.py"
Cohesion: 0.16
Nodes (10): normalizar_telefono(), telefono_valido(), cuota_inicial_valida(), tipo_real_de_imagen(), vende_por_debajo_del_costo(), validar_telefono(), test_hu01_e4_telefono_se_normaliza_y_valida(), test_hu01_e5_aviso_cuando_se_vende_por_debajo_del_costo() (+2 more)

### Community 18 - "tokens.py"
Cohesion: 0.16
Nodes (7): logged_in_user(), get_settings(), create_token(), InvalidToken, password_fingerprint(), read_token(), _secret()

### Community 19 - "servicios/cartera.py"
Cohesion: 0.06
Nodes (33): genera_deuda(), momento_de_deuda(), saldo_cliente(), saldo_inicial(), envio_a_cargo_del_cliente(), envio_cargado_al_cliente(), deudas_de_cliente(), listar_deudas() (+25 more)

### Community 20 - "components.json"
Cohesion: 0.11
Nodes (17): aliases, components, hooks, lib, ui, utils, iconLibrary, rsc (+9 more)

### Community 21 - "test_hu10_deudas.py"
Cohesion: 0.25
Nodes (19): _cambiar(), _cuantas(), _pedido(), test_hu10_cliente_inexistente_responde_404(), test_hu10_deudas_exigen_sesion(), test_hu10_e1_credito_menor_100000_genera_deuda_al_entregar(), test_hu10_e1_credito_menor_100000_no_genera_deuda_antes_de_entregar(), test_hu10_e2_credito_desde_100000_genera_deuda_al_pagar_cuota() (+11 more)

### Community 22 - "Contexto del proyecto Maga Make Up"
Cohesion: 0.12
Nodes (17): 10. El equipo, 11. Fuentes y vigencia, 1. El negocio, 2. El problema, 3. La solución (modelo verbal de la solución), 4. Actores y roles, 5. Ciclo de vida de un pedido, 6. Reglas de negocio (+9 more)

### Community 23 - "devDependencies"
Cohesion: 0.14
Nodes (14): eslintConfig, devDependencies, concurrently@10.0.7, eslint@^9, eslint-config-next@16.4.6, tailwindcss@4.3.3, @types/node@^20, @types/react-dom@^19 (+6 more)

### Community 24 - "routers/auth.py"
Cohesion: 0.15
Nodes (16): to_current_user(), User, _field_error(), login(), logout(), _set_session_cookie(), update_password(), needs_rehash() (+8 more)

### Community 25 - "test_hu01_clientes.py"
Cohesion: 0.27
Nodes (10): _campos(), test_hu01_cliente_exige_nombre_y_direcciones(), test_hu01_clientes_exige_sesion(), test_hu01_e3_busca_cliente_existente_por_telefono_con_espacios(), test_hu01_e3_registra_cliente_nuevo_y_queda_disponible(), test_hu01_e3_telefono_inexistente_avisa_que_el_cliente_no_existe(), test_hu01_e4_cliente_sin_campo_telefono_no_se_guarda(), test_hu01_e4_cliente_sin_telefono_no_se_guarda() (+2 more)

### Community 26 - "dependencies"
Cohesion: 0.14
Nodes (14): dependencies, class-variance-authority@0.7.1, clsx@2.1.1, lucide-react@^1.73.0, next@16.4.6, react@19.3.0, react-dom@19.3.0, tailwind-merge@3.7.1 (+6 more)

### Community 27 - "package.json"
Cohesion: 0.15
Nodes (12): @tailwindcss/turbopack@4.3.3, @types/react@^19, typescript@^5, engines, node, name, packageManager, private (+4 more)

### Community 29 - "servicios/pedidos.py"
Cohesion: 0.32
Nodes (7): PedidoEnLista, PedidoSalida, a_lista(), a_salida(), _cliente(), listar_pedidos(), obtener_pedido()

### Community 30 - "Cómo trabajamos"
Cohesion: 0.13
Nodes (15): 1. Tomar una historia de usuario, 2. Ramas, 3. Commits, 4. Pull requests, 5. Base de datos, 6. Pruebas, 7. Trabajar con Claude, 8. Decisiones técnicas (+7 more)

### Community 31 - "Reglas de negocio"
Cohesion: 0.17
Nodes (12): Constantes, Generación de la deuda (HU10), Otras reglas de los criterios de aceptación, Reglas de negocio, RN01 · Autorización por monto, RN02 · Costo de envío en devoluciones, RN03 · Costo de envío regular, RN04 · Medios de pago (+4 more)

### Community 32 - "migrate.mjs"
Cohesion: 0.18
Nodes (7): postgres@3.4.9, postgres, databaseUrl, isManual, isVercel, MIGRATIONS_DIR, sql

### Community 33 - "_add_user"
Cohesion: 0.31
Nodes (10): _add_user(), _change(), _login(), owner_only_route(), test_setup_users_admin_passes_every_role_check(), test_setup_users_change_password_requires_a_session(), test_setup_users_changing_password_unlocks_the_system(), test_setup_users_invalid_new_password_returns_422_on_the_field() (+2 more)

### Community 34 - "CLAUDE.md"
Cohesion: 0.18
Nodes (10): Al terminar, Antes de escribir código, Convenciones, Dónde va cada cosa, El proyecto, graphify, Límites, Skills y herramientas (+2 more)

### Community 35 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, db:migrate, dev, dev:api, dev:next, lint, start (+1 more)

### Community 36 - "NuevoPedido"
Cohesion: 0.31
Nodes (7): ControlSegmentado(), NuevoPedido(), buscarCliente(), cerrar(), elegirCliente(), guardar(), reiniciar()

### Community 37 - "test_security.py"
Cohesion: 0.12
Nodes (11): get_engine(), normalize_url(), main(), is_valid_document(), normalize_document(), hash_password(), test_setup_users_migration_creates_three_accounts_with_temporary_password(), test_setup_db_supabase_url_uses_psycopg() (+3 more)

### Community 38 - "0002 · WhatsApp con la Cloud API de Meta"
Cohesion: 0.25
Nodes (8): 0002 · WhatsApp con la Cloud API de Meta, Alternativas consideradas, Consecuencias, Contexto, Cómo funciona, Decisión, Plantillas propuestas (borrador, a aprobar en Meta), Variables de entorno (solo backend)

### Community 39 - "Cuándo usar cada una"
Cohesion: 0.25
Nodes (8): Construir la interfaz, Cuándo usar cada una, Documentar, entregar y operar, Herramientas del repositorio que no son skills, Planear y diseñar, Revisar y depurar, Skills de Claude para este proyecto, WhatsApp (Cloud API de Meta)

### Community 40 - "pull_request_template.md"
Cohesion: 0.25
Nodes (7): Base de datos, Capturas o video, Checklist, Escenarios de aceptación, Historia de usuario, Notas para quien revisa, Qué cambia

### Community 41 - "Arquitectura"
Cohesion: 0.18
Nodes (11): Arquitectura, Cartera: generación de la deuda (HU10), Decisiones pendientes, Despliegue en Vercel, Enrutamiento, Entornos y variables, Estados del pedido, Estructura de carpetas (+3 more)

### Community 42 - "historia-usuario.md"
Cohesion: 0.29
Nodes (6): Depende de, E1 · Título, Escenarios de aceptación, Historia, Notas técnicas, Reglas de negocio relacionadas

### Community 43 - "NNNN · Título corto de la decisión"
Cohesion: 0.33
Nodes (5): Alternativas consideradas, Consecuencias, Contexto, Decisión, NNNN · Título corto de la decisión

### Community 44 - "app/layout.tsx"
Cohesion: 0.33
Nodes (3): lora, metadata, poppins

### Community 45 - "Backlog por sprint"
Cohesion: 0.40
Nodes (5): Backlog por sprint, Fuera del backlog actual, Sprint 1 · 27 nov – 2 dic 2026, Sprint 2 · 3 – 9 dic 2026, Sprint 3 · 10 – 15 dic 2026

### Community 46 - "0001 · Stack: Next.js + FastAPI + Supabase en un solo proyecto de Vercel"
Cohesion: 0.40
Nodes (5): 0001 · Stack: Next.js + FastAPI + Supabase en un solo proyecto de Vercel, Alternativas consideradas, Consecuencias, Contexto, Decisión

### Community 47 - "0003 · Inicio de sesión propio con número de documento y clave"
Cohesion: 0.40
Nodes (5): 0003 · Inicio de sesión propio con número de documento y clave, Alternativas consideradas, Consecuencias, Contexto, Decisión

### Community 48 - "Maga Make Up · Gestión de pedidos y estados de cuenta"
Cohesion: 0.40
Nodes (5): Documentación, Maga Make Up · Gestión de pedidos y estados de cuenta, Puesta en marcha local, Roles del sistema, Stack

### Community 50 - "vercel.json"
Cohesion: 0.50
Nodes (3): framework, rewrites, $schema

## Knowledge Gaps
- **3 isolated node(s):** `maga-makeup-api`, `ADR-0003`, `ADR-0003`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 421 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Guía de diseño de la interfaz` connect `Guía de diseño de la interfaz` to `README.md`, `lista-pedidos.tsx`?**
  _High betweenness centrality (0.309) - this node is a cross-community bridge._
- **What connects `maga-makeup-api`, `ADR-0003`, `ADR-0003` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `error` be split into smaller, more focused modules?**
  _Cohesion score 0.12195121951219512 - nodes in this community are weakly interconnected._
- **Why does `7. Dinero, fechas y textos` connect `lista-pedidos.tsx` to `Guía de diseño de la interfaz`?**
  _High betweenness centrality (0.293) - this node is a cross-community bridge._
- **Should `backend/auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12096774193548387 - nodes in this community are weakly interconnected._
- **Should `nuevo-pedido.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.08985200845665962 - nodes in this community are weakly interconnected._
- **Should `api.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.09848484848484848 - nodes in this community are weakly interconnected._