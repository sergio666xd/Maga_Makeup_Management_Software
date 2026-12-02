## Historia de usuario

HU: <!-- HUxx - Nombre --> · Issue: closes #<!-- número -->

## Qué cambia

<!-- Dos o tres frases: qué puede hacer ahora la Dueña o el Contador. -->

## Escenarios de aceptación

<!-- Uno por línea, como están en el backlog. Marca cómo se verificó cada uno. -->

- [ ] E1 · <!-- título --> · prueba: `test_huxx_e1_...` / verificado en preview
- [ ] E2 · <!-- título --> ·

## Base de datos

- [ ] Sin cambios de esquema
- [ ] Migración nueva: `supabase/migrations/...` (RLS activado)

## Checklist

- [ ] La HU estaba en *En desarrollo* en Notion antes de empezar
- [ ] Leí `docs/CONTEXTO.md` y `docs/reglas-negocio.md` para esta HU
- [ ] Resolví las preguntas de la HU y la persona autorizó expresamente el plan antes del código
- [ ] Revisé graphify, `docs/diseno.md`, los paneles existentes y los PR abiertos para no duplicar código
- [ ] Las reglas de negocio están en `backend/reglas/` con sus pruebas
- [ ] Si toqué pantallas: seguí `docs/diseno.md` (tokens, estados de pantalla, capturas en escritorio y celular)
- [ ] Dije qué aporta esta HU al Inicio de cada rol (Dueña, Contador, Administrador) y lo anoté en *Aportes de cada HU al Inicio* de `docs/diseno.md`, o expliqué por qué no aporta nada
- [ ] Si toqué pantallas: en celular (320, 360 y 390 px) todo cabe sin deslizar hacia los lados y no se esconde información
- [ ] Lint, tipos y pruebas pasan en local
- [ ] Corrí `graphify update .` y subí `graphify-out/` con el código (obligatorio si cambió código)
- [ ] Actualicé `docs/` si cambió una regla, un estado o el modelo de datos
- [ ] No hay secretos ni datos reales de clientes

## Capturas o video

<!-- De la pantalla nueva en el preview de Vercel. -->

## Notas para quien revisa

<!-- Dudas, decisiones tomadas, código compartido que se tocó. La HU se pasa a Implementada en Notion a mano, después de fusionar. -->
