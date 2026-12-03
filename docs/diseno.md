# Guía de diseño de la interfaz

Reglas visuales y de interacción del panel de Maga Make Up. Valen para **toda HU que toque pantallas**. Salen de la propuesta aprobada por el equipo el 29 nov 2026 y de los colores del logo (`logo.jpeg`, carpeta de Drive *Planeacion_Maga_Make_Up*).

- **Propuesta visual (mockup interactivo)**: [Maga Make Up · Panel de gestión](https://claude.ai/artifact/17gJ9y3we981XpRcdzc3qz). Tiene el panel de escritorio (Inicio, Pedidos, Nuevo pedido, Cartera, Inventario, Envíos WhatsApp) y la *Ruta de cobro* en celular. Si no puedes abrirlo, pídele acceso a Sergio.
- Cuando el mockup y este documento no coincidan, **manda este documento**. Cuando este documento y las reglas de negocio no coincidan, mandan [reglas-negocio.md](reglas-negocio.md) y [arquitectura.md](arquitectura.md).
- Si necesitas algo que aquí no está (un color, un componente, un patrón), agrégalo en este archivo en el mismo PR y menciónalo en la descripción.

---

## 1. Principios

1. **Para tres roles que trabajan rápido.** La Dueña registra pedidos mientras habla por WhatsApp; el Contador revisa cartera; el Administrador cuida que WhatsApp y el sistema funcionen. Cada pantalla tiene **una acción principal** evidente y el resto queda en segundo plano.
2. **El sistema dice qué sigue.** Un pedido siempre muestra su estado y el botón del siguiente paso (registrar cuota, verificar despacho, registrar entrega). Si no se puede avanzar, el botón queda deshabilitado **con el motivo escrito** al lado.
3. **El dinero se lee de un vistazo.** Montos en pesos enteros, alineados a la derecha, con números tabulares.
4. **Las reglas las decide el backend.** La interfaz puede mostrar un cálculo provisional (total mientras se arma el pedido, "requiere cuota inicial"), pero el valor que se guarda y los mensajes de error vienen de la API (`422` con el campo y el mensaje).
5. **Sin relleno.** Nada de métricas inventadas, textos de ejemplo ni controles que no hacen nada. Si una función no existe todavía, no se dibuja (o se marca "Propuesta", como los avisos de pedido por WhatsApp).

## 2. Colores

Paleta sacada del logo: fondo crema, texto ciruela y el rosa de la flor de loto como acento.

| Token | Hex | Uso |
| --- | --- | --- |
| `--background` | `#F4ECE7` | Fondo de la app (crema del logo) |
| `--card` | `#FFFDFB` | Tarjetas, tablas, paneles laterales, menús |
| `--foreground` | `#3B1D2A` | Texto principal (ciruela de "Maga") |
| `--muted-foreground` | `#6E5360` | Texto secundario, etiquetas, encabezados de tabla |
| `--primary` | `#A63D62` | Botón principal, foco, ítem activo del menú, enlaces |
| `--primary-hover` | `#8E2F51` | Hover y presionado del botón principal |
| `--primary-foreground` | `#FFFFFF` | Texto sobre el botón principal |
| `--accent` | `#F7DCE4` | Fondos suaves de marca (aviso de quincena, fila seleccionada `#FBEFF3`) |
| `--secondary` | `#3B1D2A` | Botón oscuro (acción fuerte secundaria) con texto `#FFF7F3` |
| `--muted` | `#EFE5E0` | Fondo de controles segmentados, chips, barras vacías |
| `--border` | `#E1D0C8` | Bordes de botones secundarios y campos |
| `--border-soft` | `#F1E6E1` | Divisores entre filas |
| `--destructive` | `#B3261E` | Errores de validación (borde del campo y mensaje `#A0231B`) |

Todas las combinaciones de texto de la tabla cumplen contraste AA (4,5:1) sobre `--card` y `--background`. No uses el rosa claro (`#E7B3C4`, `#F3C6D3`) para texto; solo para decoración.

### Colores de estado

Se usan **solo** para estados y siempre llevan texto (y un punto), nunca color solo.

| Tono | Fondo | Texto | Para |
| --- | --- | --- | --- |
| Neutro | `#EFE6E2` | `#5E4752` | Registrado, Por enviar |
| Advertencia | `#FBEDD0` | `#774B00` | Cuota inicial por fijar, Esperando cuota inicial, Pendiente de pago |
| Marca | `#F8DDE6` | `#8E2F51` | Cuota Inicial Abonada |
| Información | `#E0EBF7` | `#1F5A8E` | Autorizado, Despachado, Enviando |
| Ciruela | `#EDE0F0` | `#5A2E69` | Listo para recoger |
| Éxito | `#DFF0E5` | `#22603C` | Entregado, Pagado, Al día, Entregado/Leído (WhatsApp) |
| Apagado | `#F1EBE8` | `#6E5D65` | Cerrado |
| Error | `#FBE0DD` | `#A0231B` | No se pudo enviar, Faltan N unidades |

### Tokens para shadcn/ui

La tarea SETUP copia esto en `src/app/globals.css` (Tailwind v4). Ninguna pantalla escribe colores hex sueltos: usa las clases de Tailwind que salen de estos tokens (`bg-primary`, `text-muted-foreground`, etc.).

```css
:root {
  --radius: 0.625rem; /* 10px: botones y campos */
  --background: #F4ECE7;
  --foreground: #3B1D2A;
  --card: #FFFDFB;
  --card-foreground: #3B1D2A;
  --popover: #FFFDFB;
  --popover-foreground: #3B1D2A;
  --primary: #A63D62;
  --primary-foreground: #FFFFFF;
  --secondary: #3B1D2A;
  --secondary-foreground: #FFF7F3;
  --muted: #EFE5E0;
  --muted-foreground: #6E5360;
  --accent: #F7DCE4;
  --accent-foreground: #3B1D2A;
  --destructive: #B3261E;
  --border: #E1D0C8;
  --input: #DCCAC2;
  --ring: #A63D62;
  --chart-1: #B4466A; /* crédito */
  --chart-2: #2F7FC0; /* contado */
}
```

Por ahora **no hay modo oscuro**. Si se agrega, se define con sus propios valores (no invirtiendo estos) y se documenta aquí.

## 3. Tipografía

| Uso | Fuente | Tamaño / peso |
| --- | --- | --- |
| Título de página | **Lora** | 30 px, 600 |
| Título de tarjeta o panel | Lora | 19–22 px, 600 |
| Cifras grandes (KPI, saldo) | Lora con `tabular-nums` | 30–36 px, 600 |
| Texto de interfaz | **Poppins** | 14 px, 400 |
| Etiquetas, encabezados de tabla, ayudas | Poppins | 12–12,5 px, 500 |
| Sobretítulo (fecha, sección) | Poppins mayúsculas, `tracking-wide` | 12 px, 500 |

- Cargar con `next/font/google` (`Lora` pesos 500 y 600; `Poppins` 400, 500 y 600). No se agrega ningún paquete.
- Todo número que cambia o se compara (montos, cantidades, consecutivos) lleva `tabular-nums`.
- Títulos con `text-balance`; párrafos con `text-pretty`.
- Lora solo para títulos y cifras. Nunca para párrafos, botones ni tablas.

## 4. Espaciado, radios y sombras

- Escala de espacio de Tailwind (múltiplos de 4 px). Separación entre tarjetas: `gap-4` (16 px). Relleno de tarjeta: `p-5` (20 px). Margen de página: 32 px en escritorio, 16 px en celular.
- Radios: campos y botones **10 px** (`rounded-[10px]`, o `rounded-lg` con `--radius`), tarjetas **16 px**, aviso destacado 20 px, chips y badges `rounded-full`. Un elemento dentro de otro usa radio = radio exterior − relleno.
- Las tarjetas no llevan borde grueso: sombra suave en capas (`0 0 0 1px rgb(59 29 42 / .06), 0 6px 16px -6px rgb(59 29 42 / .08)`). Los bordes se reservan para divisores, campos y estados (seleccionado, error).
- Sin degradados, sin bordes de color a la izquierda de las tarjetas, sin emojis.

## 5. Estructura de las pantallas

- **Menú lateral** (fondo crema) con el logo, las secciones y, abajo, el nombre y rol de quien inició sesión. *Configuración* solo aparece para el Administrador. Ítem activo: fondo `--card` y el ícono en `--primary`. Al lado de Pedidos, Cartera e Inventario va un contador (pedidos en curso, deudores, productos con faltantes).
- **Contenido**: ancho máximo 1240 px, centrado. Encabezado con sobretítulo (sección o fecha), título en Lora y, a la derecha, la acción principal.
- **Detalle y formularios largos** (detalle de pedido, nuevo pedido): panel lateral derecho de 480 px (`PanelLateral` de `src/components/panel-lateral.tsx`) en lugar de página nueva, para no perder la lista. La acción del panel va fija abajo.
- **Ventanas modales: siempre con `PanelLateral`** (o un componente que cierre su `<dialog>` igual que él). No uses `showModal()` ni un `<dialog>` propio, ni el `Sheet` o el `Dialog` de shadcn, sin cerrarlo en la limpieza del `useEffect`. Con `cacheComponents`, Next no desmonta la página al navegar: la deja oculta y solo corre la limpieza de sus efectos. Una ventana modal que siga abierta deja inerte la página nueva y ningún botón responde (issue #30, PR #31).
- **Celular** (< 820 px, prefijo `md:` de Tailwind, definido en `globals.css`). **Regla obligatoria (decisión de Sergio, 30 nov 2026): en celular todo cabe en el ancho de la pantalla y nunca hay que deslizar hacia los lados para ver información**, ni en la página ni dentro de una caja. Por eso:
  - **Nada de `overflow-x-auto`, `min-w-[...]` ni anchos fijos** que obliguen a desplazarse de lado. Prohibido también en tablas.
  - **Las tablas se convierten en lista de tarjetas** por debajo de `md`: la tabla va con `hidden md:block` y la lista con `md:hidden`. Cada tarjeta muestra **todos** los datos de la fila (nada se esconde en celular): arriba lo que identifica (número o cliente) y el estado o el monto principal a la derecha; abajo los datos secundarios en una línea de 12 px que puede partirse. Ejemplos: `src/components/pedidos/lista-pedidos.tsx` y `src/components/cartera/lista-deudas.tsx`.
  - El **menú** pasa a una **barra fija abajo** (decisión de Sergio, 2 dic 2026): cinco posiciones iguales con ícono de 20 px y nombre de 11 px, 64 px de alto más `env(safe-area-inset-bottom)`, fondo crema con borde superior suave. La sección activa lleva su ícono en `--primary` sobre una píldora `--estado-marca`. Arriba solo quedan el logo y *Cerrar sesión*. El contenido deja espacio abajo para la barra, y los toasts suben por encima de ella. Cuando haya más de cinco secciones, la quinta posición pasa a ser **Más** y abre una hoja con el resto. Implementado en `src/components/menu-panel.tsx`.
  - Botones con texto largo en el encabezado pasan a solo ícono con `aria-label` (p. ej. *Cerrar sesión*), con área de toque de 44 px.
  - Textos largos (nombres, direcciones) se parten con `break-words` y los contenedores flexibles llevan `min-w-0`; montos, teléfonos y fechas no se parten (`whitespace-nowrap` o `shrink-0`).
  - Se verifica en **320, 360 y 390 px** de ancho: `document.documentElement.scrollWidth` debe ser igual al ancho de la ventana y ningún elemento debe salirse ni tener desplazamiento horizontal. Las capturas de celular del PR se toman a 360 o 390 px.
- La *Ruta de cobro* está pensada para celular: tarjetas por cliente agrupadas por centro comercial y un formulario de abono en hoja inferior.

Secciones del menú y su ruta (`src/app/(panel)/...`):

| Sección | Ruta | HU principales |
| --- | --- | --- |
| Inicio | `/` | Resumen; se arma con lo que ya exista de cada HU |
| Pedidos | `/pedidos` | HU01, HU02, HU03, HU04, HU05, HU08, HU09 |
| Clientes | `/clientes` | Sección de apoyo sin HU (pedido de Sergio, 2 dic 2026): lista con saldo, datos editables, pedidos del cliente y *Nuevo pedido* con el cliente elegido |
| Cartera | `/cartera` | HU10, HU11, HU13, HU14, HU15, HU16 |
| Inventario | `/inventario` | HU02, HU07 |
| Proveedores y compras | `/proveedores`, `/compras` | HU05, HU06, HU07 |
| Envíos WhatsApp | `/envios` | HU12 (y avisos de pedido cuando tengan HU) |
| Configuración (solo Administrador) | `/configuracion` | Sin HU todavía: Cloud API, plantillas y estado del sistema (ver sección 6) |

Una sección aparece en el menú cuando su primera HU está en `main` (Clientes, que no tiene HU, cuando su PR está en `main`).

### Paneles por rol

Hay tres roles: **Dueña**, **Contador** y **Administrador**. Los tres pueden ver y hacer lo mismo en pedidos, cartera, inventario, proveedores y envíos; no se esconden secciones ni botones de negocio según el rol. Lo que cambia es el **enfoque de su Inicio**: el saludo, qué aparece primero en *Requiere tu atención* y las listas cortas de abajo.

Estructura del Inicio (`src/components/inicio/inicio-por-rol.tsx`, datos de `GET /api/inicio`):

1. **Saludo** con el rol y una línea sobre su enfoque.
2. Solo Administrador: tarjeta **Estado del sistema** (API en línea y versión).
3. **Indicadores**, iguales para los tres: cartera por cobrar, clientes con saldo, pedidos en curso y productos agotados. En celular van en dos columnas y la cartera ocupa el ancho completo.
4. **Requiere tu atención**: una fila por pendiente con su cantidad, en el orden del rol, que lleva a la lista ya filtrada. Solo aparecen los que tienen algo; si no hay ninguno, "Todo al día: no hay pendientes para ti" con check verde.
5. **Listas cortas** del rol (hasta 5 filas) con un enlace a la sección completa.

| Rol | Requiere tu atención (en este orden) | Listas cortas | Exclusivo |
| --- | --- | --- | --- |
| Dueña | Pedidos sin cuota inicial fijada, pedidos esperando el pago de la cuota inicial, pedidos de contado sin pago confirmado, pedidos que necesitan compra al proveedor, productos agotados | Productos agotados; accesos rápidos a Pedidos, Clientes, Inventario y Cartera | — |
| Contador | Deudas abiertas hace más de 30 días, productos agotados | Clientes con más saldo; deudas de más de 30 días (abren el estado de cuenta) | — |
| Administrador | Lo mismo que el Contador | Lo mismo que el Contador y, al final, los datos de demostración del sprint 1 | Estado del sistema; sección **Configuración** cuando exista |

Los conteos y saldos los calcula el backend; el frontend solo los ordena según `role` de `/api/me`.

#### Aportes de cada HU al Inicio

**Regla del equipo (Sergio, 2 dic 2026):** cada HU nueva aporta al Inicio de cada rol lo que le corresponda, para que los paneles crezcan con la app. El plan de la HU dice qué aporta (o por qué no aporta nada), el PR lo entrega con sus pruebas y aquí se anota. Si el aporte es para un rol que hoy no lo tiene, agrégalo también a la tabla de arriba.

| HU | Dueña | Contador / Administrador |
| --- | --- | --- |
| HU01, HU03 | Pedidos en curso; pedidos sin cuota inicial fijada; pedidos esperando el pago de la cuota inicial; contado sin pago confirmado | Pedidos en curso |
| HU02, inventario | Pedidos que necesitan compra; productos agotados (pendiente y lista) | Productos agotados |
| HU10, HU11 | Cartera por cobrar; clientes con saldo | Cartera por cobrar; clientes con saldo; clientes con más saldo; deudas de más de 30 días |
| HU04 (pendiente) | Al fijar la cuota, el pedido sale de *sin cuota inicial fijada*; al registrar su pago, sale de *esperando el pago de la cuota inicial* | — |
| HU07 (pendiente) | — | Llegada de productos a bodega por registrar |
| HU08 (pendiente) | Pedidos listos para despachar, en camino o listos para recoger | — |
| HU09 (pendiente) | Al confirmar el pago, el pedido sale de *contado sin pago* | — |
| HU12 (pendiente) | — | Envío de estados de cuenta de la quincena; envíos fallidos (Administrador) |
| HU14 (pendiente) | — | Abonos de la quincena (indicador); "sin abonar hace más de 30 días" reemplaza a "deudas de más de 30 días" |

### Configuración (solo Administrador)

Ruta `/configuracion`, con tres pestañas en un control segmentado:

1. **Estado del sistema**
   - Cuatro tarjetas de servicio: API del sistema, base de datos, webhook de WhatsApp y Cloud API de Meta. Cada una con un badge de estado y una línea de detalle ("Último evento hace 3 min", "9 de 1.000 conversaciones hoy").
   - *Actividad reciente*: errores y eventos de las últimas 24 horas (envíos fallidos, plantillas rechazadas, inicios de sesión bloqueados, despliegues), con hora relativa.
   - *Usuarios*: nombre, rol (badge), documento enmascarado (`•••• 4050`) y último acceso. Las cuentas se siguen creando desde el backend; aquí solo se consultan.
2. **Cloud API**
   - Datos de la conexión: número que envía, ID del número, ID de la cuenta de WhatsApp Business, versión de la Graph API y la ruta del webhook (con botón *Copiar*).
   - Los secretos (`WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_APP_SECRET`, `WHATSAPP_VERIFY_TOKEN`) **nunca se muestran ni se editan en el panel**: solo un badge *Configurado* / *Falta configurar* y la nota de que se cambian en las variables de entorno de Vercel ([ADR 0002](decisiones/0002-whatsapp-cloud-api.md)).
   - Botón principal *Probar conexión*, que confirma con un toast o muestra el error de Meta en español.
   - Ajustes de envío: *Modo de prueba* (interruptor; con él activo, aviso de que los clientes no reciben nada), hora del envío quincenal (control segmentado) y uso del número en 24 horas (barra).
3. **Plantillas**
   - Tabla con nombre (en fuente monoespaciada), cuándo se usa y estado en Meta. Al elegir una fila, la vista previa muestra el texto con sus variables `{{1}}`, `{{2}}` y qué dato va en cada una.
   - Una plantilla rechazada muestra el motivo que dio Meta y qué cambiar.
   - Botón *Sincronizar con Meta* para refrescar los estados. Las plantillas se crean y editan en el WhatsApp Manager, no desde el panel.

Estados propios de esta sección (mismos tonos de la sección 2):

| Estado | Tono |
| --- | --- |
| Servicio: Operando | Éxito |
| Servicio: Con avisos | Advertencia |
| Servicio: Sin conexión | Error |
| Plantilla: Aprobada | Éxito |
| Plantilla: En revisión | Advertencia |
| Plantilla: Rechazada / Pausada | Error |
| Secreto: Configurado | Éxito |
| Secreto: Falta configurar | Error |

Rol en badges: Dueña con tono Marca, Contador con Información y Administrador con Ciruela. En el selector compacto del menú puede abreviarse "Admin".

## 6. Componentes

Usa los componentes de shadcn/ui de `src/components/ui/` con estos ajustes. Si un componente se repite en dos módulos, va a `src/components/` (no se copia).

### Botones

| Variante | Aspecto | Cuándo |
| --- | --- | --- |
| Principal | Fondo `--primary`, texto blanco | La acción principal de la pantalla o del panel. **Una por vista.** |
| Oscuro | Fondo `--secondary` | Acción fuerte que convive con la principal (p. ej. "Preparar envío" en el aviso de quincena) |
| Secundario | Fondo `--card`, borde `--border` | Acciones de apoyo (Exportar PDF, Ver todos) |
| Fantasma | Sin fondo | Íconos de cerrar, acciones dentro de filas |

- Alto 40 px (44 px en celular y en la acción fija de un panel). Ícono + texto; los botones de solo ícono llevan `aria-label`.
- Al presionar: `scale(0.96)`. Deshabilitado: fondo `#EDE4E0`, texto `#8F7C85` y **el motivo escrito** cerca ("Aún no se puede despachar: faltan 2 und. de Polvo compacto").
- Textos en infinitivo y concretos: "Registrar abono", "Verificar despacho", "Guardar pedido". Nunca "Enviar", "OK" o "Aceptar" solos.

### Badges de estado del pedido

Un único componente `EstadoPedido` (en `src/components/`) traduce el valor de la API al nombre legible y al tono de la sección 2. Nadie escribe estos nombres o colores a mano en otra parte.

| Valor (`pedidos.estado` / `estado_pago`) | Texto | Tono |
| --- | --- | --- |
| `registrado` | Registrado | Neutro |
| `cuota_inicial_por_fijar` | Cuota inicial por fijar | Advertencia |
| `esperando_cuota_inicial` | Esperando cuota inicial | Advertencia |
| `cuota_inicial_abonada` | Cuota Inicial Abonada | Marca |
| `autorizado` | Autorizado | Información |
| `listo_para_recoger` | Listo para recoger | Ciruela |
| `despachado` | Despachado | Información |
| `entregado` | Entregado | Éxito |
| `cerrado` | Cerrado | Apagado |
| `pendiente_de_pago` | Pendiente de pago | Advertencia |
| `pagado` | Pagado | Éxito |

Si [arquitectura.md](arquitectura.md#estados-del-pedido) agrega un estado, se agrega aquí en el mismo PR.

### Badges de inventario

El mismo archivo (`src/components/estado-pedido.tsx`) tiene `BadgeInventario`, para la disponibilidad de HU02. Nadie escribe estos nombres o colores a mano.

| Valor | Texto | Tono | Dónde |
| --- | --- | --- | --- |
| `disponible` | Disponible | Éxito | Producto que alcanza (Nuevo pedido) o con existencia (Inventario) |
| `agotado` | Agotado | Advertencia | Producto con existencia 0 |
| `requiere_compra` | Requiere compra | Advertencia | Producto con existencia que no alcanza, y pedidos con faltantes en la lista de Pedidos |
| `inactivo` | Inactivo | Apagado | Producto desactivado en Inventario (no sale en Nuevo pedido) |

### Sección Inventario (HU02)

`/inventario`: encabezado *Existencias* con el conteo de productos activos y agotados, y la acción *Registrar producto* (el mismo formulario de HU01 en panel lateral). Debajo, chips *Todos* / *Agotados* / *Inactivos* (este solo si hay alguno) y el buscador por nombre, marca o peso. En escritorio, tabla con imagen, producto, marca, peso, precio de venta, existencia, badge y el botón de acciones; en celular, tarjetas con todos esos datos y el mismo botón. Sin coincidencias: "Producto no encontrado" y ninguna existencia. Las existencias suben con la llegada de productos (HU07) o con un ajuste manual.

**Acciones de cada producto** (botón fantasma "⋯" al final de la fila o de la tarjeta, que abre un menú; se navega con flechas y se cierra con Esc o al hacer clic fuera):

- **Editar** (panel lateral): nombre, marca, peso, precio de venta, imagen (opcional: sin elegir otra se conserva) y la lista **Proveedores y precios de compra**, una fila por proveedor con su precio, *Agregar proveedor* y el ícono de quitar (deshabilitado si queda uno). El selector de cada fila no ofrece proveedores que ya están en otra fila, y "Sin proveedor" solo una vez. Con más de un proveedor se muestra el precio de referencia (el más alto). Si cambia el precio de venta, nota informativa: "Los pedidos ya registrados conservan el precio con el que se guardaron". Si el precio de venta queda por debajo del de referencia, nota de advertencia (no bloquea). La existencia no se edita aquí.
- **Ajustar existencia** (panel lateral): la existencia actual arriba, el campo *¿Cuántas unidades hay ahora?* con la diferencia ("Bajan 3 unidades", "Quedará agotado") y el motivo como tarjetas de opción (*Conteo físico*, *Producto dañado o vencido*, *Corrección de un error*, *Otro*). *Otro* hace obligatoria la nota.
- **Ver historial** (panel lateral): los ajustes del más reciente al más antiguo con motivo, "10 → 7 (−3)", nota, fecha y hora y quién lo hizo. Vacío: "Aún no hay ajustes".
- **Desactivar** (en rojo, sin confirmación porque se deshace con *Reactivar*): el producto pasa a *Inactivos*, sale de Nuevo pedido y el toast lo dice. Un producto inactivo tiene *Reactivar*, *Editar* y *Ver historial*, y se muestra atenuado con el badge *Inactivo*.
- **Producto repetido:** si al registrar o editar el producto queda igual a otro, debajo del nombre aparece un aviso con el botón *Abrir producto*, que abre el existente para agregarle el proveedor en vez de duplicarlo.

### Recorrido del pedido

En el detalle de cada pedido se muestra la línea de tiempo vertical de sus estados (hechos en rosa, actual con anillo, siguientes en gris), con una línea de explicación por paso. El camino depende del pedido: con cuota inicial empieza en *Cuota inicial por fijar → Esperando cuota inicial → Cuota Inicial Abonada* (si la cuota se fija al registrar el pedido, empieza en *Esperando cuota inicial*); sin cuota, en *Registrado*; *Autorizado* aparece solo si hubo que comprar al proveedor; luego *Despachado* o *Listo para recoger*, *Entregado* y *Cerrado*.

### Formularios

- Etiqueta arriba del campo, siempre visible (no solo *placeholder*). Campos de 42 px, radio 10 px.
- Campos obligatorios marcados en la etiqueta ("Teléfono (obligatorio)").
- Montos: el campo acepta solo dígitos y muestra separador de miles mientras se escribe (`50.000`); se envía a la API como entero. Atajos en chips cuando ayudan ("Todo el saldo", "$20.000", "$50.000").
- Opciones cortas y excluyentes (Contado / Crédito, Domicilio / Recoger en bodega, Efectivo / Nequi / Bancolombia): control segmentado, no un `select`.
- Transferencia Nequi o Bancolombia → aparece el campo **Número de comprobante** (RN04).
- **Errores**: borde rojo en el campo y mensaje debajo, en español, con el texto exacto que devuelve la API o que pide el escenario (por ejemplo *"La cuota inicial debe estar entre $10.000 y $100.000"*). Se muestran al intentar guardar o al salir del campo, no mientras la persona escribe la primera vez.
- Antes de guardar, mostrar el efecto: "Saldo después del abono: $90.000 · se cerrará la deuda", "Al pagarla se crea una deuda por $146.000".

### Tablas y listas

- Encabezados en 12 px `--muted-foreground`; filas con divisor `--border-soft`; hover `#FBF5F2`; seleccionada `#FBEFF3`.
- Montos y cantidades a la derecha con `tabular-nums`. Fechas cortas ("27 nov"); con hora cuando importa el momento, como el registro del pedido ("27 nov, 9:45 p. m.").
- La fila completa abre el detalle y además el número del pedido es un `<button>` (para teclado).
- Filtros por estado en chips arriba de la tabla, con el conteo de cada uno; búsqueda a la derecha. El chip activo es ciruela con texto claro.

### Avisos y confirmaciones

- **Toast** abajo al centro (fondo ciruela, ícono de check) para confirmar acciones que tuvieron efectos automáticos. Debe decir qué pasó, no solo "Guardado": *"Cuota registrada. Se creó la deuda por $146.000 y se autorizó la compra al proveedor."*, *"Saldo en $0. Se cerró la deuda, el pedido pasó a Cerrado y el cliente salió de la lista de deudores."*
- **Nota en línea** (fondo suave del tono) para explicar una regla en el momento: crédito ≥ $100.000 requiere cuota; contado no genera deuda; faltan unidades y se autoriza la compra.
- Las acciones que no se pueden deshacer (enviar estados de cuenta por WhatsApp) piden confirmación con un `AlertDialog` que dice a cuántos clientes se envía Ese diálogo sigue la regla de las ventanas modales de la sección 5: se cierra al salir de la página.

### Íconos

`lucide-react` (ya viene con shadcn/ui), de contorno, 18–20 px, trazo 1,5 junto a texto normal y 2 junto a texto en negrita. Color `currentColor`. El ícono del ítem activo toma `--primary`.

## 7. Dinero, fechas y textos

- Dinero: `Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 })` desde `src/lib/formato.ts`. Nunca decimales.
- Fechas: corta "27 nov" en tablas; con hora "27 nov, 9:45 p. m." (`formatearFechaHora`) cuando importa el momento, como la columna Fecha de Pedidos (fecha y hora de registro, `creado_en`); larga "Sábado 28 de noviembre" en encabezados; zona horaria `America/Bogota`.
- Teléfonos: `300 555 0112` (grupos 3-3-4).
- La marca en la interfaz es siempre **Maga Make Up**. Nunca se menciona la universidad, el curso ni el equipo de desarrollo en ninguna pantalla, pie de página o metadato.
- Interfaz en español con tildes, frases cortas y de tú. Se usa siempre **cliente(s)** (nunca "clienta"). Los roles se escriben **Dueña**, **Contador** y **Administrador**.
- Usa los términos del [glosario](CONTEXTO.md#8-glosario): cuota inicial, abono, saldo pendiente, estado de cuenta, lista de deudores, quincena. No inventes sinónimos.

## 8. Gráficas y resúmenes

Sigue la skill `dataviz` si la tienes; si no, estas reglas:

- Antes de una gráfica, pregúntate si basta un número (tarjeta KPI con cifra en Lora y una línea de contexto).
- **Una serie: un solo color** (`--chart-1`). Dos series (crédito / contado): `--chart-1` `#B4466A` y `--chart-2` `#2F7FC0`, validadas para daltonismo sobre `--card`. No agregues una tercera serie sin validar la paleta y actualizar esta sección.
- Magnitud ordenada (cartera por días sin abonar): un solo tono de rosa de claro a oscuro (`#F3C6D3`, `#E58FAB`, `#C85A7E`, `#8E2F51`).
- Barras delgadas con esquinas superiores de 4 px, 2 px de separación entre segmentos apilados, cuadrícula tenue, un solo eje Y. Leyenda siempre que haya dos o más series y *tooltip* al pasar el mouse con los valores en pesos.
- Los textos de las gráficas usan los colores de texto, no el de la serie.

## 9. Estados obligatorios de cada pantalla

Ningún PR de interfaz se aprueba sin estos estados:

| Estado | Qué se ve |
| --- | --- |
| Cargando | *Skeleton* con la forma del contenido (filas, tarjetas). Nada de pantallas en blanco ni spinners de página completa. |
| Vacío | Mensaje que explica y ofrece la acción: "Aún no hay pedidos · Nuevo pedido"; "Nadie debe nada · Todas las deudas están cerradas" (con ícono de check verde). |
| Sin resultados | "No hay pedidos con ese filtro" + botón para limpiar filtros. |
| Error de la API | Mensaje en español con opción de reintentar. Los `422` se muestran en el campo; los `409` (cliente o proveedor duplicado) junto al campo de teléfono. |
| Sin permiso | Solo aplica a *Configuración*: para Dueña y Contador no aparece en el menú, y si entran a la ruta ven "Esta sección es solo para el Administrador" con un enlace al Inicio. Nunca se dejan botones que fallan. |
| Éxito | Toast que dice qué pasó y qué se hizo automáticamente. |

## 10. Accesibilidad

- Elementos reales: `<button>`, `<a>`, `<input>` con `<label>`. Nunca `onClick` en un `div`.
- Foco visible en todo control: anillo de 2 px `--ring` con 2 px de separación.
- Áreas de toque de al menos 40 × 40 px en escritorio y 44 × 44 px en celular.
- Contraste mínimo 4,5:1 para texto (incluidas etiquetas pequeñas grises).
- El color nunca es la única señal: estados con texto, errores con mensaje, series con leyenda.
- Paneles laterales y diálogos: `role="dialog"`, foco atrapado, cierre con Esc y con la X (shadcn ya lo hace).

## 11. Movimiento

Poco y útil:

- Transiciones de 150 ms en hover y color; nunca `transition: all`.
- Panel lateral: entra deslizando 32 px en 280 ms con `cubic-bezier(.2, 0, 0, 1)`. Toast: sube 12 px en 300 ms.
- Sin animaciones de entrada al cargar la página ni en acciones repetitivas (escribir, cambiar de filtro).
- Respeta `prefers-reduced-motion`.

## 12. Marca

- El logo del menú es la flor de loto de contorno rosa (`#B4466A`) con **"Maga Make Up"** completo en Lora en la línea de arriba y **"CUIDADO PERSONAL"** en Poppins espaciado debajo (pedido de Sergio, 30 nov 2026). El archivo original está en Drive; la versión para la app va en `public/` como SVG cuando se haga SETUP.
- La flor puede usarse como adorno grande y tenue (`#E7B3C4`) en el aviso de quincena. En ningún otro sitio.

## 13. Lista de revisión antes de pedir review

- [ ] Usé los tokens (sin hex sueltos en componentes) y Lora solo en títulos y cifras.
- [ ] Una sola acción principal por vista; los botones deshabilitados dicen por qué.
- [ ] Los estados del pedido salen del componente `EstadoPedido`.
- [ ] Montos con `formato.ts`, a la derecha y con `tabular-nums`.
- [ ] Los mensajes de error son los de la API o del escenario, en español.
- [ ] Cargando, vacío, sin resultados, error y sin permiso están resueltos.
- [ ] Probé la pantalla a 390 px de ancho y con teclado.
- [ ] En celular (320, 360 y 390 px) todo cabe en la pantalla: sin desplazamiento lateral y con todos los datos visibles (tablas convertidas en tarjetas).
- [ ] Las ventanas modales usan `PanelLateral`; probé entrar a otra página desde un enlace dentro del panel y que los botones de esa página respondan.
- [ ] Capturas de escritorio y celular en el PR.
