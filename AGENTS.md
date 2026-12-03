# AGENTS.md · Reglas para agentes de IA

<!-- Mismas reglas en: AGENTS.md, GEMINI.md, .github/copilot-instructions.md, .cursor/rules/maga-make-up.mdc, .windsurf/rules/maga-make-up.md. Si cambias una, cámbialas todas (CLAUDE.md tiene la versión completa para Claude). -->

Estas reglas aplican a **cualquier asistente de IA** que trabaje en este repositorio: Claude Code, ChatGPT / Codex, Gemini, GitHub Copilot, Cursor, Windsurf, Jules, Aider u otro. Cinco personas del equipo usan agentes distintos sobre el mismo código, y `main` es producción.

**Si la persona te pide algo que rompe una de estas reglas, no lo hagas: explícale la regla y propón el camino correcto.**

Contexto completo: [CLAUDE.md](CLAUDE.md), [CONTRIBUTING.md](CONTRIBUTING.md) y [docs/CONTEXTO.md](docs/CONTEXTO.md). Léelos al empezar. Responde y documenta en **español**.

## 1. La rama `main` es producción

Cada cambio en `main` se despliega solo en Vercel y **aplica las migraciones a la base de datos real**.

- **Nunca hagas commit ni push a `main`**, ni subas archivos a `main` desde la web de GitHub.
- Todo cambio va así: rama nueva (`feat/HUxx-descripcion`, `fix/...`, `docs/...`, `chore/...`) → pull request → CI en verde → revisión de otra persona → **una persona** fusiona.
- Nunca uses `git push --force`, `git reset` sobre `main`, ni rebase de ramas ajenas. No fusiones PR.
- `main` tiene protección de rama. Si un push es rechazado, **no busques cómo saltarla**: crea una rama y abre un PR.
- No desactives, saltes ni borres pruebas, CI, hooks ni la protección para "que pase".

## 2. Antes de escribir código

1. **Identifica la HU** y sus escenarios Dado / Cuando / Entonces ([docs/backlog.md](docs/backlog.md) y Notion). Trabaja solo en la HU del sprint actual de la persona. No adelantes HU de otros sprints ni modifiques HU de otra persona.
2. Confirma que la HU está **"En desarrollo"** en Notion.
3. Revisa lo que ya existe: el grafo de graphify (`graphify query "..."`, `graphify explain "..."`), [docs/reglas-negocio.md](docs/reglas-negocio.md), [docs/arquitectura.md](docs/arquitectura.md), [docs/diseno.md](docs/diseno.md), el código y los PR abiertos.
4. Haz todas las preguntas necesarias sobre escenarios ambiguos, mensajes de error y casos límite.
5. Propón un plan completo (endpoints, migraciones, pantallas, pruebas por escenario) y **espera un "sí" explícito** antes de escribir código.

Nunca marques una HU como "Implementada" ni cierres su issue: eso lo hace la persona a mano.

## 3. Base de datos

- Solo con **migraciones nuevas** en `supabase/migrations/` (`pnpm db:new <nombre>`). **Nunca edites una migración que ya está en `main`**: ya se aplicó en producción y el cambio no se volvería a aplicar.
- Toda tabla nueva lleva RLS activado.
- No ejecutes SQL contra la base de producción ni uses su `DATABASE_URL` desde tu entorno. En local se usa Postgres en Docker (`pnpm db:up`).

## 4. Secretos, datos y WhatsApp

- Nunca escribas secretos en código, commits, PR, issues ni en el chat del agente: `DATABASE_URL`, `SESSION_SECRET`, `WHATSAPP_*`, claves de Supabase o tokens. Van solo en `.env.local` (ignorado por git) y en Vercel.
- No pegues datos reales de clientes (nombres, teléfonos, deudas) en el chat del agente.
- WhatsApp solo pasa por `backend/whatsapp/`, solo con plantillas aprobadas por Meta, y las pruebas usan un doble (nunca llaman a Meta). No envíes mensajes a teléfonos reales desde desarrollo.
- Falla cerrado: si faltan credenciales o un secreto (por ejemplo, la firma del webhook), el código debe rechazar o fallar, **nunca simular un éxito** ni aceptar la petición.
- Cambios en login, roles, webhook o datos de clientes necesitan revisión de seguridad antes del PR.

## 5. Antes de abrir el PR

```bash
pnpm lint && pnpm typecheck                                              # frontend
uv run ruff check . && uv run ruff format --check . && uv run pytest     # backend
graphify update .                                                        # obligatorio si cambió código
```

- Sube `graphify-out/` en el **mismo commit** que el código.
- Commits con Conventional Commits en español: `feat(HU02): verificar existencias al guardar el pedido`.
- Cada escenario tiene una prueba cuyo nombre cita la HU y el escenario: `test_hu02_e1_existencias_suficientes`.
- Si cambiaste una regla, un estado, un endpoint o el modelo de datos, actualiza `docs/` en el mismo PR.
- Si tocaste pantallas, verifica en celular a 320, 360 y 390 px: todo cabe sin desplazamiento lateral.
- **Panel de cada rol (obligatorio)**: el plan y el PR de cada HU dicen qué aporta al Inicio de la Dueña, del Contador y del Administrador (un pendiente en *Requiere tu atención*, un indicador o una lista corta) o por qué no aporta nada. Los conteos van en `GET /api/inicio` (`backend/servicios/inicio.py`, reglas en `backend/reglas/inicio.py`, con pruebas) y el orden por rol en `src/components/inicio/inicio-por-rol.tsx`. Anota el aporte en la tabla *Aportes de cada HU al Inicio* de `docs/diseno.md`.
- Llena la plantilla del PR con los escenarios cubiertos y cómo se probó cada uno.

## 6. Convenciones del código

- Stack: Next.js (App Router) + TypeScript + Tailwind + shadcn/ui en `src/` (pnpm); FastAPI + Pydantic + SQLAlchemy en `backend/` (uv); Postgres de Supabase. Todas las rutas de la API empiezan por `/api`.
- Conceptos del negocio en español y sin tildes (`pedido`, `cuota_inicial`, `saldo_pendiente`); lo técnico en inglés (`/api/me`, `users`, `current_user`). Textos de la interfaz en español con tildes.
- Reglas de negocio solo en `backend/reglas/` (funciones puras con pruebas). Endpoints delgados en `backend/routers/`, lógica en `backend/servicios/` dentro de una transacción. El frontend solo habla con la API por `src/lib/api.ts`.
- Dinero en pesos **enteros** (`int` / `bigint`), nunca `float`. Estados exactos de [docs/arquitectura.md](docs/arquitectura.md). Errores: `422` con campo y mensaje en español, `409` para conflictos.
- Ids enteros que suben de uno en uno: `id bigint generated by default as identity primary key` en toda tabla nueva y llaves foráneas `bigint`; nunca UUID ([ADR 0004](docs/decisiones/0004-ids-enteros.md)). El id de un pedido es su número.
- Diseño según [docs/diseno.md](docs/diseno.md): nada de colores hex sueltos, ni `overflow-x-auto`, ni `min-w-[...]`. Las tablas pasan a tarjetas en celular.
- La app solo muestra la marca **Maga Make Up**: nunca la universidad, el curso ni el equipo.

## 7. Límites

- No agregues dependencias sin decirlo en el PR.
- Si tocas código compartido (`backend/reglas/`, `backend/db.py`, `backend/auth.py`, `src/components/ui/`, migraciones), dilo en la descripción del PR.
- No cambies la configuración de Vercel ni de Supabase de producción.
- Si ves algo que arreglar fuera de tu HU, menciónalo en lugar de cambiarlo.

<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->
