# Cómo trabajamos

Este repositorio es el canal compartido del equipo. Cada integrante trabaja con su propio Claude, así que **todo lo que el equipo necesite saber tiene que quedar aquí**: en el código, en `docs/` o en la descripción del PR. Lo que solo quede en una conversación de Claude se pierde para los demás.

Antes de tu primera HU, lee [docs/CONTEXTO.md](docs/CONTEXTO.md).

## 1. Tomar una historia de usuario

1. En Notion (base **PRODUCT BACKLOG** de "Proyecto Maga Make Up", espacio "Maga Make Up TEAM"), ponte como **Responsable** de la HU y cámbiala a **En desarrollo**. Hazlo **antes** de empezar la fase de preguntas con tu Claude, para que el equipo sepa que alguien ya la tomó.
2. Crea un issue en GitHub con la plantilla *Historia de usuario* (o reutiliza el existente) y asígnatelo. Copia ahí los escenarios de aceptación, para que tu Claude los tenga a mano.
3. Revisa en [docs/backlog.md](docs/backlog.md) de qué otras HU depende la tuya y coordina en el grupo antes de empezar.

4. Antes de escribir código, revisa lo que ya existe: el grafo de graphify, [docs/diseno.md](docs/diseno.md), los paneles y componentes existentes, las reglas y endpoints que vas a usar, y los **PR abiertos** (puede que otro ya esté creando la tabla, el componente o el endpoint que necesitas). Reutiliza en vez de repetir.

Una persona por HU. Si dos HU tocan la misma tabla, quien llegue primero crea la migración y el otro la reutiliza.

## 2. Ramas

`main` siempre está desplegable y está protegida: nadie hace push directo.

| Tipo | Formato | Ejemplo |
| --- | --- | --- |
| Historia de usuario | `feat/HUxx-nombre-corto` | `feat/HU01-registrar-pedido` |
| Corrección | `fix/descripcion-corta` | `fix/total-con-descuento` |
| Infraestructura, docs, configuración | `chore/descripcion-corta` | `chore/ci-pytest` |

```bash
git checkout main && git pull
git checkout -b feat/HU01-registrar-pedido
```

Actualiza tu rama con `main` a menudo (`git pull --rebase origin main`) para evitar conflictos grandes al final del sprint.

## 3. Commits

