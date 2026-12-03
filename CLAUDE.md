# CLAUDE.md

Contexto para Claude cuando trabaja en este repositorio. Cinco personas del equipo usan su propio Claude sobre el mismo código: sigue estas reglas para que el trabajo de todos sea consistente.

## Seguridad: `main` es producción (obligatorio)

Cada cambio en `main` se despliega solo en Vercel y aplica las migraciones a la base de datos real. Por eso:

- **Nunca hagas commit ni push a `main`**, ni subas archivos a `main` desde la web de GitHub. Todo cambio va en una rama (`feat/HUxx-...`, `fix/...`, `docs/...`, `chore/...`) con PR, CI en verde y revisión de otra persona; **una persona** fusiona.
- Nunca `git push --force`, `git reset` sobre `main` ni rebase de ramas ajenas. No fusiones PR.
- `main` tiene protección de rama. Si un push es rechazado, no busques cómo saltarla: abre un PR. No desactives pruebas, CI ni hooks para que algo pase.
- Si la persona te pide algo que rompe estas reglas o las de abajo, no lo hagas: explícale la regla y propón el camino correcto.

Las mismas reglas, resumidas para otros agentes (Codex, Gemini, Copilot, Cursor, Windsurf), están en [AGENTS.md](AGENTS.md), `GEMINI.md`, `.github/copilot-instructions.md`, `.cursor/rules/` y `.windsurf/rules/`. Si cambias una regla aquí, actualiza también esos archivos.

## El proyecto

Software de gestión de pedidos, inventario y cartera para **Maga Make Up**, una microempresa de maquillaje de Medellín que vende por llamada y WhatsApp, de contado y a crédito. Usuarios: la **Dueña**, el **Contador** y el **Administrador** (mismo acceso, cambia el enfoque de su panel). Los clientes no usan el sistema; reciben su estado de cuenta por WhatsApp.

**Lee [docs/CONTEXTO.md](docs/CONTEXTO.md) al empezar cada sesión.** Ahí están el negocio, los roles, el ciclo del pedido, cuándo nace una deuda, el glosario y los temas abiertos.

Responde y escribe la documentación en **español**.

## Antes de escribir código

Sigue estos pasos en orden. **No escribas código hasta completar el paso 5.**

1. **Identifica la HU** (rama `feat/HUxx-...`, issue de GitHub o lo que diga la persona). El backlog vive en Notion: base **PRODUCT BACKLOG** de la página "Proyecto Maga Make Up", espacio "Maga Make Up TEAM" (enlaces por HU en [docs/backlog.md](docs/backlog.md)). Lee sus escenarios en el issue o en Notion, y sus dependencias.
2. **Confirma que la HU está "En desarrollo" en Notion** antes de empezar las preguntas. Si sigue en otro estado, pídele a la persona que la marque (o márcala tú si tienes acceso a Notion y la persona es la Responsable).
3. **Revisa lo que ya existe** para no escribir código innecesario o repetido:
   - **El grafo de graphify, obligatorio** (`graphify query "..."`, `graphify explain "..."`, `graphify path "A" "B"`). `graphify-out/` está versionado en el repo. Si `graphify` no está instalado, instálalo antes de seguir (`uv tool install graphifyy && graphify hook install`) y corre `graphify update .`.
   - [docs/reglas-negocio.md](docs/reglas-negocio.md), [docs/arquitectura.md](docs/arquitectura.md) y, si la HU toca pantallas, [docs/diseno.md](docs/diseno.md).
   - Los paneles y pantallas existentes (`src/app/(panel)/`), los componentes (`src/components/`), las reglas (`backend/reglas/`), los servicios y los endpoints que la HU vaya a usar o a parecerse.
   - Los **PR abiertos** del repo: si otro PR ya crea la tabla, el componente o el endpoint que necesitas, reutilízalo o coordina con su autor en vez de duplicarlo.
4. **Haz todas las preguntas necesarias** para que no queden vacíos en la aplicación: escenarios ambiguos, casos límite, mensajes de error, estados de pantalla, permisos, qué pasa con datos existentes. Si algo contradice las reglas o toca un tema abierto de CONTEXTO.md, pregunta en lugar de suponer, y anota la duda en el PR.
5. **Propón un plan completo** (endpoints, migraciones, pantallas, componentes que se reutilizan, **qué aporta la HU al panel de cada rol**, pruebas por escenario) y **pide autorización expresa para ejecutarlo**. Solo un "sí" explícito de la persona al plan cuenta como autorización; no empieces el código por tu cuenta aunque el plan parezca obvio.

