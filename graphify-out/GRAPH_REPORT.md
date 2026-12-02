# Graph Report - Maga_Makeup_Management_Software  (2026-12-02)

## Corpus Check
- 148 files · ~57,261 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 5, .mdc 1, .example 1)

## Summary
- 1385 nodes · 3295 edges · 79 communities (63 shown, 16 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 112 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `dda2e8ca`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- routers/clientes.py
- routers/auth.py
- servicios/pedidos.py
- servicios/auth.py
- nuevo-pedido.tsx
- api.ts
- cn
- lista-deudas.tsx
- Guía de diseño de la interfaz
- steps
- test_hu01_pedidos.py
- routers/productos.py
- test_hu11_estado_cuenta.py
- test_auth.py
- test_hu03_calcular_total.py
- db
- compilerOptions
- routers/cartera.py
- routers/demo.py
- test_cartera.py
- components.json
- modelos/__init__.py
- Contexto del proyecto Maga Make Up
- package.json
- demo-sprint1.tsx
- test_hu10_deudas.py
- dependencies
- engines
- servicios/cartera.py
- Cómo trabajamos
- Reglas de negocio
- db-reset.mjs
- eslint.config.mjs
- CLAUDE.md
- scripts
- estado-cuenta.tsx
- test_security.py
- 0002 · WhatsApp con la Cloud API de Meta
- Cuándo usar cada una
- pull_request_template.md
- lista-pedidos.tsx
- historia-usuario.md
- NNNN · Título corto de la decisión
- app/layout.tsx
- tokens.py
- 0001 · Stack: Next.js + FastAPI + Supabase en un solo proyecto de Vercel
- 0003 · Inicio de sesión propio con número de documento y clave
- Maga Make Up · Gestión de pedidos y estados de cuenta
- Instrucciones para GitHub Copilot
- vercel.json
- pnpm-workspace.yaml
- AGENTS.md · Reglas para agentes de IA
- .claude/CLAUDE.md
- ErrorAlmacen
- maga-makeup-api
- servicios/errores.py
- test_hu01_clientes.py
- Reglas para Windsurf
- servicios/productos.py
- AlmacenImagenes
- ChangePasswordRequest
- GEMINI.md · Reglas para Gemini
- require_role
- Backlog por sprint
- servicios/demo.py
- get_session
- test_initial_users.py
- NuevoPedido
- proxy.ts

## God Nodes (most connected - your core abstractions)
1. `cn()` - 36 edges
2. `get_session()` - 32 edges
3. `User` - 25 edges
4. `Cliente` - 23 edges
5. `NuevoPedido()` - 22 edges
6. `error()` - 21 edges
7. `_pedido()` - 21 edges
8. `current_user()` - 20 edges
9. `Pedido` - 20 edges
10. `Producto` - 20 edges

## Surprising Connections (you probably didn't know these)
- `6. Convenciones del código` --references--> `current_user()`  [INFERRED]
  AGENTS.md → backend/auth.py
- `Convenciones` --references--> `current_user()`  [INFERRED]
  CLAUDE.md → backend/auth.py
- `Stack y comandos` --references--> `current_user()`  [INFERRED]
  CLAUDE.md → backend/auth.py
- `Cartera: generación de la deuda (HU10)` --references--> `current_user()`  [INFERRED]
  docs/arquitectura.md → backend/auth.py
- `6. Convenciones del código` --references--> `current_user()`  [INFERRED]
  GEMINI.md → backend/auth.py

## Import Cycles
- None detected.

## Communities (79 total, 16 thin omitted)

### Community 0 - "routers/clientes.py"
Cohesion: 0.05
Nodes (21): normalizar_telefono(), telefono_valido(), buscar_cliente(), buscar_clientes(), registrar_cliente(), ClienteNuevo, ClienteSalida, validar_telefono() (+13 more)

### Community 1 - "routers/auth.py"
Cohesion: 0.17
Nodes (11): current_user(), session_user(), to_current_user(), User, _field_error(), login(), logout(), me() (+3 more)

### Community 2 - "servicios/pedidos.py"
Cohesion: 0.17
Nodes (15): CalculoPedido, ClienteResumen, LineaCalculada, LineaNueva, LineaSalida, PedidoEnLista, PedidoSalida, a_lista() (+7 more)

### Community 3 - "servicios/auth.py"
Cohesion: 0.17
Nodes (12): hash_password(), needs_rehash(), verify_password(), _as_utc(), authenticate(), change_password(), InvalidCredentials, SamePassword (+4 more)

### Community 4 - "nuevo-pedido.tsx"
Cohesion: 0.08
Nodes (35): Errores, FormularioCliente(), cambiar(), texto(), MENSAJES, Campo(), CampoMonto(), claseBoton (+27 more)

### Community 5 - "api.ts"
Cohesion: 0.10
Nodes (22): TEXTOS, TONOS, Abono, ApiError, Archivo, CompraEstadoCuenta, DemoBorrada, DemoCargada (+14 more)

### Community 6 - "cn"
Cohesion: 0.13
Nodes (20): react, ChangePasswordPage(), metadata, LoginPage(), metadata, ChangePasswordForm(), Errors, MESSAGES (+12 more)

### Community 7 - "lista-deudas.tsx"
Cohesion: 0.14
Nodes (17): nextConfig, next, CarteraPage(), metadata, BuscarCliente(), Busqueda, Carga, ListaDeudas() (+9 more)

### Community 8 - "Guía de diseño de la interfaz"
Cohesion: 0.08
Nodes (25): 10. Accesibilidad, 11. Movimiento, 12. Marca, 13. Lista de revisión antes de pedir review, 1. Principios, 2. Colores, 3. Tipografía, 4. Espaciado, radios y sombras (+17 more)

### Community 9 - "steps"
Cohesion: 0.10
Nodes (23): runs-on, steps, concurrency, cancel-in-progress, group, runs-on, steps, jobs (+15 more)

### Community 10 - "test_hu01_pedidos.py"
Cohesion: 0.27
Nodes (18): _campos(), _cuantos(), _pedido(), test_hu01_contado_desde_100000_si_se_guarda(), test_hu01_e1_consecutivos_crecen_de_uno_en_uno(), test_hu01_e1_credito_menor_a_100000_queda_registrado(), test_hu01_e1_domicilio_sin_direccion_usa_la_de_trabajo(), test_hu01_e1_pedido_de_contado_queda_registrado_con_consecutivo() (+10 more)

### Community 11 - "routers/productos.py"
Cohesion: 0.20
Nodes (5): buscar_productos(), listar_proveedores(), registrar_producto(), ProductoSalida, ProveedorSalida

### Community 12 - "test_hu11_estado_cuenta.py"
Cohesion: 0.08
Nodes (47): _alto_texto(), _compra(), _dato(), _Documento, _en_colombia(), _encabezado(), _fila_valor(), formatear_fecha() (+39 more)

### Community 13 - "test_auth.py"
Cohesion: 0.29
Nodes (14): _login(), test_setup_login_document_with_letters_returns_422_with_message(), test_setup_login_empty_password_returns_422_with_message(), test_setup_login_five_failed_attempts_lock_for_15_minutes(), test_setup_login_inactive_user_cannot_log_in(), test_setup_login_logout_clears_the_cookie(), test_setup_login_me_returns_the_logged_in_user(), test_setup_login_me_without_cookie_returns_401() (+6 more)

### Community 14 - "test_hu03_calcular_total.py"
Cohesion: 0.30
Nodes (15): _calcular(), _campos(), _linea(), test_hu03_calculo_no_guarda_nada(), test_hu03_calculo_requiere_sesion(), test_hu03_calculo_valida_productos_y_cantidades(), test_hu03_e1_producto_repetido_suma_sus_cantidades(), test_hu03_e1_total_es_suma_de_cantidad_por_valor_unitario() (+7 more)

### Community 15 - "db"
Cohesion: 0.12
Nodes (16): environment, healthcheck, image, ports, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+8 more)

