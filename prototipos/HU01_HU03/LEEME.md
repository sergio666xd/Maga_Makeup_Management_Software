# Maga Make Up: prototipo HU01 + HU03

Programa de escritorio local para **HU01 Registrar pedido** y **HU03 Calcular total**.

## Cómo ejecutarlo

1. Necesitas **Python 3.8 o superior**. Tkinter y SQLite vienen incluidos, así que no hay que instalar nada más.
2. Abre una terminal en la carpeta del programa y ejecuta:

   ```
   python maga_pedidos.py
   ```

   (En macOS o Linux puede ser `python3 maga_pedidos.py`).

La primera vez se crea el archivo `maga_makeup.db` con 8 productos y 2 clientas de prueba:

| Clienta | Teléfono |
|---|---|
| Laura Gómez | 3001234567 |
| Valentina Ruiz | 3109876543 |

Para empezar la demostración desde cero, cierra el programa y borra `maga_makeup.db`.

> En Linux, si aparece `No module named 'tkinter'`, instálalo con `sudo apt install python3-tk`.

---

## Guion para mostrar cada criterio de aceptación

### HU01: Registrar pedido

| CA | Cómo mostrarlo | Resultado esperado |
|---|---|---|
| **1. Registro exitoso del pedido** | Busca `3001234567`, agrega 1 *Labial mate*, elige **Contado** y pulsa **Guardar pedido**. | Se guarda con número consecutivo (N.º 0001, 0002…) y estado **"Registrado"**. Revísalo en la pestaña *Pedidos registrados*. |
| **2. Datos obligatorios incompletos** | Con el formulario vacío (o sin modalidad), pulsa **Guardar pedido**. | No se guarda. Aparece un aviso y cada sección marca en rojo lo que falta (clienta, productos o modalidad). |
| **3. Clienta no registrada** | Escribe un teléfono que no exista, por ejemplo `3115550000`, y pulsa **Buscar**. | El sistema avisa que la clienta no existe y ofrece registrarla. Al aceptar, se abre el formulario con el teléfono ya escrito. Después de guardarla, queda seleccionada para el pedido. |
| **4. Teléfono obligatorio** | En **Registrar clienta nueva**, escribe solo el nombre y pulsa **Guardar clienta**. | No se guarda y aparece "El teléfono es obligatorio". |

### HU03: Calcular total

| CA | Cómo mostrarlo | Resultado esperado |
|---|---|---|
| **1. Cálculo del total** | Agrega 1 *Paleta de sombras* ($62.000) y 2 *Labial mate* ($18.000). | El total es **$98.000** y debajo se ve la fórmula `1 × $62.000 + 2 × $18.000`. |
| **2. Cambio en el pedido** | Selecciona *Labial mate* y pulsa **Cambiar cantidad** (o haz doble clic) para ponerle 3. También puedes **Quitar producto**. | El total se recalcula de inmediato: **$116.000**. |
| **3. Pedido a crédito desde $100.000** | Con el total de $116.000, elige **Crédito**. | Aparece el aviso naranja **"El pedido REQUIERE cuota inicial (RN01)"**. Si lo guardas, queda en estado *"Esperando cuota inicial"*. |
| **4. Pedido sin cuota inicial** | Cambia a **Contado**, o deja el total por debajo de $100.000 con **Crédito**. | Aparece el aviso verde **"El pedido NO requiere cuota inicial"**. |

**Caso límite que vale la pena mostrar:** 4 *Rímel* ($25.000 × 4) suman **exactamente $100.000**. Ese pedido a crédito sí requiere cuota inicial, porque la regla es "desde $100.000, inclusive".

---

## Alcance

- El valor y el pago de la cuota inicial **no** están en este prototipo: corresponden a la **HU04**. Aquí el pedido solo queda en estado *"Esperando cuota inicial"*.
- Los productos de prueba vienen precargados. Su registro corresponde a la **HU07**.
