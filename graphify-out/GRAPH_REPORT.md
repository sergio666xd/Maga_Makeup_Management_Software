# Graph Report - Maga_Makeup_Management_Software  (2026-12-01)

## Corpus Check
- 129 files · ~43,418 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 5, .example 1, .toml 1)

## Summary
- 1102 nodes · 2503 edges · 61 communities (46 shown, 15 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 81 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ee6af908`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- schemas/pedidos.py
- routers/auth.py
- test_pedido.py
- test_auth.py
- nuevo-pedido.tsx
- api.ts
- session-panel.tsx
- lista-pedidos.tsx
- Guía de diseño de la interfaz
- steps
- test_hu01_pedidos.py
- ErrorAlmacen
- test_hu01_productos.py
- servicios/pedidos.py
- test_hu03_calcular_total.py
- ErrorCampo
- compilerOptions
- servicios/productos.py
- registrar_producto
- servicios/cartera.py
- components.json
- test_hu10_deudas.py
- Contexto del proyecto Maga Make Up
- devDependencies
- api
- test_hu01_clientes.py
- utils.ts
- package.json
- Cómo trabajamos
- Reglas de negocio
- migrate.mjs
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
- Backlog por sprint
- 0001 · Stack: Next.js + FastAPI + Supabase en un solo proyecto de Vercel
- 0003 · Inicio de sesión propio con número de documento y clave
- Maga Make Up · Gestión de pedidos y estados de cuenta
- proxy.ts
- vercel.json
- pnpm-workspace.yaml
- AGENTS.md
- .claude/CLAUDE.md
- maga-makeup-api

## God Nodes (most connected - your core abstractions)
1. `cn()` - 27 edges
2. `get_session()` - 25 edges
3. `NuevoPedido()` - 22 edges
4. `error()` - 21 edges
5. `_pedido()` - 20 edges
6. `_cambiar()` - 19 edges
7. `Base` - 17 edges
8. `update_password()` - 17 edges
9. `CurrentUser` - 17 edges
10. `lucide-react` - 16 edges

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

## Communities (61 total, 15 thin omitted)

### Community 0 - "schemas/pedidos.py"
Cohesion: 0.06
Nodes (17): buscar_cliente(), registrar_cliente(), ClienteNuevo, ClienteSalida, validar_telefono(), LineaNueva, PedidoNuevo, PedidoParaCalcular (+9 more)

### Community 1 - "routers/auth.py"
Cohesion: 0.05
Nodes (27): current_user(), logged_in_user(), session_user(), to_current_user(), get_session(), User, _field_error(), login() (+19 more)

### Community 2 - "test_pedido.py"
Cohesion: 0.07
Nodes (33): telefono_valido(), agrupar_lineas(), calcular_total(), cuota_inicial_valida(), estado_inicial(), estado_pago_inicial(), LineaPedido, requiere_cuota_inicial() (+25 more)

### Community 3 - "test_auth.py"
Cohesion: 0.09
Nodes (23): require_role(), get_settings(), Settings, create_token(), password_fingerprint(), read_token(), _secret(), _login() (+15 more)

### Community 4 - "nuevo-pedido.tsx"
Cohesion: 0.09
Nodes (37): Errores, FormularioCliente(), cambiar(), texto(), MENSAJES, Campo(), CampoMonto(), claseBoton (+29 more)

### Community 5 - "api.ts"
Cohesion: 0.09
Nodes (24): Errores, cambiar(), elegirImagen(), leerComoDataUrl(), MENSAJES, TIPOS, ApiError, CalculoPedido (+16 more)

### Community 6 - "session-panel.tsx"
Cohesion: 0.09
Nodes (27): nextConfig, lucide-react, next, react, ChangePasswordPage(), metadata, LoginPage(), metadata (+19 more)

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
Nodes (18): _campos(), _cuantos(), _pedido(), test_hu01_contado_desde_100000_si_se_guarda(), test_hu01_e1_consecutivos_crecen_de_uno_en_uno(), test_hu01_e1_credito_menor_a_100000_queda_registrado(), test_hu01_e1_domicilio_sin_direccion_usa_la_de_trabajo(), test_hu01_e1_pedido_de_contado_queda_registrado_con_consecutivo() (+10 more)

### Community 11 - "ErrorAlmacen"
Cohesion: 0.19
Nodes (4): ErrorAlmacen, AlmacenLocal, AlmacenSupabase, get_almacen_imagenes()

### Community 12 - "test_hu01_productos.py"
Cohesion: 0.18
Nodes (13): AlmacenEnMemoria, _campos(), test_hu01_busca_productos_por_nombre_o_marca(), test_hu01_e5_imagen_que_no_es_jpg_png_ni_webp_se_rechaza(), test_hu01_e5_precios_deben_ser_mayores_a_cero(), test_hu01_e5_producto_exige_precio_de_compra_y_de_venta(), test_hu01_e5_producto_sin_imagen_no_se_guarda(), test_hu01_e5_proveedor_es_opcional_pero_debe_existir() (+5 more)

### Community 13 - "servicios/pedidos.py"
Cohesion: 0.07
Nodes (27): Base, Cliente, Deuda, DetallePedido, Pedido, Producto, Proveedor, CalculoPedido (+19 more)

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
Cohesion: 0.16
Nodes (7): tipo_real_de_imagen(), AlmacenImagenes, buscar_productos(), crear_producto(), leer_imagen(), listar_proveedores(), _ya_existe()

### Community 18 - "registrar_producto"
Cohesion: 0.21
Nodes (6): buscar_productos(), imagen_producto(), listar_proveedores(), registrar_producto(), ProductoSalida, a_salida()

### Community 19 - "servicios/cartera.py"
Cohesion: 0.06
Nodes (32): genera_deuda(), momento_de_deuda(), saldo_cliente(), saldo_inicial(), envio_a_cargo_del_cliente(), envio_cargado_al_cliente(), deudas_de_cliente(), listar_deudas() (+24 more)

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
Cohesion: 0.13
Nodes (15): devDependencies, concurrently@10.0.7, supabase@3.2.0, tailwindcss@4.3.3, @tailwindcss/turbopack@4.3.3, @types/node@^20, @types/react-dom@^19, typescript@^5 (+7 more)

### Community 24 - "api"
Cohesion: 0.27
Nodes (8): HomePage(), ApiStatus(), State, useCurrentUser(), Welcome(), api, Health, ROLE_LABEL

### Community 25 - "test_hu01_clientes.py"
Cohesion: 0.18
Nodes (10): _campos(), test_hu01_cliente_exige_nombre_y_direcciones(), test_hu01_clientes_exige_sesion(), test_hu01_e3_busca_cliente_existente_por_telefono_con_espacios(), test_hu01_e3_registra_cliente_nuevo_y_queda_disponible(), test_hu01_e3_telefono_inexistente_avisa_que_el_cliente_no_existe(), test_hu01_e4_cliente_sin_campo_telefono_no_se_guarda(), test_hu01_e4_cliente_sin_telefono_no_se_guarda() (+2 more)

### Community 26 - "utils.ts"
Cohesion: 0.25
Nodes (8): dependencies, clsx@2.1.1, lucide-react@^1.73.0, next@16.4.6, react@19.3.0, tailwind-merge@3.7.1, clsx, tailwind-merge

### Community 27 - "package.json"
Cohesion: 0.13
Nodes (14): class-variance-authority@0.7.1, react-dom@19.3.0, tw-animate-css@1.4.0, @types/react@^19, engines, node, name, packageManager (+6 more)

### Community 30 - "Cómo trabajamos"
Cohesion: 0.13
Nodes (15): 1. Tomar una historia de usuario, 2. Ramas, 3. Commits, 4. Pull requests, 5. Base de datos, 6. Pruebas, 7. Trabajar con Claude, 8. Decisiones técnicas (+7 more)

### Community 31 - "Reglas de negocio"
Cohesion: 0.17
Nodes (12): Constantes, Generación de la deuda (HU10), Otras reglas de los criterios de aceptación, Reglas de negocio, RN01 · Autorización por monto, RN02 · Costo de envío en devoluciones, RN03 · Costo de envío regular, RN04 · Medios de pago (+4 more)

### Community 32 - "migrate.mjs"
Cohesion: 0.18
Nodes (7): postgres@3.4.9, postgres, databaseUrl, isManual, isVercel, MIGRATIONS_DIR, sql

### Community 33 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9, eslint-config-next@16.4.6, eslint, eslint-config-next

### Community 34 - "CLAUDE.md"
Cohesion: 0.18
Nodes (10): Al terminar, Antes de escribir código, Convenciones, Dónde va cada cosa, El proyecto, graphify, Límites, Skills y herramientas (+2 more)

### Community 35 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, db:migrate, dev, dev:api, dev:next, lint, start (+1 more)

### Community 37 - "test_initial_users.py"
Cohesion: 0.08
Nodes (25): get_engine(), normalize_url(), normalizar_telefono(), main(), is_valid_document(), normalize_document(), hash_password(), needs_rehash() (+17 more)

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 430 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Guía de diseño de la interfaz` connect `Guía de diseño de la interfaz` to `README.md`, `lista-pedidos.tsx`?**
  _High betweenness centrality (0.350) - this node is a cross-community bridge._
- **What connects `maga-makeup-api`, `ADR-0003`, `ADR-0003` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `schemas/pedidos.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0625694187338023 - nodes in this community are weakly interconnected._
- **Why does `7. Dinero, fechas y textos` connect `lista-pedidos.tsx` to `Guía de diseño de la interfaz`?**
  _High betweenness centrality (0.314) - this node is a cross-community bridge._
- **Should `routers/auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05364314400458979 - nodes in this community are weakly interconnected._
- **Should `test_pedido.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06826241134751773 - nodes in this community are weakly interconnected._
- **Should `test_auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08985200845665962 - nodes in this community are weakly interconnected._