### Community 16 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 17 - "routers/cartera.py"
Cohesion: 0.12
Nodes (10): deudas_de_cliente(), estado_de_cuenta(), estado_de_cuenta_pdf(), listar_deudas(), AbonoSalida, DeudaEnLista, DeudasCliente, EstadoCuenta (+2 more)

### Community 18 - "routers/demo.py"
Cohesion: 0.14
Nodes (7): borrar_demo(), cargar_demo(), estado_demo(), _resumen(), DemoBorrada, DemoCargada, EstadoDemo

### Community 19 - "test_cartera.py"
Cohesion: 0.10
Nodes (22): genera_deuda(), momento_de_deuda(), saldo_cliente(), saldo_inicial(), situacion_estado_cuenta(), valor_compra(), envio_a_cargo_del_cliente(), envio_cargado_al_cliente() (+14 more)

### Community 20 - "components.json"
Cohesion: 0.11
Nodes (17): aliases, components, hooks, lib, ui, utils, iconLibrary, rsc (+9 more)

### Community 21 - "modelos/__init__.py"
Cohesion: 0.05
Nodes (44): Settings, Base, Cliente, Deuda, DetallePedido, Pedido, Producto, Proveedor (+36 more)

### Community 22 - "Contexto del proyecto Maga Make Up"
Cohesion: 0.12
Nodes (17): 10. El equipo, 11. Fuentes y vigencia, 1. El negocio, 2. El problema, 3. La solución (modelo verbal de la solución), 4. Actores y roles, 5. Ciclo de vida de un pedido, 6. Reglas de negocio (+9 more)

