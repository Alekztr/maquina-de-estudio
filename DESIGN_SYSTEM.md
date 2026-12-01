# Design System · Máquina de Estudio (BY Alekz)

## Estándar de Diseño Web y UI (Estándar 2026 / sitereel.ai / BY Alekz)

Este documento es obligatorio para cualquier interfaz que se genere en este repositorio. Su objetivo es evitar las interfaces básicas, de "estilo 2012": emojis como iconos, gradientes genéricos, tarjetas con sombras pesadas, `alert()` nativos y diseños estáticos.

### Piso mínimo de calidad
- **Referencia histórica:** `simulador-gch-alex.html`, con metáfora de hoja de respuestas, `light-dark()`, `clamp()`, `tabular-nums`, hoja sticky, teclado, `localStorage` y la firma BY Alekz.
- **Piso actual:** `templates/01-simulador-evaluacion-pro.html`, que lo supera.
- **Catálogo vivo:** `index.html`. Ninguna página nueva puede quedar por debajo de esas plantillas.

---

### 1. Cero emojis (prohibición absoluta)
- **Dónde aplica:** HTML, CSS, JS, títulos, botones, toasts, estados vacíos y temas de `/husshuss`. No se usa ni un emoji.
- **Iconos:** SVG inline con `viewBox="0 0 24 24"`, `fill="none"`, `stroke="currentColor"`, `stroke-width="1.75"` (o `2`), `stroke-linecap="round"` y `stroke-linejoin="round"`.
- **Ilustraciones** (estados vacíos, mascota, previews): geometría SVG o CSS pura. Nada de imágenes raster de stock.
- **Verificación:** antes de entregar, busca caracteres en los rangos `U+1F300–1FAFF` y `U+2600–27BF`.

### 2. Identidad propia por página (arquetipos sitereel.ai)
- **Bloque de arquitectura al inicio del CSS.** Toda página abre con este comentario:
  ```css
  /* VOICE ... IDEA ... PALETTE ... TYPOGRAPHY ... LAYOUT ... */
  ```
- **Tokens semánticos en `:root`** con `light-dark(...)`:
  - Superficies y texto: `--bg`, `--surface-1`, `--surface-2`, `--ink`, `--muted`, `--line`, `--line-2`.
  - Acento y estados: `--accent`, `--accent-ink`, `--ok`, `--bad`, `--warn`.
  - Forma y movimiento: `--r` y `--ease`.
- **Interruptor claro/oscuro en la barra superior.** Escribe `data-theme` en `<html>` y lo persiste en `localStorage['alekz-theme']`, con un script temprano en `<head>` para evitar el parpadeo.
- **Profundidad sin sombras negras borrosas.** Se construye con contraste de superficies, bordes de `1px solid var(--line)`, acentos de alto contraste y texturas SVG o CSS de baja opacidad (puntos, retícula, plano técnico).
- **Arquetipos usados como punto de partida:**

| Arquetipo sitereel.ai | Rasgos que tomamos | Plantilla |
| :--- | :--- | :--- |
| Tessel | papel `#F3EFE6`, cobalto `#3A4BFF`, retícula de plano, DM Sans + Instrument Serif itálica, Ctrl K | 01 Simulador |
| Signalhouse / Fathom Survey | abismo `#0B1A1F`, paneles estratificados, hairlines al 14 %, coral sonar, columnas mono | 02 Dashboard |
| Fieldwork Collective | lienzo `#FAFAF8`, acento naranja direccional, Inter + IBM Plex Mono, `cubic-bezier(.22,1,.36,1)` | 03 Atlas |
| TAVO 01 | monocromo `#030303`/`#FFF`, Inter Tight, curva expo, color solo para señales | 04 Fuerzas |
| Aster Nocturne | bosque `#07120E`, champagne `#EFE6D2`, oro rosa `#C99A7A`, Italiana + Manrope + DM Mono | 05 Bento |
| Halcyon | marfil `#FAF7F2`, ciruela `#2A1F33`, Plus Jakarta Sans + Instrument Serif | 06 Wizard |
| Forma T1 | negro `#030303`, Inter Tight, métricas como tacómetro | 07 Kanban |
| Three Body | papel `#E8E5DA`, tinta `#162022`, rojo `#E26848`, lomo vertical, Barlow Condensed + DM Mono | `index.html` |

### 3. Tipografía editorial y precisión numérica
- **Combinaciones con carácter:**
  - Display o serif: Instrument Serif, Italiana, Barlow Condensed, Sora.
  - Interfaz: Inter, DM Sans, Manrope, Plus Jakarta Sans, Inter Tight.
  - Datos: JetBrains Mono, DM Mono, IBM Plex Mono.
- **Escalas fluidas con `clamp()`:** `text-wrap: balance` en encabezados y `text-wrap: pretty` en párrafos.
- **Números estables:** `font-variant-numeric: tabular-nums` es obligatorio en contadores, temporizadores, porcentajes, tablas financieras y notas.
- **Formato chileno:** `toLocaleString('es-CL')` y coma decimal en las notas, como `5,8`.

