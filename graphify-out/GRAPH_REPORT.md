# Graph Report - Maga_Makeup_Management_Software  (2026-12-01)

## Corpus Check
- 132 files · ~43,569 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 5, .example 1, .css 1)

## Summary
- 1127 nodes · 2540 edges · 58 communities (44 shown, 14 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 81 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `adf5e115`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- schemas/pedidos.py
- routers/auth.py
- test_pedido.py
- test_auth.py
- nuevo-pedido.tsx
- api.ts
- cn
- lista-pedidos.tsx
- Guía de diseño de la interfaz
- steps
- test_hu01_pedidos.py
- imagenes.py
- test_hu01_productos.py
- servicios/pedidos.py
- test_hu03_calcular_total.py
- db
- compilerOptions
- NuevoPedido
- servicios/cartera.py
- components.json
- test_hu10_deudas.py
- Contexto del proyecto Maga Make Up
- package.json
- session-panel.tsx
- test_hu01_clientes.py
- dependencies
- engines
- Cómo trabajamos
- Reglas de negocio
- db-reset.mjs
- eslint.config.mjs
- CLAUDE.md
- scripts
- test_initial_users.py
- 0002 · WhatsApp con la Cloud API de Meta
- Cuándo usar cada una
- pull_request_template.md
- historia-usuario.md
- NNNN · Título corto de la decisión
- app/layout.tsx
- 0001 · Stack: Next.js + FastAPI + Supabase en un solo proyecto de Vercel
- 0003 · Inicio de sesión propio con número de documento y clave
- Maga Make Up · Gestión de pedidos y estados de cuenta
- next
- vercel.json
- pnpm-workspace.yaml
- AGENTS.md
- .claude/CLAUDE.md
- maga-makeup-api

## God Nodes (most connected - your core abstractions)
1. `cn()` - 26 edges
2. `get_session()` - 25 edges
3. `User` - 22 edges
4. `NuevoPedido()` - 22 edges
5. `error()` - 21 edges
6. `_pedido()` - 21 edges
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
- `7. Dinero, fechas y textos` --references--> `formatearFechaHora()`  [INFERRED]
  docs/diseno.md → src/lib/formato.ts

## Import Cycles
- None detected.

## Communities (58 total, 14 thin omitted)

### Community 0 - "schemas/pedidos.py"
Cohesion: 0.06
Nodes (21): buscar_cliente(), registrar_cliente(), ClienteNuevo, ClienteSalida, validar_telefono(), CalculoPedido, LineaCalculada, LineaNueva (+13 more)

### Community 1 - "routers/auth.py"
Cohesion: 0.05
Nodes (29): current_user(), logged_in_user(), session_user(), to_current_user(), get_session(), User, _field_error(), login() (+21 more)

### Community 2 - "test_pedido.py"
Cohesion: 0.06
Nodes (35): normalizar_telefono(), telefono_valido(), agrupar_lineas(), calcular_total(), cuota_inicial_valida(), estado_inicial(), estado_pago_inicial(), LineaPedido (+27 more)

### Community 3 - "test_auth.py"
Cohesion: 0.09
Nodes (23): require_role(), get_settings(), Settings, create_token(), password_fingerprint(), read_token(), _secret(), _login() (+15 more)

### Community 4 - "nuevo-pedido.tsx"
Cohesion: 0.09
Nodes (36): react, Errores, FormularioCliente(), MENSAJES, Campo(), CampoMonto(), claseBoton, claseCampo (+28 more)

### Community 5 - "api.ts"
Cohesion: 0.11
Nodes (19): ESTADOS, Tono, TONOS, ApiError, CalculoPedido, ClienteResumen, Deuda, DeudasCliente (+11 more)

### Community 6 - "cn"
Cohesion: 0.18
Nodes (14): LoginPage(), metadata, Errors, LoginForm(), handleSubmit(), MESSAGES, safeNext(), LogoMaga() (+6 more)

### Community 7 - "lista-pedidos.tsx"
Cohesion: 0.13
Nodes (22): CarteraPage(), metadata, metadata, PedidosPage(), Carga, ListaDeudas(), EstadoPedido(), nombreEstado() (+14 more)

### Community 8 - "Guía de diseño de la interfaz"
Cohesion: 0.08
Nodes (25): 10. Accesibilidad, 11. Movimiento, 12. Marca, 13. Lista de revisión antes de pedir review, 1. Principios, 2. Colores, 3. Tipografía, 4. Espaciado, radios y sombras (+17 more)

### Community 9 - "steps"
Cohesion: 0.10
Nodes (23): runs-on, steps, concurrency, cancel-in-progress, group, runs-on, steps, jobs (+15 more)

### Community 10 - "test_hu01_pedidos.py"
Cohesion: 0.27
Nodes (18): _campos(), _cuantos(), _pedido(), test_hu01_contado_desde_100000_si_se_guarda(), test_hu01_e1_consecutivos_crecen_de_uno_en_uno(), test_hu01_e1_credito_menor_a_100000_queda_registrado(), test_hu01_e1_domicilio_sin_direccion_usa_la_de_trabajo(), test_hu01_e1_pedido_de_contado_queda_registrado_con_consecutivo() (+10 more)

### Community 11 - "imagenes.py"
Cohesion: 0.06
Nodes (17): buscar_productos(), imagen_producto(), listar_proveedores(), registrar_producto(), ProductoSalida, ProveedorSalida, ErrorAlmacen, AlmacenImagenes (+9 more)

### Community 12 - "test_hu01_productos.py"
Cohesion: 0.18
Nodes (13): AlmacenEnMemoria, _campos(), test_hu01_busca_productos_por_nombre_o_marca(), test_hu01_e5_imagen_que_no_es_jpg_png_ni_webp_se_rechaza(), test_hu01_e5_precios_deben_ser_mayores_a_cero(), test_hu01_e5_producto_exige_precio_de_compra_y_de_venta(), test_hu01_e5_producto_sin_imagen_no_se_guarda(), test_hu01_e5_proveedor_es_opcional_pero_debe_existir() (+5 more)

### Community 13 - "servicios/pedidos.py"
Cohesion: 0.06
Nodes (26): Base, Cliente, Deuda, DetallePedido, Pedido, Producto, Proveedor, registrar_manejadores() (+18 more)

### Community 14 - "test_hu03_calcular_total.py"
Cohesion: 0.30
Nodes (15): _calcular(), _campos(), _linea(), test_hu03_calculo_no_guarda_nada(), test_hu03_calculo_requiere_sesion(), test_hu03_calculo_valida_productos_y_cantidades(), test_hu03_e1_producto_repetido_suma_sus_cantidades(), test_hu03_e1_total_es_suma_de_cantidad_por_valor_unitario() (+7 more)

### Community 15 - "db"
Cohesion: 0.12
Nodes (16): environment, healthcheck, image, ports, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+8 more)