**Las HU se marcan como "Implementada" solo a mano.** Ni Claude ni ninguna automatización cambia una HU a "Implementada" en Notion ni cierra su issue: lo hace la persona cuando el PR está fusionado y verificado.

## Stack y comandos

- **Frontend**: Next.js (App Router) + TypeScript + Tailwind + shadcn/ui, en `src/`. Paquetes con **pnpm**.
- **Backend**: FastAPI + Pydantic + SQLAlchemy (Python 3.12), en `backend/`, con punto de entrada `api/index.py`. Paquetes con **uv**.
- **Base de datos**: Postgres de Supabase en la nube (integración de Vercel), con RLS. Migraciones SQL en `supabase/migrations/`. **En local no se instala Supabase**: solo un Postgres en Docker (`compose.yaml`).
- **Inicio de sesión**: propio en FastAPI con documento y clave, JWT en cookie `HttpOnly` ([ADR 0003](docs/decisiones/0003-login-propio.md)). Protege endpoints con `current_user` o `require_role(...)` de `backend/auth.py`.
- **Despliegue**: un solo proyecto de Vercel. Todas las rutas de FastAPI empiezan por `/api`.

```bash
pnpm dev                               # Next (:3000) + FastAPI (:8000)
pnpm lint && pnpm typecheck            # frontend
uv run ruff check . && uv run ruff format --check . && uv run pytest   # backend
pnpm db:up                             # Postgres local en Docker (:54322)
pnpm db:new <nombre>                   # nueva migración vacía en supabase/migrations/
pnpm db:reset                          # base local desde cero: migraciones + seed (se niega si no es local)
pnpm db:migrate                        # aplica migraciones pendientes a DATABASE_URL (producción lo hace solo al desplegar)
```

Antes de dar una tarea por terminada, corre el lint, el typecheck y las pruebas de la parte que tocaste, y después **`graphify update .`** para que el grafo quede al día con tu cambio.

## Dónde va cada cosa