[Conventional Commits](https://www.conventionalcommits.org/es/) en español, con la HU entre paréntesis cuando aplique:

```
feat(HU01): registrar pedido con consecutivo y estado Registrado
fix(HU03): recalcular total al quitar un producto
test(HU04): rango de cuota inicial entre 10.000 y 100.000
chore: configurar pytest en CI
docs: aclarar RN02 en reglas de negocio
```

Commits pequeños y que pasen las pruebas. No subas `.env.local`, llaves ni datos reales de clientes.

## 4. Pull requests

1. Abre el PR contra `main` en cuanto tengas algo que mostrar; márcalo como *Draft* mientras no esté listo.
2. Llena la plantilla: HU, escenarios cubiertos, migraciones y capturas.
3. Requisitos para fusionar:
   - CI en verde (lint, tipos, pruebas y build).
   - **Una aprobación** de otro integrante.
   - Cada escenario de aceptación cubierto por una prueba o verificado en el preview de Vercel.
   - Si cambiaste una regla, un estado o el modelo de datos, actualizaste `docs/`.
4. Fusiona con **Squash and merge**. El título del PR queda como commit en `main`, así que úsalo con el formato de commits.
5. Al fusionar y verificar en producción, pasa **tú, a mano,** la HU a **Implementada** en Notion y cierra el issue. Ni Claude ni ninguna automatización marca una HU como implementada.

### Revisar el PR de otra persona

- Abre el preview de Vercel y prueba los escenarios de la HU.
- Revisa que las reglas usen `backend/reglas/` y no números escritos a mano en endpoints o pantallas.
- Si el PR toca pantallas, revisa que siga [docs/diseno.md](docs/diseno.md): tokens de color, estados de pantalla (cargando, vacío, error, sin permiso) y capturas en escritorio y celular.
- Revisa que las migraciones no borren datos ni modifiquen migraciones ya fusionadas.
- Si tienes la skill, pídele a tu Claude un `code-review` del PR (ver [docs/skills.md](docs/skills.md)).

## 5. Base de datos

- Todo cambio de esquema es una migración en `supabase/migrations/` creada con `pnpm db:new <nombre>`. **Nunca** cambies tablas desde el panel de Supabase de producción.
- Las migraciones fusionadas no se editan: si algo está mal, se crea una migración nueva.
- Al fusionar en `main`, el despliegue de producción aplica solo las migraciones nuevas (`scripts/migrate.mjs`). Prueba la tuya con `pnpm db:reset` (Postgres local de `pnpm db:up`) antes del PR: si falla en producción, el despliegue no sale.
- Los datos de prueba van en `supabase/seed.sql` y son ficticios (nada de teléfonos reales).
- Toda tabla nueva tiene Row Level Security activado en la misma migración.
- El modelo acordado está en [docs/arquitectura.md](docs/arquitectura.md#modelo-de-datos-propuesta-inicial). Si necesitas otra columna o tabla, actualízalo en el mismo PR.

## 6. Pruebas

- Las reglas de negocio son funciones puras en `backend/reglas/` con pruebas pytest en `backend/tests/reglas/`. Cada escenario "Dado / Cuando / Entonces" que dependa de una regla tiene su prueba.
- Los endpoints se prueban en `backend/tests/api/` con el `TestClient` de FastAPI.
- Nombra las pruebas con la HU y el escenario: `test_hu03_e3_credito_desde_100000_requiere_cuota`.
- Las pruebas nunca llaman a Meta (WhatsApp) ni a la base de datos de producción.

```bash
uv run pytest                 # todo el backend
uv run pytest -k hu03         # solo una HU
```

## 7. Trabajar con Claude

Cada integrante usa su propio Claude, que lee [CLAUDE.md](CLAUDE.md) al abrir el repo. Para que todos los Claude trabajen igual:

- Pídele que lea la HU (issue o Notion), [docs/CONTEXTO.md](docs/CONTEXTO.md) y [docs/reglas-negocio.md](docs/reglas-negocio.md) antes de escribir código.
- **Primero las preguntas.** Con la HU ya en *En desarrollo*, Claude debe hacer todas las preguntas necesarias para que no queden vacíos en la aplicación (casos límite, mensajes, estados de pantalla, permisos). Respóndelas o llévalas al grupo o al PO.
- **Luego el plan, y autorización expresa.** Cuando el plan esté completo, Claude te pide permiso explícito para ejecutarlo. No escribe código hasta que digas que sí.
- Claude revisa antes graphify (obligatorio), [docs/diseno.md](docs/diseno.md), los paneles existentes y los PR abiertos, para no escribir código repetido.
- Revisa tú el diff antes de hacer commit. Tú eres responsable del código, no Claude.
- Si Claude descubre algo que el equipo debe saber (una decisión, una regla aclarada), que lo agregue a `docs/` en el mismo PR.
- Las skills útiles están en [docs/skills.md](docs/skills.md). No todos las tienen; no son obligatorias.

## 8. Decisiones técnicas

Las decisiones que afectan a todo el equipo (librerías nuevas, cambios de estructura, integraciones) se registran como ADR en `docs/decisiones/NNNN-titulo.md` con la [plantilla](docs/decisiones/0000-plantilla.md) y se aprueban en un PR como cualquier otro cambio.

## 9. graphify: mapa del repositorio (obligatorio)

[graphify](https://github.com/Graphify-Labs/graphify) construye un grafo de conocimiento del repositorio (código, docs y cómo se conectan) para que Claude responda preguntas como "¿qué toca la regla RN01?" o "¿qué depende de la tabla `deudas`?" sin leer archivo por archivo.

**Su uso es obligatorio** (decisión de Sergio, 30 nov 2026): todos lo instalan, Claude lo consulta antes de escribir código y **cada modificación de código termina actualizando el grafo**. `graphify-out/` se sube al repo, así el grafo de `main` siempre corresponde al código de `main`.

### Instalación (una vez por equipo)

El repo ya trae la skill y los hooks de Claude en `.claude/` (instalados con `graphify install --project`). Cada integrante corre:

```bash
uv tool install graphifyy      # el paquete se llama graphifyy, con doble y
graphify hook install          # hooks de git (post-commit, post-checkout, post-merge, post-rewrite) y merge driver de graph.json
```

Si tu Claude no encuentra el comando `graphify`, debe instalarlo antes de seguir.

### Al terminar cada modificación de código

```bash
graphify update .              # reconstruye el grafo del código (sin IA, gratis, determinista)
git add graphify-out/          # el grafo va en el mismo commit que el código
```

- Un PR que cambia código sin actualizar `graphify-out/` está incompleto.
- El hook `post-commit` vuelve a construir el grafo después del commit. Si corriste `graphify update .` antes, el resultado es idéntico y no deja cambios; si no, te deja `graphify-out/` modificado: súbelo en un commit `chore: actualizar grafo de graphify`.
- Después de `git pull` o de cambiar de rama, el hook lo reconstruye solo. Si ves `graphify-out/` modificado, súbelo con tu siguiente commit.
- Si cambiaron documentos de `docs/` y quieres el grafo semántico de su contenido, en Claude Code corre `/graphify . --update` (gasta tokens de tu plan; no es obligatorio en cada cambio).
- Conflictos en `graphify-out/graph.json`: el merge driver que registra `graphify hook install` los une solo. Si no lo tienes, resuelve con `graphify update .` y súbelo.

### Consultar

```bash
graphify query "cuándo se genera la deuda"
graphify explain "RN01"
graphify path "al_cambiar_estado" "Deuda"
```

### Qué se sube y qué no

Se suben `graphify-out/graph.json`, `graphify-out/GRAPH_REPORT.md` y `graphify-out/graph.html` (vista interactiva: ábrela en el navegador). No se suben la caché ni el estado local (`graphify-out/cache/`, `graphify-out/manifest.json`, `graphify-out/.graphify_*`), que guardan fechas de tu máquina; ya están en `.gitignore`.