### Community 16 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 17 - "NuevoPedido"
Cohesion: 0.31
Nodes (7): ControlSegmentado(), NuevoPedido(), buscarCliente(), cerrar(), elegirCliente(), guardar(), reiniciar()

### Community 19 - "servicios/cartera.py"
Cohesion: 0.05
Nodes (38): genera_deuda(), momento_de_deuda(), saldo_cliente(), saldo_inicial(), envio_a_cargo_del_cliente(), envio_cargado_al_cliente(), deudas_de_cliente(), listar_deudas() (+30 more)

### Community 20 - "components.json"
Cohesion: 0.11
Nodes (17): aliases, components, hooks, lib, ui, utils, iconLibrary, rsc (+9 more)

### Community 21 - "test_hu10_deudas.py"
Cohesion: 0.25
Nodes (19): _cambiar(), _cuantas(), _pedido(), test_hu10_cliente_inexistente_responde_404(), test_hu10_deudas_exigen_sesion(), test_hu10_e1_credito_menor_100000_genera_deuda_al_entregar(), test_hu10_e1_credito_menor_100000_no_genera_deuda_antes_de_entregar(), test_hu10_e2_credito_desde_100000_genera_deuda_al_pagar_cuota() (+11 more)

### Community 22 - "Contexto del proyecto Maga Make Up"
Cohesion: 0.12
Nodes (17): 10. El equipo, 11. Fuentes y vigencia, 1. El negocio, 2. El problema, 3. La solución (modelo verbal de la solución), 4. Actores y roles, 5. Ciclo de vida de un pedido, 6. Reglas de negocio (+9 more)

### Community 23 - "package.json"
Cohesion: 0.14
Nodes (19): devDependencies, concurrently@10.0.7, tailwindcss@4.3.3, @tailwindcss/turbopack@4.3.3, @types/node@^20, @types/react@^19, @types/react-dom@^19, typescript@^5 (+11 more)

### Community 24 - "session-panel.tsx"
Cohesion: 0.16
Nodes (15): lucide-react, PanelLayout(), HomePage(), ApiStatus(), State, MenuPanel(), SECCIONES, CurrentUserContext (+7 more)

### Community 25 - "test_hu01_clientes.py"
Cohesion: 0.18
Nodes (10): _campos(), test_hu01_cliente_exige_nombre_y_direcciones(), test_hu01_clientes_exige_sesion(), test_hu01_e3_busca_cliente_existente_por_telefono_con_espacios(), test_hu01_e3_registra_cliente_nuevo_y_queda_disponible(), test_hu01_e3_telefono_inexistente_avisa_que_el_cliente_no_existe(), test_hu01_e4_cliente_sin_campo_telefono_no_se_guarda(), test_hu01_e4_cliente_sin_telefono_no_se_guarda() (+2 more)

