# Backlog por sprint

Fuente: tablero **PRODUCT BACKLOG** de Notion y *Product_Backlog_Mejorado-Equipo_2.6* (Drive). Los escenarios completos (Dado / Cuando / Entonces) se copian al issue de cada HU con la plantilla *Historia de usuario*.

Responsables: se asignan en Notion (columna *Responsable(s)*) y en el issue de GitHub.

## Sprint 1 · 27 nov – 2 dic 2026

| ID | Historia | Rol | Depende de | Notion |
| --- | --- | --- | --- | --- |
| SETUP | Esqueleto Next.js + FastAPI, Supabase local, login, `users`, CI y deploy en Vercel | Equipo | — | — |
| HU01 | Registrar pedido (cliente con teléfono obligatorio, productos, cantidades, modalidad de pago). Incluye registrar clientes y productos nuevos (E5, E6) | Dueña | SETUP | [abrir](https://app.notion.com/p/424ba7e1c16e81caa1d9c48ae8909234) |
| HU02 | Verificar inventario automáticamente al guardar el pedido | Dueña | HU01 (tabla `productos`) | [abrir](https://app.notion.com/p/424ba7e1c16e8139804afa240a190033) |
| HU03 | Calcular total y si requiere cuota inicial (RN01) | Dueña | HU01 | [abrir](https://app.notion.com/p/424ba7e1c16e819a99b0dcfb8267d25b) |
| HU10 | Generar deuda automáticamente según el valor del pedido | Contador | HU01, HU03 | [abrir](https://app.notion.com/p/424ba7e1c16e81c5a631ff1c3c1ca07a) |
| HU11 | Consultar estado de cuenta y exportarlo a PDF | Contador | HU10 | [abrir](https://app.notion.com/p/424ba7e1c16e81298c92e161241a1ef3) |

HU01 agregó dos escenarios al registro de productos (pendientes de confirmar con el Product Owner):

- **E5 · Registrar producto.** Dado que el producto no existe, cuando la Dueña lo registra sin precio de compra, sin precio de venta o sin imagen, entonces el sistema no lo guarda e indica el dato que falta.
- **E6 · Producto repetido.** Dado que ya existe un producto con el mismo nombre, marca y peso, cuando la Dueña intenta registrarlo, entonces el sistema no lo guarda y avisa que ya existe.

Orden sugerido: SETUP primero (día 1). HU01 define `clientes`, `productos`, `pedidos` y `detalle_pedido`; HU02 y HU03 pueden avanzar en paralelo con las funciones de `backend/reglas/` mientras HU01 termina la migración. HU10 y HU11 empiezan con las reglas y vistas, y se conectan cuando HU01 esté en `main`.

> HU10 necesita los estados *Entregado* y *Cuota Inicial Abonada*, que llegan en el sprint 2 (HU04, HU08). En el sprint 1 se implementó el servicio con el punto único `al_cambiar_estado` y sus pruebas, sin disparador temporal (decisión de Sergio). En el sprint 2, HU04 y HU08 deben cambiar el estado del pedido llamando a ese punto ([arquitectura](arquitectura.md#cartera-generación-de-la-deuda-hu10)).

## Sprint 2 · 3 – 9 dic 2026

| ID | Historia | Rol | Depende de | Notion |
| --- | --- | --- | --- | --- |
| HU04 | Registrar cuota inicial ($10.000–$100.000, pago único) | Dueña | HU03, HU10 | [abrir](https://app.notion.com/p/424ba7e1c16e818ebf7ad854f1f5a79b) |
| HU05 | Autorizar compra al proveedor automáticamente (RN01) | Dueña | HU02, HU04 | [abrir](https://app.notion.com/p/424ba7e1c16e81d298b2df2952c69afa) |
| HU06 | Registrar proveedor (nombre, teléfono, productos) | Dueña | SETUP | [abrir](https://app.notion.com/p/424ba7e1c16e819abf54e7d2e61c5b47) |
| HU07 | Registrar llegada de productos (faltantes y calidad) | Contador | HU05, HU06 | [abrir](https://app.notion.com/p/424ba7e1c16e81549ce7d3c136340a91) |
| HU08 | Verificar despacho (existencias, pagos, condiciones de entrega, envío RN03) | Dueña | HU02, HU04, HU09 | [abrir](https://app.notion.com/p/424ba7e1c16e8151a43bfa132ff444ef) |
| HU09 | Registrar pago de contado | Dueña | HU01 | [abrir](https://app.notion.com/p/424ba7e1c16e8106b2abca0e566e8666) |

## Sprint 3 · 10 – 15 dic 2026

| ID | Historia | Rol | Depende de | Notion |
| --- | --- | --- | --- | --- |
| HU12 | Enviar estado de cuenta por WhatsApp cada quincena (Cloud API de Meta) | Contador | HU11, [ADR 0002](decisiones/0002-whatsapp-cloud-api.md) | [abrir](https://app.notion.com/p/424ba7e1c16e813f8a06e34d7e868d72) |
| HU13 | Agregar deudor automáticamente | Contador | HU10 | [abrir](https://app.notion.com/p/424ba7e1c16e819e8f8dd99902807d57) |
| HU14 | Registrar abono (RN04, RN05) | Contador | HU10 | [abrir](https://app.notion.com/p/424ba7e1c16e81898f71fce60a84570c) |
| HU15 | Actualizar estado de cuenta automáticamente (RN07) | Contador | HU11, HU14 | [abrir](https://app.notion.com/p/424ba7e1c16e819989c0fd68bfc134f4) |
| HU16 | Cerrar deuda automáticamente (RN08) | Contador | HU13, HU14 | [abrir](https://app.notion.com/p/424ba7e1c16e8192a6a2dc88b641bc1d) |

> **HU06, HU05 y HU07: proveedores de cada producto.** Desde el 2 dic 2026 (sección Inventario, pedido de Sergio) un producto puede tener varios proveedores, cada uno con su precio de compra, en la tabla `producto_proveedores`. **HU06** ("productos que ofrece" el proveedor) debe guardar esa relación en la misma tabla, no crear otra; **HU05** y **HU07** eligen ahí el proveedor de cada compra. Detalle en [arquitectura](arquitectura.md#inventario-editar-productos-proveedores-y-ajustes-no-es-una-hu).

## Fuera del backlog actual

- **Sección Inventario: editar productos, varios proveedores por producto, ajustar existencia con motivo e historial, y desactivar/reactivar** (pedido de Sergio, 2 dic 2026). Implementado sin HU; escenarios en su PR y en [arquitectura](arquitectura.md#inventario-editar-productos-proveedores-y-ajustes-no-es-una-hu).
- **Sección Clientes** (`/clientes`): lista de clientes con saldo, corregir sus datos, ver sus pedidos y crear un pedido desde el cliente. Pedido de Sergio (2 dic 2026), hecho con el flujo de una HU pero sin agregarlo al Product Backlog. Detalle en [arquitectura.md](arquitectura.md#sección-clientes-no-es-una-hu).
- **Notificaciones de pedido por WhatsApp** (cuota inicial pendiente, listo para recoger, despachado, abono registrado, deuda saldada): decididas en el [ADR 0002](decisiones/0002-whatsapp-cloud-api.md), sin HU todavía.
- **Panel de administración** (rol `admin`): configuración de la Cloud API, plantillas y estado del sistema. El rol y las cuentas ya existen (SETUP); el diseño está en [diseno.md](diseno.md#configuración-solo-administrador). Sin HU todavía.
- **Preparación de Meta** (no es código, pero bloquea HU12): cuenta de Meta Business, número dedicado y plantillas enviadas a aprobación antes del 5 de diciembre.
- **Devoluciones y entregas fallidas** (RN02): están en el modelo verbal pero no tienen HU. Ver temas abiertos en [CONTEXTO.md](CONTEXTO.md).