### 4. Interactividad de nivel producto
- **Nada de diálogos nativos.** Prohibidos `alert()`, `confirm()` y `prompt()`. Usa modales con `role="dialog"` y `aria-modal="true"` que se cierren con `Esc` y con clic fuera y devuelvan el foco. Para avisos, toasts con `aria-live="polite"`.
- **Atajos de teclado reales**, con indicador `<kbd>`:
  - `1–4` / `A–D` para elegir alternativa.
  - `←` `→` para navegar.
  - `Enter` para confirmar.
  - `Esc` para cerrar.
  - `/` o `Ctrl/Cmd+K` para búsqueda y comandos.
- **Visualizaciones en SVG puro o CSS,** generadas desde los datos: sparklines, barras, radar, cascada, campo de fuerzas.
- **Transiciones** con `cubic-bezier(.16,1,.3,1)` o `cubic-bezier(.22,1,.36,1)`, respetando `@media (prefers-reduced-motion: reduce)`.
- **Estados vacíos diseñados:** ilustración SVG geométrica, título y llamado a la acción.
- **Botón global "Calma":** desactiva toda animación (`html.calm`), persiste en `localStorage['alekz-calm']` y elimina las animaciones SMIL. Pensado para personas que se distraen con el movimiento.

### 5. Firma BY Alekz y mascota
- **Chip "BY Alekz":** adaptado a la paleta de cada plantilla. Su animación sutil (brillo, glitch o trazo) se pausa con un clic y persiste en `localStorage['alekz-still']`.
- **Mascota original:** una cara sonriente con lentes y pelo en punta, en SVG puro.
  - **No reproduce** personajes con derechos de autor.
  - **Ubicación:** reemplaza el logo de la barra superior.
  - **Comportamiento:** cada 5 a 7 minutos hace uno de 7 gestos discretos en orden impredecible: lentes de sol por 8 segundos, siesta, brillo de diente, guiño, mirada de reojo, sonrojo o bostezo. Un clic dispara un gesto.
  - **Cuándo se calla:** se detiene con **Calma**, con `prefers-reduced-motion` y cuando la pestaña está oculta.
  - **Fuente única:** `templates/partials/mascota-alekz.html`. Para propagarla, ejecuta `python scripts/inject_mascot.py`; es idempotente.

### 6. `/husshuss` · Modo Fiesta Productiva
- **Cómo se abre:** con el botón `/husshuss` de la barra superior o escribiendo `/husshuss` fuera de los campos de texto.
- **Qué muestra:** un modal con una felicitación breve por priorizar el estudio y 5 opciones: **Base**, **Neon 80's**, **Disco Fever**, **Cyber Arcade** y **Modern Glass**.
- **Cómo se implementa:** cada tema redefine solo tokens (`:root[data-skin=...]`) y una capa `.fx` de textura. *Modern Glass* aplica `backdrop-filter` a las superficies `.sf`.
- **Persistencia:** se guarda en `localStorage['alekz-skin']` y es compartido por el catálogo, el simulador y el atlas.
- **Para agregarlo a otra página:** usa el comando `.claude/commands/husshuss.md`.

---

### Cómo adaptar un prompt externo de sitereel.ai sin perder rigor
1. **Extrae solo la dirección de arte:** paleta (hex), pareja tipográfica, curva de animación, densidad, metáfora visual. No copies el texto del prompt ni sus assets de marca.
2. **Traduce el stack a single-file.** Si el prompt pide React, Tailwind, Three.js, video o WebCodecs, reemplázalo por HTML, CSS y JS vanilla autocontenido. Usa SVG o CSS para lo que antes era video o 3D.
3. **Mapea la paleta a los tokens semánticos** de la sección 2 y crea la variante clara u oscura con `light-dark()`.
4. **Sustituye los íconos de librerías** (Lucide, Iconify) por SVG inline con las reglas de la sección 1.
5. **Agrega lo que el prompt suele omitir:** interruptor claro/oscuro, botón Calma, atajos de teclado, estados vacíos, toasts, modales accesibles, `tabular-nums`, `prefers-reduced-motion` y la firma BY Alekz.
6. **Reescribe todo el contenido en español** con datos de ejemplo realistas (nada de *Lorem Ipsum*). No imites marcas ni organizaciones reales como si fueran clientes.
7. **Verifica antes de entregar:**
   - Sintaxis JS de cada `<script>` con `node` y `new Function()`.
   - Búsqueda de emojis.
   - Apertura en el navegador sin errores de consola.
   - Prueba de los temas y del modo Calma.

### Lista de verificación de entrega
- [ ] Bloque VOICE/IDEA/PALETTE/TYPOGRAPHY/LAYOUT al inicio del CSS.
- [ ] Tokens `light-dark()` e interruptor claro/oscuro persistido.
- [ ] Cero emojis; iconos en SVG inline.
- [ ] `tabular-nums` en toda cifra.
- [ ] Modales y toasts propios, sin `alert`/`confirm`/`prompt`.
- [ ] Atajos de teclado con `<kbd>` visible.
- [ ] Estados vacíos ilustrados.
- [ ] `prefers-reduced-motion` y botón Calma.
- [ ] Firma BY Alekz y mascota (`scripts/inject_mascot.py`).
- [ ] `/husshuss` en las páginas de estudio o simulación.
- [ ] Sin errores de consola en el navegador.