### Community 26 - "dependencies"
Cohesion: 0.14
Nodes (14): dependencies, class-variance-authority@0.7.1, clsx@2.1.1, lucide-react@^1.73.0, next@16.4.6, react@19.3.0, react-dom@19.3.0, tailwind-merge@3.7.1 (+6 more)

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
Cohesion: 0.18
Nodes (10): Al terminar, Antes de escribir código, Convenciones, Dónde va cada cosa, El proyecto, graphify, Límites, Skills y herramientas (+2 more)

### Community 35 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, build, db:down, db:migrate, db:new, db:reset, db:up, dev (+5 more)

### Community 37 - "test_initial_users.py"
Cohesion: 0.09
Nodes (21): get_engine(), normalize_url(), main(), is_valid_document(), normalize_document(), hash_password(), verify_password(), _add_user() (+13 more)

### Community 38 - "0002 · WhatsApp con la Cloud API de Meta"
Cohesion: 0.25
Nodes (8): 0002 · WhatsApp con la Cloud API de Meta, Alternativas consideradas, Consecuencias, Contexto, Cómo funciona, Decisión, Plantillas propuestas (borrador, a aprobar en Meta), Variables de entorno (solo backend)

### Community 39 - "Cuándo usar cada una"
Cohesion: 0.25
Nodes (8): Construir la interfaz, Cuándo usar cada una, Documentar, entregar y operar, Herramientas del repositorio que no son skills, Planear y diseñar, Revisar y depurar, Skills de Claude para este proyecto, WhatsApp (Cloud API de Meta)

### Community 40 - "pull_request_template.md"
Cohesion: 0.25
Nodes (7): Base de datos, Capturas o video, Checklist, Escenarios de aceptación, Historia de usuario, Notas para quien revisa, Qué cambia

### Community 42 - "historia-usuario.md"
Cohesion: 0.29
Nodes (6): Depende de, E1 · Título, Escenarios de aceptación, Historia, Notas técnicas, Reglas de negocio relacionadas

### Community 43 - "NNNN · Título corto de la decisión"
Cohesion: 0.33
Nodes (5): Alternativas consideradas, Consecuencias, Contexto, Decisión, NNNN · Título corto de la decisión

### Community 44 - "app/layout.tsx"
Cohesion: 0.33
Nodes (3): lora, metadata, poppins

### Community 46 - "0001 · Stack: Next.js + FastAPI + Supabase en un solo proyecto de Vercel"
Cohesion: 0.40
Nodes (5): 0001 · Stack: Next.js + FastAPI + Supabase en un solo proyecto de Vercel, Alternativas consideradas, Consecuencias, Contexto, Decisión

### Community 47 - "0003 · Inicio de sesión propio con número de documento y clave"
Cohesion: 0.40
Nodes (5): 0003 · Inicio de sesión propio con número de documento y clave, Alternativas consideradas, Consecuencias, Contexto, Decisión

### Community 48 - "Maga Make Up · Gestión de pedidos y estados de cuenta"
Cohesion: 0.40
Nodes (5): Documentación, Maga Make Up · Gestión de pedidos y estados de cuenta, Puesta en marcha local, Roles del sistema, Stack

### Community 49 - "next"
Cohesion: 0.15
Nodes (10): nextConfig, next, ChangePasswordPage(), metadata, ChangePasswordForm(), Errors, MESSAGES, api (+2 more)

### Community 50 - "vercel.json"
Cohesion: 0.50
Nodes (3): framework, rewrites, $schema

## Knowledge Gaps
- **3 isolated node(s):** `maga-makeup-api`, `ADR-0003`, `ADR-0003`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 451 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Guía de diseño de la interfaz` connect `Guía de diseño de la interfaz` to `README.md`?**
  _High betweenness centrality (0.322) - this node is a cross-community bridge._
- **What connects `maga-makeup-api`, `ADR-0003`, `ADR-0003` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `schemas/pedidos.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05759493670886076 - nodes in this community are weakly interconnected._
- **Why does `7. Dinero, fechas y textos` connect `Guía de diseño de la interfaz` to `lista-pedidos.tsx`?**
  _High betweenness centrality (0.306) - this node is a cross-community bridge._
- **Should `routers/auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.052434456928838954 - nodes in this community are weakly interconnected._
- **Why does `formatearFechaHora()` connect `lista-pedidos.tsx` to `Guía de diseño de la interfaz`?**
  _High betweenness centrality (0.306) - this node is a cross-community bridge._
- **Should `test_pedido.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06219426974143955 - nodes in this community are weakly interconnected._