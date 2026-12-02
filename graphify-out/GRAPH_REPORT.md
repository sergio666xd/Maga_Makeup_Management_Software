# Graph Report - Maga_Makeup_Management_Software  (2026-12-02)

## Corpus Check
- 162 files · ~69,690 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 5, .mdc 1, .example 1)

## Summary
- 1601 nodes · 3957 edges · 90 communities (73 shown, 17 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 122 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a55b07ff`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- schemas/productos.py
- routers/auth.py
- test_hu11_estado_cuenta.py
- test_producto.py
- nuevo-pedido.tsx
- api.ts
- cn
- routers/clientes.py
- Guía de diseño de la interfaz
- steps
- test_hu01_pedidos.py
- get_session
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
- Conflicto
- test_hu01_clientes.py
- Reglas para Windsurf
- servicios/productos.py
- test_inventario.py
- _crear_pedido
- GEMINI.md · Reglas para Gemini
- require_role
- Backlog por sprint
- test_pedido.py
- test_demo_sprint1.py
- test_hu02_verificar_inventario.py
- uuid
- servicios/pedidos.py
- test_initial_users.py
- lista-inventario.tsx
- test_inventario_productos.py
- calcular_pedido
- test_initial_users.py
- normalizar_telefono
- servicios/clientes.py
- backend/auth.py
- Modelo de datos (propuesta inicial)
- config.py
- _imagen_png
- proxy.ts

## God Nodes (most connected - your core abstractions)
1. `cn()` - 46 edges
2. `get_session()` - 38 edges
3. `User` - 28 edges
4. `react` - 26 edges
5. `error()` - 25 edges
6. `lucide-react` - 24 edges
7. `ListaInventario()` - 23 edges
8. `NuevoPedido()` - 23 edges
9. `Cliente` - 22 edges
10. `current_user()` - 21 edges

## Surprising Connections (you probably didn't know these)
- `Badges de inventario` --references--> `BadgeInventario()`  [INFERRED]
  docs/diseno.md → src/components/estado-pedido.tsx
- `Despliegue en Vercel` --references--> `main()`  [INFERRED]
  docs/arquitectura.md → backend/scripts/create_user.py
- `Cartera: generación de la deuda (HU10)` --references--> `current_user()`  [INFERRED]
  docs/arquitectura.md → backend/auth.py
- `Sprint 1 · 27 nov – 2 dic 2026` --references--> `al_cambiar_estado()`  [INFERRED]
  docs/backlog.md → backend/servicios/cartera.py
- `7. Dinero, fechas y textos` --references--> `formatearFechaHora()`  [INFERRED]
  docs/diseno.md → src/lib/formato.ts

## Import Cycles
- None detected.

## Communities (90 total, 17 thin omitted)

### Community 0 - "schemas/productos.py"
Cohesion: 0.07
Nodes (14): ClienteNuevo, PedidoNuevo, _uuid_obligatorio(), AjusteNuevo, _DatosProducto, _leer_imagen(), _precio_compra(), PrecioProveedor (+6 more)

### Community 1 - "routers/auth.py"
Cohesion: 0.12
Nodes (13): _field_error(), login(), logout(), me(), _set_session_cookie(), update_password(), ChangePasswordRequest, LoginRequest (+5 more)

### Community 2 - "test_hu11_estado_cuenta.py"
Cohesion: 0.18
Nodes (23): _con_deuda(), _deudas_de_laura(), _otro_cliente(), _pedido(), test_hu11_buscar_cliente_incluye_clientes_sin_deudas(), test_hu11_buscar_cliente_no_interpreta_comodines(), test_hu11_buscar_cliente_pide_al_menos_2_caracteres(), test_hu11_buscar_cliente_por_comienzo_del_telefono() (+15 more)

### Community 3 - "test_producto.py"
Cohesion: 0.18
Nodes (9): error_en_proveedores(), precio_compra_de_referencia(), vende_por_debajo_del_costo(), test_hu01_e5_aviso_cuando_se_vende_por_debajo_del_costo(), test_inventario_e3_al_menos_un_precio(), test_inventario_e3_aviso_de_venta_bajo_costo_usa_el_precio_mas_alto(), test_inventario_e3_precio_de_referencia_es_el_mas_alto_de_los_proveedores(), test_inventario_e3_proveedores_validos() (+1 more)

### Community 4 - "nuevo-pedido.tsx"
Cohesion: 0.08
Nodes (37): Errores, FormularioCliente(), cambiar(), texto(), MENSAJES, Campo(), CampoMonto(), claseCampo (+29 more)

### Community 5 - "api.ts"
Cohesion: 0.08
Nodes (25): TEXTOS, TONOS, Abono, AjusteNuevo, ApiError, Archivo, ClienteResumen, CompraEstadoCuenta (+17 more)

### Community 6 - "cn"
Cohesion: 0.13
Nodes (21): lucide-react, react, ChangePasswordPage(), metadata, LoginPage(), metadata, ChangePasswordForm(), Errors (+13 more)

### Community 7 - "routers/clientes.py"
Cohesion: 0.21
Nodes (5): buscar_cliente(), buscar_clientes(), registrar_cliente(), ClienteSalida, validar_telefono()

### Community 8 - "Guía de diseño de la interfaz"
Cohesion: 0.07
Nodes (27): 10. Accesibilidad, 11. Movimiento, 12. Marca, 13. Lista de revisión antes de pedir review, 1. Principios, 2. Colores, 3. Tipografía, 4. Espaciado, radios y sombras (+19 more)

### Community 9 - "steps"
Cohesion: 0.10
Nodes (23): runs-on, steps, concurrency, cancel-in-progress, group, runs-on, steps, jobs (+15 more)

### Community 10 - "test_hu01_pedidos.py"
Cohesion: 0.27
Nodes (18): _campos(), _cuantos(), _pedido(), test_hu01_contado_desde_100000_si_se_guarda(), test_hu01_e1_consecutivos_crecen_de_uno_en_uno(), test_hu01_e1_credito_menor_a_100000_queda_registrado(), test_hu01_e1_domicilio_sin_direccion_usa_la_de_trabajo(), test_hu01_e1_pedido_de_contado_queda_registrado_con_consecutivo() (+10 more)

### Community 11 - "get_session"
Cohesion: 0.14
Nodes (15): get_session(), activar_producto(), ajustar_existencia(), buscar_productos(), desactivar_producto(), editar_producto(), historial_de_ajustes(), imagen_producto() (+7 more)

### Community 12 - "test_hu11_estado_cuenta.py"
Cohesion: 0.12
Nodes (25): EstadoCuenta, _alto_texto(), _compra(), _dato(), _Documento, _en_colombia(), _encabezado(), _fila_valor() (+17 more)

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
Cohesion: 0.11
Nodes (11): deudas_de_cliente(), estado_de_cuenta(), estado_de_cuenta_pdf(), listar_deudas(), _resumen(), AbonoSalida, DeudaEnLista, DeudasCliente (+3 more)

### Community 18 - "routers/demo.py"
Cohesion: 0.11
Nodes (9): borrar_demo(), cargar_demo(), estado_demo(), borrar_demo(), cargar_demo(), ClienteCargado, demo_cargada(), ResultadoBorrado (+1 more)

### Community 19 - "test_cartera.py"
Cohesion: 0.10
Nodes (22): genera_deuda(), momento_de_deuda(), saldo_cliente(), saldo_inicial(), situacion_estado_cuenta(), valor_compra(), envio_a_cargo_del_cliente(), envio_cargado_al_cliente() (+14 more)

### Community 20 - "components.json"
Cohesion: 0.11
Nodes (17): aliases, components, hooks, lib, ui, utils, iconLibrary, rsc (+9 more)

### Community 21 - "modelos/__init__.py"
Cohesion: 0.17
Nodes (11): Base, Cliente, Deuda, DetallePedido, Pedido, AjusteInventario, Producto, ProductoProveedor (+3 more)

### Community 22 - "Contexto del proyecto Maga Make Up"
Cohesion: 0.12
Nodes (17): 10. El equipo, 11. Fuentes y vigencia, 1. El negocio, 2. El problema, 3. La solución (modelo verbal de la solución), 4. Actores y roles, 5. Ciclo de vida de un pedido, 6. Reglas de negocio (+9 more)

### Community 23 - "package.json"
Cohesion: 0.14
Nodes (19): devDependencies, concurrently@10.0.7, tailwindcss@4.3.3, @tailwindcss/turbopack@4.3.3, @types/node@^20, @types/react@^19, @types/react-dom@^19, typescript@^5 (+11 more)

### Community 24 - "demo-sprint1.tsx"
Cohesion: 0.12
Nodes (19): PanelLayout(), HomePage(), ApiStatus(), State, Accion, Carga, QUE_MUESTRA, MenuPanel() (+11 more)

### Community 25 - "test_hu10_deudas.py"
Cohesion: 0.25
Nodes (19): _cambiar(), _cuantas(), _pedido(), test_hu10_cliente_inexistente_responde_404(), test_hu10_deudas_exigen_sesion(), test_hu10_e1_credito_menor_100000_genera_deuda_al_entregar(), test_hu10_e1_credito_menor_100000_no_genera_deuda_antes_de_entregar(), test_hu10_e2_credito_desde_100000_genera_deuda_al_pagar_cuota() (+11 more)

### Community 26 - "dependencies"
Cohesion: 0.14
Nodes (14): dependencies, class-variance-authority@0.7.1, clsx@2.1.1, lucide-react@^1.73.0, next@16.4.6, react@19.3.0, react-dom@19.3.0, tailwind-merge@3.7.1 (+6 more)

### Community 29 - "servicios/cartera.py"
Cohesion: 0.13
Nodes (18): CompraEstadoCuenta, DeudaSalida, LineaSalida, a_salida(), al_cambiar_estado(), cargar_envio_a_deuda(), _cliente(), _cliente_y_deudas() (+10 more)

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
Cohesion: 0.09
Nodes (35): nextConfig, next, EstadoCuentaPage(), instant, metadata, CarteraPage(), metadata, BuscarCliente() (+27 more)

### Community 37 - "test_security.py"
Cohesion: 0.11
Nodes (15): get_engine(), normalize_url(), User, main(), is_valid_document(), normalize_document(), hash_password(), needs_rehash() (+7 more)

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
Cohesion: 0.08
Nodes (34): metadata, PedidosPage(), BadgeInventario(), ESTADOS, INVENTARIO, Inventario, nombreEstado(), Tono (+26 more)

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
Cohesion: 0.30
Nodes (4): create_token(), password_fingerprint(), read_token(), _secret()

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
Cohesion: 0.13
Nodes (4): ErrorAlmacen, AlmacenLocal, AlmacenSupabase, get_almacen_imagenes()

### Community 64 - "Conflicto"
Cohesion: 0.15
Nodes (3): registrar_manejadores(), Conflicto, ErrorCampo

### Community 65 - "test_hu01_clientes.py"
Cohesion: 0.27
Nodes (10): _campos(), test_hu01_cliente_exige_nombre_y_direcciones(), test_hu01_clientes_exige_sesion(), test_hu01_e3_busca_cliente_existente_por_telefono_con_espacios(), test_hu01_e3_registra_cliente_nuevo_y_queda_disponible(), test_hu01_e3_telefono_inexistente_avisa_que_el_cliente_no_existe(), test_hu01_e4_cliente_sin_campo_telefono_no_se_guarda(), test_hu01_e4_cliente_sin_telefono_no_se_guarda() (+2 more)

### Community 66 - "Reglas para Windsurf"
Cohesion: 0.22
Nodes (8): 1. La rama `main` es producción, 2. Antes de escribir código, 3. Base de datos, 4. Secretos, datos y WhatsApp, 5. Antes de abrir el PR, 6. Convenciones del código, 7. Límites, Reglas para Windsurf

### Community 67 - "servicios/productos.py"
Cohesion: 0.12
Nodes (17): tipo_real_de_imagen(), AjusteSalida, NoEncontrado, AlmacenImagenes, ajustar_existencia(), _ajuste_a_salida(), buscar_productos(), cambiar_activo() (+9 more)

### Community 68 - "test_inventario.py"
Cohesion: 0.15
Nodes (19): DisponibilidadLinea, error_en_ajuste(), esta_disponible(), ItemInventario, unidades_faltantes(), verificar_inventario(), verificar_linea(), test_hu02_e1_e2_disponible_solo_si_la_existencia_cubre_la_cantidad() (+11 more)

### Community 70 - "GEMINI.md · Reglas para Gemini"
Cohesion: 0.25
Nodes (8): 1. La rama `main` es producción, 2. Antes de escribir código, 3. Base de datos, 4. Secretos, datos y WhatsApp, 5. Antes de abrir el PR, 6. Convenciones del código, 7. Límites, GEMINI.md · Reglas para Gemini

### Community 71 - "require_role"
Cohesion: 0.25
Nodes (8): Arquitectura, Decisiones pendientes, Despliegue en Vercel, Enrutamiento, Entornos y variables, Estados del pedido, Estructura de carpetas, Vista general

### Community 72 - "Backlog por sprint"
Cohesion: 0.40
Nodes (5): Backlog por sprint, Fuera del backlog actual, Sprint 1 · 27 nov – 2 dic 2026, Sprint 2 · 3 – 9 dic 2026, Sprint 3 · 10 – 15 dic 2026

### Community 73 - "test_pedido.py"
Cohesion: 0.12
Nodes (19): agrupar_lineas(), calcular_total(), cuota_inicial_valida(), estado_inicial(), estado_pago_inicial(), LineaPedido, requiere_cuota_inicial(), crear_pedido() (+11 more)

### Community 74 - "test_demo_sprint1.py"
Cohesion: 0.21
Nodes (15): admin(), _contar(), _estado_de_cuenta(), test_demo_borra_tambien_la_version_con_etiqueta(), test_demo_borrar_quita_solo_lo_de_demostracion(), test_demo_borrar_sin_datos_no_hace_nada(), test_demo_carga_clientes_pedidos_y_deudas(), test_demo_deja_cada_escenario_de_hu10_y_hu11() (+7 more)

### Community 75 - "test_hu02_verificar_inventario.py"
Cohesion: 0.21
Nodes (17): _linea(), _pedido(), test_hu02_consultar_inventario_requiere_sesion(), test_hu02_e1_e2_calculo_previo_muestra_existencias_sin_guardar(), test_hu02_e1_existencias_suficientes_marca_disponible_y_no_requiere_compra(), test_hu02_e1_lista_de_pedidos_muestra_que_no_requiere_compra(), test_hu02_e2_existencia_menor_muestra_existencia_y_faltantes_y_requiere_compra(), test_hu02_e2_filtro_de_pedidos_que_requieren_compra() (+9 more)

### Community 76 - "uuid"
Cohesion: 0.13
Nodes (9): almacen(), cliente(), contador(), duena(), productos(), client(), db(), settings() (+1 more)

### Community 77 - "servicios/pedidos.py"
Cohesion: 0.11
Nodes (14): calcular_pedido(), listar_pedidos(), registrar_pedido(), CalculoPedido, LineaCalculada, LineaNueva, PedidoEnLista, PedidoParaCalcular (+6 more)

### Community 78 - "test_initial_users.py"
Cohesion: 0.11
Nodes (5): Health, health(), DemoBorrada, DemoCargada, EstadoDemo

### Community 79 - "lista-inventario.tsx"
Cohesion: 0.09
Nodes (23): InventarioPage(), metadata, claseBoton, Carga, Carga, estadoDe(), Filtro, ListaInventario() (+15 more)

### Community 80 - "test_inventario_productos.py"
Cohesion: 0.09
Nodes (35): AlmacenEnMemoria, _campos(), test_hu01_busca_productos_por_nombre_o_marca(), test_hu01_e5_imagen_que_no_es_jpg_png_ni_webp_se_rechaza(), test_hu01_e5_precios_deben_ser_mayores_a_cero(), test_hu01_e5_producto_exige_precio_de_compra_y_de_venta(), test_hu01_e5_producto_sin_imagen_no_se_guarda(), test_hu01_e5_proveedor_es_opcional_pero_debe_existir() (+27 more)

### Community 81 - "calcular_pedido"
Cohesion: 0.25
Nodes (3): calcular_pedido(), _productos_del_pedido(), Calcular total (HU03)

### Community 82 - "test_initial_users.py"
Cohesion: 0.31
Nodes (9): _add_user(), _change(), _login(), test_setup_users_admin_passes_every_role_check(), test_setup_users_change_password_requires_a_session(), test_setup_users_changing_password_unlocks_the_system(), test_setup_users_invalid_new_password_returns_422_on_the_field(), test_setup_users_temporary_password_only_allows_me_and_change() (+1 more)

### Community 83 - "normalizar_telefono"
Cohesion: 0.28
Nodes (4): normalizar_telefono(), telefono_valido(), test_setup_users_migration_creates_three_accounts_with_temporary_password(), test_hu01_e4_telefono_se_normaliza_y_valida()

### Community 84 - "servicios/clientes.py"
Cohesion: 0.36
Nodes (3): buscar(), buscar_por_telefono(), crear_cliente()

### Community 85 - "backend/auth.py"
Cohesion: 0.15
Nodes (9): current_user(), logged_in_user(), require_role(), session_user(), to_current_user(), CurrentUser, InvalidToken, owner_only_route() (+1 more)

### Community 86 - "Modelo de datos (propuesta inicial)"
Cohesion: 0.25
Nodes (7): esta_agotado(), test_hu02_e3_producto_con_existencia_0_esta_agotado(), Cartera: generación de la deuda (HU10), Demostración del sprint 1 (no es una HU), Inventario: editar productos, proveedores y ajustes (no es una HU), Modelo de datos (propuesta inicial), Verificar inventario (HU02)

## Knowledge Gaps
- **3 isolated node(s):** `ADR-0003`, `ADR-0003`, `maga-makeup-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 616 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Guía de diseño de la interfaz` connect `Guía de diseño de la interfaz` to `CLAUDE.md`?**
  _High betweenness centrality (0.346) - this node is a cross-community bridge._
- **What connects `ADR-0003`, `ADR-0003`, `maga-makeup-api` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `schemas/productos.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07191316146540028 - nodes in this community are weakly interconnected._
- **Why does `7. Dinero, fechas y textos` connect `Guía de diseño de la interfaz` to `estado-cuenta.tsx`?**
  _High betweenness centrality (0.269) - this node is a cross-community bridge._
- **Should `routers/auth.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12043010752688173 - nodes in this community are weakly interconnected._
- **Why does `formatearFechaHora()` connect `estado-cuenta.tsx` to `Guía de diseño de la interfaz`, `lista-pedidos.tsx`, `lista-inventario.tsx`?**
  _High betweenness centrality (0.269) - this node is a cross-community bridge._
- **Should `nuevo-pedido.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.07686274509803921 - nodes in this community are weakly interconnected._