### Community 23 - "package.json"
Cohesion: 0.14
Nodes (19): devDependencies, concurrently@10.0.7, tailwindcss@4.3.3, @tailwindcss/turbopack@4.3.3, @types/node@^20, @types/react@^19, @types/react-dom@^19, typescript@^5 (+11 more)

### Community 24 - "demo-sprint1.tsx"
Cohesion: 0.11
Nodes (21): lucide-react, PanelLayout(), HomePage(), ApiStatus(), State, Accion, Carga, DemoSprint1() (+13 more)

### Community 25 - "test_hu10_deudas.py"
Cohesion: 0.25
Nodes (19): _cambiar(), _cuantas(), _pedido(), test_hu10_cliente_inexistente_responde_404(), test_hu10_deudas_exigen_sesion(), test_hu10_e1_credito_menor_100000_genera_deuda_al_entregar(), test_hu10_e1_credito_menor_100000_no_genera_deuda_antes_de_entregar(), test_hu10_e2_credito_desde_100000_genera_deuda_al_pagar_cuota() (+11 more)

### Community 26 - "dependencies"
Cohesion: 0.14
Nodes (14): dependencies, class-variance-authority@0.7.1, clsx@2.1.1, lucide-react@^1.73.0, next@16.4.6, react@19.3.0, react-dom@19.3.0, tailwind-merge@3.7.1 (+6 more)

### Community 29 - "servicios/cartera.py"
Cohesion: 0.14
Nodes (17): CompraEstadoCuenta, DeudaSalida, a_salida(), al_cambiar_estado(), cargar_envio_a_deuda(), _cliente(), _cliente_y_deudas(), _compra() (+9 more)

### Community 30 - "Cómo trabajamos"
Cohesion: 0.13
Nodes (15): 1. Tomar una historia de usuario, 2. Ramas, 3. Commits, 4. Pull requests, 5. Base de datos, 6. Pruebas, 7. Trabajar con Claude, 8. Decisiones técnicas (+7 more)

### Community 31 - "Reglas de negocio"
Cohesion: 0.17
Nodes (12): Constantes, Generación de la deuda (HU10), Otras reglas de los criterios de aceptación, Reglas de negocio, RN01 · Autorización por monto, RN02 · Costo de envío en devoluciones, RN03 · Costo de envío regular, RN04 · Medios de pago (+4 more)

### Community 32 - "db-reset.mjs"
Cohesion: 0.11
Nodes (15): postgres@3.4.9, postgres, file, stamp, databaseUrl, LOCAL_HOSTS, migrate, ROOT (+7 more)

### Community 33 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9, eslint-config-next@16.4.6, eslint, eslint-config-next

### Community 34 - "CLAUDE.md"
Cohesion: 0.17
Nodes (11): Al terminar, Antes de escribir código, Convenciones, Dónde va cada cosa, El proyecto, graphify, Límites, Seguridad: `main` es producción (obligatorio) (+3 more)

### Community 35 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, build, db:down, db:migrate, db:new, db:reset, db:up, dev (+5 more)

### Community 36 - "estado-cuenta.tsx"
Cohesion: 0.18
Nodes (18): EstadoCuentaPage(), instant, metadata, Aviso(), Carga, Compra(), Contenido(), EsqueletoEstadoCuenta() (+10 more)