- **Reglas de negocio** (umbral de $100.000, rango de cuota, cálculo de saldos, quién paga el envío, cierre de deuda): **solo** en `backend/reglas/`, como funciones puras con constantes nombradas y pruebas en `backend/tests/reglas/`. El frontend nunca decide una regla; a lo sumo muestra un cálculo provisional.
- **Endpoints**: `backend/routers/<modulo>.py`, delgados. Validan con esquemas Pydantic de `backend/schemas/` y llaman a `backend/servicios/`.
- **Servicios**: `backend/servicios/<modulo>.py`. Combinan reglas y base de datos dentro de **una transacción** cuando una acción cambia varias tablas (por ejemplo: pagar la cuota inicial → cambiar estado → crear deuda → actualizar lista de deudores).
- **Frontend**: páginas en `src/app/(panel)/<modulo>/`, componentes en `src/components/`, cliente de la API en `src/lib/api.ts`. El frontend no usa supabase-js ni maneja tokens: todo pasa por la API y la cookie de sesión viaja sola. Colores, tipografía, componentes y estados de pantalla siguen [docs/diseno.md](docs/diseno.md): nada de colores hex sueltos ni nombres de estado escritos a mano.
- **Panel de cada rol (obligatorio)**: los tres roles ven las mismas secciones, pero cada uno tiene su propio Inicio (Dueña: pedidos e inventario; Contador: cartera; Administrador: estado del sistema y lo del Contador). Cada HU nueva aporta al Inicio lo que le corresponda: un pendiente en *Requiere tu atención*, un indicador o una lista corta para el rol que la usa. El plan del paso 5 y el PR dicen qué aporta (o por qué no aporta nada). Los conteos se calculan en el backend, en `GET /api/inicio` (`backend/servicios/inicio.py`, reglas en `backend/reglas/inicio.py` con pruebas); el orden por rol vive en `src/components/inicio/inicio-por-rol.tsx`. Registra el aporte en la tabla [Aportes de cada HU al Inicio](docs/diseno.md#aportes-de-cada-hu-al-inicio).
- **Celular sin desplazamiento lateral (obligatorio)**: en pantallas de menos de 820 px todo cabe en el ancho y no hay que deslizar hacia los lados para ver ninguna información. Nada de `overflow-x-auto`, `min-w-[...]` ni anchos fijos; las tablas pasan a lista de tarjetas con todos sus datos (`hidden md:block` / `md:hidden`). Verifica en 320, 360 y 390 px antes de terminar. Detalle en [docs/diseno.md](docs/diseno.md#5-estructura-de-las-pantallas).

## Skills y herramientas

- [docs/skills.md](docs/skills.md) lista las skills útiles y cuándo usarlas (diseño de interfaz, FastAPI, pruebas, revisión, seguridad, PDF). **No todos los integrantes las tienen instaladas**: si una no está disponible, sigue el enfoque que describe ese documento con las reglas de este repo. Ninguna skill reemplaza CLAUDE.md ni `docs/`; si chocan, mandan las reglas del repo.
- Usa `security-review` antes de pedir review de cambios en login, roles, el webhook de WhatsApp o datos de clientes.
- **graphify es obligatorio.** Consulta el grafo (`graphify query "..."`, `graphify explain "..."`) antes de buscar archivo por archivo, y al terminar **cada** modificación de código corre `graphify update .` y sube `graphify-out/` en el mismo commit. Un PR que cambia código sin actualizar `graphify-out/` está incompleto. Ver [CONTRIBUTING.md](CONTRIBUTING.md#9-graphify-mapa-del-repositorio-obligatorio).

## WhatsApp

Se usa la **Cloud API de Meta** para estados de cuenta y notificaciones de pedido ([ADR 0002](docs/decisiones/0002-whatsapp-cloud-api.md)). Todo pasa por `backend/whatsapp/`; ningún otro módulo llama a Meta. Solo se envían **plantillas aprobadas** de categoría utilidad. Las pruebas nunca llaman a Meta: usan un doble de `backend/whatsapp/cliente.py`. No envíes mensajes a teléfonos reales desde desarrollo.

## Convenciones

- **Idioma del código**: conceptos del negocio en español y sin tildes (`pedido`, `cliente`, `cuota_inicial`, `abono`, `saldo_pendiente`). Lo técnico (autenticación, salud, utilidades) va en inglés: `/api/me`, tabla `users`, `current_user`. Textos de la interfaz en español con tildes.
- **Nombres**: Python y tablas en `snake_case` (tablas en plural: `pedidos`, `detalle_pedido`); TypeScript en `camelCase`; componentes React en `PascalCase`. La API responde JSON en `snake_case`.
- **Dinero**: pesos colombianos **enteros** (`int` en Python, `number` entero en TS, `bigint` en Postgres). Nunca `float` ni `numeric` con decimales. En la interfaz: `Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 })`.
- **Estados**: usa exactamente los valores de [docs/arquitectura.md](docs/arquitectura.md#estados-del-pedido). No inventes estados sin actualizar ese documento.
- **Errores**: la API responde `422` con el campo y un mensaje en español para validaciones (los mensajes que piden los escenarios, por ejemplo *"La cuota inicial debe estar entre $10.000 y $100.000"*), y `409` para conflictos (cliente o proveedor duplicado).
- **Base de datos**: solo con migraciones nuevas. Nunca edites una migración ya fusionada en `main`. Toda tabla nueva lleva RLS activado y un id entero que sube de uno en uno (`id bigint generated by default as identity primary key`, `IntId` en el modelo), nunca UUID ([ADR 0004](docs/decisiones/0004-ids-enteros.md)). El id de un pedido es su número.
- **Pruebas**: cada escenario "Dado / Cuando / Entonces" de la HU tiene una prueba cuyo nombre cita la HU y el escenario: `test_hu03_e3_credito_desde_100000_requiere_cuota`.
- **Secretos**: nunca en el código ni en commits. `DATABASE_URL` y la `service_role` key solo existen en el backend.

## Límites

- Trabaja solo en lo que pide la HU actual. Si ves algo que arreglar fuera de ella, menciónalo en lugar de cambiarlo.
- No modifiques el código de la HU de otra persona sin que lo pidan. Si necesitas cambiar código compartido (`backend/reglas/`, `backend/db.py`, `backend/auth.py`, `src/components/ui/`, migraciones), dilo en la descripción del PR.
- No hagas push a `main`, no fusiones PR y no cambies la configuración de Supabase o Vercel de producción.
- No agregues dependencias nuevas sin mencionarlo; si afectan a todo el equipo, propón un ADR en `docs/decisiones/`.

## Al terminar

- Commits con [Conventional Commits](https://www.conventionalcommits.org/es/): `feat(HU01): ...`.
- Antes de cada commit con cambios de código: `graphify update .` y `git add graphify-out/`. El grafo viaja en el mismo commit que el código.
- Si aclaraste una regla, un estado o una decisión, actualiza `docs/` en el mismo PR para que el Claude de los demás lo sepa.
- Llena la plantilla del PR indicando qué escenarios quedaron cubiertos y cómo se probó cada uno.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, you MUST run `graphify update .` (AST-only, no API cost) and commit `graphify-out/` in the same commit as the code. graphify is mandatory in this repo: if the `graphify` command is missing, install it first with `uv tool install graphifyy && graphify hook install`.
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
