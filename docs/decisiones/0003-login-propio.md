# 0003 · Inicio de sesión propio con número de documento y clave

- **Estado**: aceptada
- **Fecha**: 2026-11-29
- **Decide**: Sergio Muñoz Marín

## Contexto

La Dueña y el Contador deben entrar con su **número de documento y una clave**, no con correo. El [ADR 0001](0001-stack.md) proponía Supabase Auth (correo y contraseña). Se podía simular el documento como un correo interno sobre Supabase Auth, pero Sergio prefirió que el backend maneje el inicio de sesión directamente.

## Decisión

FastAPI maneja la autenticación:

- Tabla `users` (`document` único, `name`, `role` `duena` | `contador`, `password_hash`, `is_active`, `failed_attempts`, `locked_until`). La clave se guarda solo como hash **Argon2id** (`argon2-cffi`).
- `POST /api/auth/login` valida documento y clave y devuelve un **JWT HS256** firmado con `SESSION_SECRET`, válido 12 horas, en la cookie `maga_session` (`HttpOnly`, `Secure`, `SameSite=Lax`, `Path=/`). El token lleva el id del usuario y una huella de su hash de clave: si la clave cambia, las sesiones abiertas dejan de servir.
- `POST /api/auth/logout` borra la cookie. `GET /api/me` devuelve `document`, `name` y `role`.
- Tras **5 intentos fallidos** el usuario queda bloqueado **15 minutos** (`429`). Documento inexistente y clave incorrecta responden igual (`401`, mismo tiempo de respuesta).
- No hay registro público: las cuentas se crean o se les cambia la clave con `backend/scripts/create_user.py`.
- Supabase se sigue usando para **Postgres** (y Storage si hace falta), no para Auth. El frontend no usa supabase-js.
- Lo técnico (rutas de autenticación, tabla `users`, módulos de seguridad) va en inglés; los conceptos del negocio siguen en español (CLAUDE.md).

## Consecuencias

- El documento es el usuario de verdad, sin correos inventados.
- El frontend nunca ve el token (cookie `HttpOnly`), así que un script inyectado no lo puede robar. Como Vercel sirve frontend y API en el mismo dominio, la cookie llega sola a `/api/*`.
- El equipo mantiene código de seguridad: hash de claves, firma de tokens, bloqueo por intentos. Cualquier cambio en `backend/auth.py`, `backend/security/` o `backend/servicios/auth.py` pasa por `security-review`.
- Hay que cargar `SESSION_SECRET` en Vercel (Production y Preview), con al menos 32 caracteres aleatorios. Rotarlo cierra todas las sesiones.
- RLS sigue activo en todas las tablas y sin políticas: Supabase Auth no participa, así que `auth.uid()` no sirve en políticas.
- No hay recuperación de clave por correo: se restablece con el script.
- Las tres cuentas iniciales (Dueña, Contador y Administrador) vienen en una migración con una clave temporal conocida, que se debe cambiar en el primer inicio de sesión. Como la clave está en el repositorio, hay que entrar y cambiarla en cuanto se aplique la migración en producción: hasta entonces, quien lea el repo podría entrar primero. Decisión de Sergio del 2026-11-29.

## Alternativas consideradas

- **Supabase Auth con correo interno** (`<documento>@usuarios.maga.local`): menos código propio, pero el documento queda disfrazado de correo y depende de que nadie cambie esa convención en dos sitios.
- **Token en `localStorage`** con encabezado `Authorization`: más simple de llamar, pero expuesto a XSS.
