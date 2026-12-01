# Graph Report - maga_makeup_management_software  (2026-12-01)

## Corpus Check
- 141 files · ~52,400 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 5, .example 1, .toml 1)

## Summary
- 1313 nodes · 3154 edges · 76 communities (57 shown, 19 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 92 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c04e710c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- schemas/pedidos.py
- backend/auth.py
- routers/demo.py
- test_auth.py
- api.ts
- nuevo-pedido.tsx
- cn
- lista-pedidos.tsx
- Guía de diseño de la interfaz
- steps
- test_hu01_pedidos.py
- ErrorAlmacen
- servicios/demo.py
- registrar_pedido
- test_hu03_calcular_total.py
- ErrorCampo
- compilerOptions
- servicios/productos.py
- servicios/cartera.py
- test_hu11_estado_cuenta.py
- components.json
- modelos/__init__.py
- Contexto del proyecto Maga Make Up
- devDependencies
- session-panel.tsx
- test_hu01_clientes.py
- dependencies
- package.json
- requiere_cuota_inicial
- Cómo trabajamos
- Reglas de negocio
- migrate.mjs
- test_pedido.py
- CLAUDE.md
- scripts
- estado-cuenta.tsx
- servicios/auth.py
- 0002 · WhatsApp con la Cloud API de Meta
- Cuándo usar cada una
- pull_request_template.md
- servicios/auth.py
- historia-usuario.md
- NNNN · Título corto de la decisión
- app/layout.tsx
- Backlog por sprint
- 0001 · Stack: Next.js + FastAPI + Supabase en un solo proyecto de Vercel
- 0003 · Inicio de sesión propio con número de documento y clave
- Maga Make Up · Gestión de pedidos y estados de cuenta
- lista-deudas.tsx
- vercel.json
- pnpm-workspace.yaml
- AGENTS.md
- .claude/CLAUDE.md
- servicios/pedidos.py
- maga-makeup-api
- reglas/pedido.py
- routers/cartera.py
- test_initial_users.py
- backend/auth.py
- crear_pedido
- routers/clientes.py
- owner_only_route
- ChangePasswordRequest
- supabase@3.2.0
- NuevoPedido
- proxy.ts

## God Nodes (most connected - your core abstractions)
1. `cn()` - 36 edges
2. `get_session()` - 32 edges
3. `User` - 22 edges
4. `NuevoPedido()` - 22 edges
5. `_pedido()` - 21 edges
6. `error()` - 21 edges
7. `react` - 20 edges
8. `_cambiar()` - 19 edges
9. `lucide-react` - 19 edges
10. `CurrentUser` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Despliegue en Vercel` --references--> `main()`  [INFERRED]
  docs/arquitectura.md → backend/scripts/create_user.py
- `Cartera: generación de la deuda (HU10)` --references--> `current_user()`  [INFERRED]
  docs/arquitectura.md → backend/auth.py
- `Convenciones` --references--> `current_user()`  [INFERRED]
  CLAUDE.md → backend/auth.py
- `Stack y comandos` --references--> `current_user()`  [INFERRED]
  CLAUDE.md → backend/auth.py
- `Sprint 1 · 27 nov – 2 dic 2026` --references--> `al_cambiar_estado()`  [INFERRED]
  docs/backlog.md → backend/servicios/cartera.py

## Import Cycles
- None detected.

## Communities (76 total, 19 thin omitted)

### Community 0 - "schemas/pedidos.py"
Cohesion: 0.07
Nodes (14): normalizar_telefono(), telefono_valido(), ClienteNuevo, validar_telefono(), _uuid_obligatorio(), ProductoNuevo, entero_obligatorio(), error() (+6 more)

### Community 1 - "backend/auth.py"
Cohesion: 0.16
Nodes (11): logged_in_user(), session_user(), to_current_user(), User, _field_error(), login(), logout(), me() (+3 more)

### Community 2 - "routers/demo.py"
Cohesion: 0.14
Nodes (7): borrar_demo(), cargar_demo(), estado_demo(), _resumen(), DemoBorrada, DemoCargada, EstadoDemo

### Community 3 - "test_auth.py"
Cohesion: 0.07
Nodes (32): require_role(), get_settings(), Settings, create_token(), InvalidToken, password_fingerprint(), read_token(), _secret() (+24 more)

### Community 4 - "api.ts"
Cohesion: 0.10
Nodes (22): TEXTOS, TONOS, Abono, ApiError, Archivo, CompraEstadoCuenta, DemoBorrada, DemoCargada (+14 more)

### Community 5 - "nuevo-pedido.tsx"
Cohesion: 0.08
Nodes (35): Errores, FormularioCliente(), cambiar(), texto(), MENSAJES, Campo(), CampoMonto(), claseBoton (+27 more)

### Community 6 - "cn"
Cohesion: 0.13
Nodes (20): react, ChangePasswordPage(), metadata, LoginPage(), metadata, ChangePasswordForm(), Errors, MESSAGES (+12 more)

### Community 7 - "lista-pedidos.tsx"
Cohesion: 0.17
Nodes (14): metadata, PedidosPage(), ESTADOS, nombreEstado(), Tono, TONOS, Carga, Chip() (+6 more)

### Community 8 - "Guía de diseño de la interfaz"
Cohesion: 0.08
Nodes (25): 10. Accesibilidad, 11. Movimiento, 12. Marca, 13. Lista de revisión antes de pedir review, 1. Principios, 2. Colores, 3. Tipografía, 4. Espaciado, radios y sombras (+17 more)

### Community 9 - "steps"
Cohesion: 0.10
Nodes (23): runs-on, steps, concurrency, cancel-in-progress, group, runs-on, steps, jobs (+15 more)

### Community 10 - "test_hu01_pedidos.py"
Cohesion: 0.27
Nodes (18): _campos(), _cuantos(), _pedido(), test_hu01_contado_desde_100000_si_se_guarda(), test_hu01_e1_consecutivos_crecen_de_uno_en_uno(), test_hu01_e1_credito_menor_a_100000_queda_registrado(), test_hu01_e1_domicilio_sin_direccion_usa_la_de_trabajo(), test_hu01_e1_pedido_de_contado_queda_registrado_con_consecutivo() (+10 more)

### Community 11 - "ErrorAlmacen"
Cohesion: 0.13
Nodes (4): ErrorAlmacen, AlmacenLocal, AlmacenSupabase, get_almacen_imagenes()

### Community 12 - "servicios/demo.py"
Cohesion: 0.15
Nodes (9): cargar_demo(), ClienteCargado, _ClienteDemo, demo_cargada(), _imagen_png(), _PedidoDemo, _ProductoDemo, ResultadoBorrado (+1 more)

### Community 13 - "registrar_pedido"
Cohesion: 0.19
Nodes (4): calcular_pedido(), listar_pedidos(), registrar_pedido(), listar_pedidos()

### Community 14 - "test_hu03_calcular_total.py"
Cohesion: 0.30
Nodes (15): _calcular(), _campos(), _linea(), test_hu03_calculo_no_guarda_nada(), test_hu03_calculo_requiere_sesion(), test_hu03_calculo_valida_productos_y_cantidades(), test_hu03_e1_producto_repetido_suma_sus_cantidades(), test_hu03_e1_total_es_suma_de_cantidad_por_valor_unitario() (+7 more)

### Community 15 - "ErrorCampo"
Cohesion: 0.15
Nodes (4): registrar_manejadores(), Conflicto, ErrorCampo, NoEncontrado

### Community 16 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 17 - "servicios/productos.py"
Cohesion: 0.09
Nodes (15): tipo_real_de_imagen(), buscar_productos(), imagen_producto(), listar_proveedores(), registrar_producto(), ProductoSalida, ProveedorSalida, borrar_demo() (+7 more)

### Community 18 - "servicios/cartera.py"
Cohesion: 0.06
Nodes (41): genera_deuda(), momento_de_deuda(), saldo_cliente(), saldo_inicial(), situacion_estado_cuenta(), valor_compra(), envio_a_cargo_del_cliente(), envio_cargado_al_cliente() (+33 more)

### Community 19 - "test_hu11_estado_cuenta.py"
Cohesion: 0.06
Nodes (62): CompraEstadoCuenta, EstadoCuenta, _alto_texto(), _compra(), _dato(), _Documento, _en_colombia(), _encabezado() (+54 more)

### Community 20 - "components.json"
Cohesion: 0.11
Nodes (17): aliases, components, hooks, lib, ui, utils, iconLibrary, rsc (+9 more)

### Community 21 - "modelos/__init__.py"
Cohesion: 0.06
Nodes (48): Base, Cliente, Deuda, DetallePedido, Pedido, Producto, Proveedor, almacen() (+40 more)

### Community 22 - "Contexto del proyecto Maga Make Up"
Cohesion: 0.12
Nodes (17): 10. El equipo, 11. Fuentes y vigencia, 1. El negocio, 2. El problema, 3. La solución (modelo verbal de la solución), 4. Actores y roles, 5. Ciclo de vida de un pedido, 6. Reglas de negocio (+9 more)

### Community 23 - "devDependencies"
Cohesion: 0.14
Nodes (14): eslintConfig, devDependencies, concurrently@10.0.7, eslint@^9, eslint-config-next@16.4.6, tailwindcss@4.3.3, @types/node@^20, @types/react-dom@^19 (+6 more)

### Community 24 - "session-panel.tsx"
Cohesion: 0.11
Nodes (21): lucide-react, PanelLayout(), HomePage(), ApiStatus(), State, Accion, Carga, DemoSprint1() (+13 more)

### Community 25 - "test_hu01_clientes.py"
Cohesion: 0.27
Nodes (10): _campos(), test_hu01_cliente_exige_nombre_y_direcciones(), test_hu01_clientes_exige_sesion(), test_hu01_e3_busca_cliente_existente_por_telefono_con_espacios(), test_hu01_e3_registra_cliente_nuevo_y_queda_disponible(), test_hu01_e3_telefono_inexistente_avisa_que_el_cliente_no_existe(), test_hu01_e4_cliente_sin_campo_telefono_no_se_guarda(), test_hu01_e4_cliente_sin_telefono_no_se_guarda() (+2 more)

### Community 26 - "dependencies"
Cohesion: 0.14
Nodes (14): dependencies, class-variance-authority@0.7.1, clsx@2.1.1, lucide-react@^1.73.0, next@16.4.6, react@19.3.0, react-dom@19.3.0, tailwind-merge@3.7.1 (+6 more)

### Community 27 - "package.json"
Cohesion: 0.15
Nodes (12): @tailwindcss/turbopack@4.3.3, @types/react@^19, typescript@^5, engines, node, name, packageManager, private (+4 more)

### Community 29 - "requiere_cuota_inicial"
Cohesion: 0.25
Nodes (9): estado_inicial(), requiere_cuota_inicial(), test_hu03_e3_credito_desde_100000_requiere_cuota(), test_hu03_e4_contado_o_credito_menor_a_100000_no_requiere_cuota(), test_rn01_credito_desde_100000_inclusive_requiere_cuota(), Calcular total (HU03), Cartera: generación de la deuda (HU10), Modelo de datos (propuesta inicial) (+1 more)

### Community 30 - "Cómo trabajamos"
Cohesion: 0.13
Nodes (15): 1. Tomar una historia de usuario, 2. Ramas, 3. Commits, 4. Pull requests, 5. Base de datos, 6. Pruebas, 7. Trabajar con Claude, 8. Decisiones técnicas (+7 more)

### Community 31 - "Reglas de negocio"
Cohesion: 0.17
Nodes (12): Constantes, Generación de la deuda (HU10), Otras reglas de los criterios de aceptación, Reglas de negocio, RN01 · Autorización por monto, RN02 · Costo de envío en devoluciones, RN03 · Costo de envío regular, RN04 · Medios de pago (+4 more)

### Community 32 - "migrate.mjs"
Cohesion: 0.18
Nodes (7): postgres@3.4.9, postgres, databaseUrl, isManual, isVercel, MIGRATIONS_DIR, sql

### Community 33 - "test_pedido.py"
Cohesion: 0.15
Nodes (13): calcular_total(), cuota_inicial_valida(), estado_pago_inicial(), LineaPedido, vende_por_debajo_del_costo(), _crear_pedido(), test_hu01_e1_contado_queda_pendiente_de_pago_y_credito_sin_estado_de_pago(), test_hu01_e1_total_es_suma_de_cantidad_por_valor_unitario() (+5 more)

### Community 34 - "CLAUDE.md"
Cohesion: 0.18
Nodes (10): Al terminar, Antes de escribir código, Convenciones, Dónde va cada cosa, El proyecto, graphify, Límites, Skills y herramientas (+2 more)

### Community 35 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, db:migrate, dev, dev:api, dev:next, lint, start (+1 more)

### Community 36 - "estado-cuenta.tsx"
Cohesion: 0.18
Nodes (18): EstadoCuentaPage(), instant, metadata, Aviso(), Carga, Compra(), Contenido(), EsqueletoEstadoCuenta() (+10 more)

### Community 37 - "servicios/auth.py"
Cohesion: 0.14
Nodes (9): get_engine(), normalize_url(), main(), is_valid_document(), normalize_document(), hash_password(), test_setup_db_supabase_url_uses_psycopg(), test_setup_login_document_is_5_to_12_digits() (+1 more)

### Community 38 - "0002 · WhatsApp con la Cloud API de Meta"
Cohesion: 0.25
Nodes (8): 0002 · WhatsApp con la Cloud API de Meta, Alternativas consideradas, Consecuencias, Contexto, Cómo funciona, Decisión, Plantillas propuestas (borrador, a aprobar en Meta), Variables de entorno (solo backend)

### Community 39 - "Cuándo usar cada una"
Cohesion: 0.25
Nodes (8): Construir la interfaz, Cuándo usar cada una, Documentar, entregar y operar, Herramientas del repositorio que no son skills, Planear y diseñar, Revisar y depurar, Skills de Claude para este proyecto, WhatsApp (Cloud API de Meta)

### Community 40 - "pull_request_template.md"
Cohesion: 0.25
Nodes (7): Base de datos, Capturas o video, Checklist, Escenarios de aceptación, Historia de usuario, Notas para quien revisa, Qué cambia

### Community 41 - "servicios/auth.py"
Cohesion: 0.20
Nodes (11): needs_rehash(), verify_password(), _as_utc(), authenticate(), change_password(), InvalidCredentials, SamePassword, UserLocked (+3 more)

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

### Community 49 - "lista-deudas.tsx"
Cohesion: 0.14
Nodes (17): nextConfig, next, CarteraPage(), metadata, BuscarCliente(), Busqueda, Carga, ListaDeudas() (+9 more)

### Community 50 - "vercel.json"
Cohesion: 0.50
Nodes (3): framework, rewrites, $schema

### Community 55 - "servicios/pedidos.py"
Cohesion: 0.20
Nodes (13): CalculoPedido, ClienteResumen, LineaCalculada, LineaNueva, LineaSalida, PedidoEnLista, PedidoNuevo, PedidoParaCalcular (+5 more)

### Community 65 - "routers/cartera.py"
Cohesion: 0.18
Nodes (5): get_session(), deudas_de_cliente(), estado_de_cuenta(), estado_de_cuenta_pdf(), listar_deudas()

### Community 66 - "test_initial_users.py"
Cohesion: 0.43
Nodes (9): _add_user(), _change(), _login(), test_setup_users_admin_passes_every_role_check(), test_setup_users_change_password_requires_a_session(), test_setup_users_changing_password_unlocks_the_system(), test_setup_users_invalid_new_password_returns_422_on_the_field(), test_setup_users_temporary_password_only_allows_me_and_change() (+1 more)

### Community 67 - "backend/auth.py"
Cohesion: 0.16
Nodes (3): current_user(), Health, health()

### Community 68 - "crear_pedido"
Cohesion: 0.47
Nodes (3): calcular_pedido(), crear_pedido(), _lineas_con_precio()

### Community 70 - "routers/clientes.py"
Cohesion: 0.20
Nodes (4): buscar_cliente(), buscar_clientes(), registrar_cliente(), ClienteSalida

### Community 75 - "NuevoPedido"
Cohesion: 0.31
Nodes (7): ControlSegmentado(), NuevoPedido(), buscarCliente(), cerrar(), elegirCliente(), guardar(), reiniciar()

## Knowledge Gaps
- **3 isolated node(s):** `ADR-0003`, `ADR-0003`, `maga-makeup-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 494 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Guía de diseño de la interfaz` connect `Guía de diseño de la interfaz` to `README.md`?**
  _High betweenness centrality (0.340) - this node is a cross-community bridge._
- **What connects `ADR-0003`, `ADR-0003`, `maga-makeup-api` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `schemas/pedidos.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06672519754170325 - nodes in this community are weakly interconnected._
- **Why does `formatearFechaHora()` connect `estado-cuenta.tsx` to `Guía de diseño de la interfaz`, `lista-deudas.tsx`, `lista-pedidos.tsx`?**
  _High betweenness centrality (0.308) - this node is a cross-community bridge._
- **Should `routers/demo.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1383399209486166 - nodes in this community are weakly interconnected._
- **Why does `7. Dinero, fechas y textos` connect `Guía de diseño de la interfaz` to `estado-cuenta.tsx`?**
  _High betweenness centrality (0.306) - this node is a cross-community bridge._
- **Should `test_auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07013574660633484 - nodes in this community are weakly interconnected._