### Community 37 - "test_security.py"
Cohesion: 0.17
Nodes (8): get_engine(), normalize_url(), main(), is_valid_document(), normalize_document(), test_setup_db_supabase_url_uses_psycopg(), test_setup_login_document_is_5_to_12_digits(), test_setup_login_document_is_stripped_of_dots_and_spaces()

### Community 38 - "0002 · WhatsApp con la Cloud API de Meta"
Cohesion: 0.25
Nodes (8): 0002 · WhatsApp con la Cloud API de Meta, Alternativas consideradas, Consecuencias, Contexto, Cómo funciona, Decisión, Plantillas propuestas (borrador, a aprobar en Meta), Variables de entorno (solo backend)

### Community 39 - "Cuándo usar cada una"
Cohesion: 0.25
Nodes (8): Construir la interfaz, Cuándo usar cada una, Documentar, entregar y operar, Herramientas del repositorio que no son skills, Planear y diseñar, Revisar y depurar, Skills de Claude para este proyecto, WhatsApp (Cloud API de Meta)

### Community 40 - "pull_request_template.md"
Cohesion: 0.25
Nodes (7): Base de datos, Capturas o video, Checklist, Escenarios de aceptación, Historia de usuario, Notas para quien revisa, Qué cambia

### Community 41 - "lista-pedidos.tsx"
Cohesion: 0.17
Nodes (14): metadata, PedidosPage(), ESTADOS, nombreEstado(), Tono, TONOS, Carga, Chip() (+6 more)

### Community 42 - "historia-usuario.md"
Cohesion: 0.29
Nodes (6): Depende de, E1 · Título, Escenarios de aceptación, Historia, Notas técnicas, Reglas de negocio relacionadas

### Community 43 - "NNNN · Título corto de la decisión"
Cohesion: 0.33
Nodes (5): Alternativas consideradas, Consecuencias, Contexto, Decisión, NNNN · Título corto de la decisión

### Community 44 - "app/layout.tsx"
Cohesion: 0.33
Nodes (3): lora, metadata, poppins

### Community 45 - "tokens.py"
Cohesion: 0.16
Nodes (7): logged_in_user(), get_settings(), create_token(), InvalidToken, password_fingerprint(), read_token(), _secret()

### Community 46 - "0001 · Stack: Next.js + FastAPI + Supabase en un solo proyecto de Vercel"
Cohesion: 0.40
Nodes (5): 0001 · Stack: Next.js + FastAPI + Supabase en un solo proyecto de Vercel, Alternativas consideradas, Consecuencias, Contexto, Decisión

### Community 47 - "0003 · Inicio de sesión propio con número de documento y clave"
Cohesion: 0.40
Nodes (5): 0003 · Inicio de sesión propio con número de documento y clave, Alternativas consideradas, Consecuencias, Contexto, Decisión

### Community 48 - "Maga Make Up · Gestión de pedidos y estados de cuenta"
Cohesion: 0.40
Nodes (5): Documentación, Maga Make Up · Gestión de pedidos y estados de cuenta, Puesta en marcha local, Roles del sistema, Stack

### Community 49 - "Instrucciones para GitHub Copilot"
Cohesion: 0.22
Nodes (8): 1. La rama `main` es producción, 2. Antes de escribir código, 3. Base de datos, 4. Secretos, datos y WhatsApp, 5. Antes de abrir el PR, 6. Convenciones del código, 7. Límites, Instrucciones para GitHub Copilot

### Community 50 - "vercel.json"
Cohesion: 0.50
Nodes (3): framework, rewrites, $schema

### Community 52 - "AGENTS.md · Reglas para agentes de IA"
Cohesion: 0.22
Nodes (9): 1. La rama `main` es producción, 2. Antes de escribir código, 3. Base de datos, 4. Secretos, datos y WhatsApp, 5. Antes de abrir el PR, 6. Convenciones del código, 7. Límites, AGENTS.md · Reglas para agentes de IA (+1 more)

### Community 55 - "ErrorAlmacen"
Cohesion: 0.21
Nodes (3): ErrorAlmacen, AlmacenLocal, AlmacenSupabase

### Community 64 - "servicios/errores.py"
Cohesion: 0.15
Nodes (4): registrar_manejadores(), Conflicto, ErrorCampo, NoEncontrado

### Community 65 - "test_hu01_clientes.py"
Cohesion: 0.27
Nodes (10): _campos(), test_hu01_cliente_exige_nombre_y_direcciones(), test_hu01_clientes_exige_sesion(), test_hu01_e3_busca_cliente_existente_por_telefono_con_espacios(), test_hu01_e3_registra_cliente_nuevo_y_queda_disponible(), test_hu01_e3_telefono_inexistente_avisa_que_el_cliente_no_existe(), test_hu01_e4_cliente_sin_campo_telefono_no_se_guarda(), test_hu01_e4_cliente_sin_telefono_no_se_guarda() (+2 more)

### Community 66 - "Reglas para Windsurf"
Cohesion: 0.22
Nodes (8): 1. La rama `main` es producción, 2. Antes de escribir código, 3. Base de datos, 4. Secretos, datos y WhatsApp, 5. Antes de abrir el PR, 6. Convenciones del código, 7. Límites, Reglas para Windsurf

### Community 67 - "servicios/productos.py"
Cohesion: 0.23
Nodes (5): a_salida(), buscar_productos(), crear_producto(), listar_proveedores(), _ya_existe()

### Community 68 - "AlmacenImagenes"
Cohesion: 0.36
Nodes (4): imagen_producto(), AlmacenImagenes, get_almacen_imagenes(), leer_imagen()

### Community 70 - "GEMINI.md · Reglas para Gemini"
Cohesion: 0.25
Nodes (8): 1. La rama `main` es producción, 2. Antes de escribir código, 3. Base de datos, 4. Secretos, datos y WhatsApp, 5. Antes de abrir el PR, 6. Convenciones del código, 7. Límites, GEMINI.md · Reglas para Gemini

### Community 71 - "require_role"
Cohesion: 0.12
Nodes (12): require_role(), owner_only_route(), Arquitectura, Autenticación y permisos, Decisiones pendientes, Demostración del sprint 1 (no es una HU), Despliegue en Vercel, Enrutamiento (+4 more)

### Community 72 - "Backlog por sprint"
Cohesion: 0.40
Nodes (5): Backlog por sprint, Fuera del backlog actual, Sprint 1 · 27 nov – 2 dic 2026, Sprint 2 · 3 – 9 dic 2026, Sprint 3 · 10 – 15 dic 2026

### Community 73 - "servicios/demo.py"
Cohesion: 0.05
Nodes (35): agrupar_lineas(), calcular_total(), cuota_inicial_valida(), estado_inicial(), estado_pago_inicial(), LineaPedido, requiere_cuota_inicial(), tipo_real_de_imagen() (+27 more)

### Community 77 - "get_session"
Cohesion: 0.18
Nodes (4): get_session(), calcular_pedido(), listar_pedidos(), registrar_pedido()

### Community 78 - "test_initial_users.py"
Cohesion: 0.13
Nodes (11): Health, health(), _add_user(), _change(), _login(), test_setup_users_admin_passes_every_role_check(), test_setup_users_change_password_requires_a_session(), test_setup_users_changing_password_unlocks_the_system() (+3 more)

### Community 80 - "NuevoPedido"
Cohesion: 0.31
Nodes (7): ControlSegmentado(), NuevoPedido(), buscarCliente(), cerrar(), elegirCliente(), guardar(), reiniciar()

## Knowledge Gaps
- **3 isolated node(s):** `maga-makeup-api`, `ADR-0003`, `ADR-0003`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 541 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Guía de diseño de la interfaz` connect `Guía de diseño de la interfaz` to `CLAUDE.md`?**
  _High betweenness centrality (0.300) - this node is a cross-community bridge._
- **What connects `maga-makeup-api`, `ADR-0003`, `ADR-0003` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `routers/clientes.py` be split into smaller, more focused modules?**
  _Cohesion score 0.053069420539300055 - nodes in this community are weakly interconnected._
- **Why does `7. Dinero, fechas y textos` connect `Guía de diseño de la interfaz` to `estado-cuenta.tsx`?**
  _High betweenness centrality (0.255) - this node is a cross-community bridge._
- **Should `nuevo-pedido.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.08416389811738649 - nodes in this community are weakly interconnected._
- **Why does `formatearFechaHora()` connect `estado-cuenta.tsx` to `Guía de diseño de la interfaz`, `lista-pedidos.tsx`, `lista-deudas.tsx`?**
  _High betweenness centrality (0.254) - this node is a cross-community bridge._
- **Should `api.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.09666666666666666 - nodes in this community are weakly interconnected._