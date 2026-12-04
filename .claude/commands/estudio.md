---
description: Inicia el asistente interactivo de Máquina de Estudio para configurar cantidad (50/250/500), tipos de preguntas, colores/portada y generar el HTML auditado.
allowed-tools: Bash, Read, Write, Edit, Glob, Grep, AskUserQuestion, Task
---

Ejecuta el pipeline completo de **Máquina de Estudio** siguiendo estas fases en orden estricto:

## Fase 1: Verificación de `input/` y Entrevista Interactiva (`AskUserQuestion`)
1. Revisa qué archivos hay en `input/` (ignorando `.gitkeep` y archivos llamados `portada.*`). Si no hay clases, pide al usuario que coloque sus archivos (`PDF`, `PPTX`, `DOCX`, `MD`, `TXT`) en `input/` y detente.
2. Usa la herramienta `AskUserQuestion` para hacer **5 preguntas claras** al estudiante antes de gastar tokens generando contenido:
   - **Pregunta 1 — Cantidad de preguntas:**
     - `50 preguntas (Recomendado)` — *Ideal para una clase o unidad. Consumo mínimo de tokens.*
     - `250 preguntas` — *Certamen o ramo completo. Consumo medio (se genera en lotes de 50).*
     - `500 preguntas` — *Banco masivo de entrenamiento. Consumo alto (10 lotes de 50).*
     - *(El usuario también puede elegir **Other** para escribir un número exacto; explica explícitamente que a menor cantidad, menos tokens consume).*
   - **Pregunta 2 — Tipos de reactivos (multiSelect: true):**
     - `Selección múltiple (Default)` — *4 alternativas calibradas en longitud + tutoría paso a paso al fallar.*
     - `Términos pareados` — *Emparejamiento interactivo concepto ↔ definición, fórmula o diagrama.*
     - `Desarrollo guiado` — *Pregunta abierta con rúbrica de puntos clave del material y respuesta modelo.*
     - `Ejercicios nuevos` — *Problemas inéditos creados cambiando valores/escenarios sobre las mismas fórmulas o casos de la clase.*
   - **Pregunta 3 — Tema visual y colores:**
     - `Automático según la materia (Recomendado)` — *Adapta la paleta al ramo detectado.*
     - `Azul Ingeniería / Técnico` — *Fondo claro de alto contraste con acentos cobalto.*
     - `Modo Oscuro Nocturno` — *Superficie oscura descansada para estudiar de noche.*
     - *(Puede usar **Other** para indicar colores específicos, ej. "verde esmeralda y dorado" o código hex).*
   - **Pregunta 4 — Imagen de portada o logo:**
     - `Sin imagen extra (Solo diagramas de la clase)`
     - `Usar imagen en input/portada.*` — *Incrusta una foto/banner propio en el encabezado.*
     - *(Puede usar **Other** para indicar la ruta de una imagen en su PC).*

   - **Pregunta 5 — Qué generar (multiSelect: true):**
     - `Simulador de evaluación (Recomendado)` — *Plantilla `templates/01-simulador-evaluacion-pro.html`. Es el default: si el usuario no elige nada más, se genera solo este.*
     - `Atlas de estudio` — *Guía completa con diagramas, tablas, casos y tarjetas; cubre todas las páginas (`templates/03-atlas-estudio-documentacion.html`).*
     - `Tablero Kanban de estudio` — *Planificador de tareas de estudio por ramo (`templates/07-tablero-operaciones-kanban.html`).*
     - *(Puede elegir uno solo o varios. Genera únicamente lo que pida; por defecto, solo el simulador).*

## Fase 2: Extracción Acelerada por GPU/CPU (`0 tokens`)
- Ejecuta:
  ```bash
  python scripts/extract_class.py
  ```
- Este script detecta automáticamente si hay GPU NVIDIA (`CUDA`) para usar **Docling + RapidOCR** (tablas complejas, fórmulas y OCR de diagramas) o usa **PyMuPDF / python-pptx** con filtrado SHA-256 de logos repetidos y recorte vectorial.
- **Prohibido** leer los PDFs/PPTX originales directamente; lee únicamente `build/corpus.md` y `build/manifest.json`.

## Fase 3: Generación por Lotes en `build/quiz_data.json`
- Delega la redacción al subagente `@extractor-preguntas` (Opus): pásale la cantidad, los formatos elegidos en la Fase 1 y si debe agregar a un banco existente. Él lee `build/corpus.md`, escribe `build/quiz_data.json` en lotes de 50 y deja el linter en `OK`.
- Si el subagente no está disponible, redacta tú aplicando `.claude/skills/pedagogia-y-reactivos/SKILL.md` y las reglas de `.claude/agents/extractor-preguntas.md`.
- Genera `build/quiz_data.json` en **lotes de máximo 50 ítems por escritura** (si el usuario pidió 250 o 500, escribe los primeros 50 y luego ve anexando bloques de 50 para no truncar la salida).
- **Bloque `units` con temario:** cada unidad lleva `{"name", "tip", "topics"}`. `topics` es la lista de subtemas que se evalúan, cada uno con su lámina del corpus (por ejemplo `"Matriz BCG: cuadrantes y movimientos (s168–173)"`). La plantilla pro la muestra en la sección **Qué se evalúa** del inicio; si falta, la arma sola con los términos pareados y las láminas citadas.
- **Orden por defecto:** agrega `"shuffle": false` en la raíz del JSON si la prueba debe partir en el orden del banco (pruebas cortas armadas a mano). Si no lo pones, parte mezclada. El estudiante puede cambiarlo en **Mezclar orden**.
- Si se pidieron **250 o 500 preguntas**, ejecuta después de cada lote:
  ```bash
  python scripts/gpu_pipeline.py --dedup build/quiz_data.json
  ```
  para eliminar en GPU/CPU preguntas semánticamente repetidas antes de pasar al siguiente lote.

## Fase 4: Auditoría Psicométrica Matemática (`0 tokens`)
- Ejecuta:
  ```bash
  python scripts/lint_psychometrics.py build/quiz_data.json
  ```
- Si falla (`exit 1`), corrige `build/quiz_data.json` hasta que imprima `OK`.
- Con el linter en `OK`, lanza `@auditor-psicometrico` sobre `build/quiz_data.json` y `build/corpus.md`. Aplica por `id` las correcciones que devuelva (reemplaza o descarta ítems), vuelve a correr el linter y repite hasta que responda `APROBADO`.

## Fase 5: Compilación Instantánea del HTML (`0 tokens`)
- **Simulador (default):** compila con la plantilla pro y un nombre de archivo representativo del ramo y la evaluación (nunca solo `estudio.html`):
  ```bash
  python scripts/build_html.py --theme "<tema_o_hex>" --out "output/<ramo>-<evaluacion>-simulador.html"
  ```
- La plantilla pro ya trae, sin escribir HTML, CSS ni JS:
  - **Panel analítico de inicio:** *Tu dominio por unidad* (acumulado histórico con línea al 60 %), *Últimos intentos* (fecha, tipo de sesión, % y nota) y *Qué se evalúa* (una columna por unidad). Los botones **Practicar mis temas débiles** y **Borrar historial** (con confirmación) están en el primero.
  - **Escala chilena 1,0 a 7,0 al 60 %:** bajo 60 % la nota es `1 + 3 × (%/60)`; desde 60 % es `4 + 3 × ((% − 60)/40)`, con un decimal y coma.
  - **Intento en curso persistente:** respuestas, texto y autoevaluación de desarrollo (`pass`/`fail`), orden y alternativas mezcladas sobreviven a una recarga.
  - **Modo examen:** un pill en la barra de la pregunta oculta la unidad hasta responder o revelar la pauta.
  - **Portada:** la primera pantalla tiene la animación SVG, el título, la configuración, la fecha del examen y los temas. La segunda tiene dominio, historial y temario.
  - **Modalidades:** mixta, errores, verdadero o falso, ordenar pasos (`ordering`), completar conceptos (`cloze`) y explicación oral sobre las preguntas `development`. Incluye al menos 2 `ordering`, 4 `cloze` y 2 `development` si el material lo permite.
  - **Temas:** 12, con muestras de color, guardados en el navegador.
  - **Logros y tienda:** 55 logros que dan monedas y 20 accesorios para la mascota. Los logros están en la plantilla 01; los accesorios, en `templates/partials/mascota-alekz.html`. El avance se comparte entre materias (`studyhub:mascota`).
  - **Atajos de teclado:** responder y navegar con teclas solo funciona con la prueba en pantalla y sin foco en un campo de texto.
  - **Reacciones de la mascota:** con 100 % se agranda y levanta el pulgar; con 80 % o más muestra «Te ganaste una piscola» con un vaso en SVG; tras dos intentos bajo 50 % se pone roja, frunce el ceño, vibra y echa humo hasta que el estudiante apruebe con 60 %. Se dibujan en `templates/partials/mascota-alekz.html` y se propagan con `python scripts/inject_mascot.py`.
- **Atlas (solo si lo pidieron):** sigue `.claude/skills/atlas/SKILL.md`. Es material completo para estudiar, no un resumen. Escribe `build/atlas_data.json` y compila:
  ```bash
  python scripts/build_atlas.py --out output/<ramo>-<evaluacion>-atlas.html
  ```
  El compilador falla si falta una página, un número o un diagrama. No lo entregues hasta que imprima `OK`.
- **Kanban (solo si lo pidieron):** copia `templates/07-tablero-operaciones-kanban.html` a `output/<ramo>-kanban.html` y reemplaza solo `SEED` por tareas de estudio por unidad.

- Ejecuta `scripts/build_html.py` pasando las preferencias elegidas en la Fase 1 (tema/color hex y ruta de portada si aplica):
  ```bash
  python scripts/build_html.py --theme "<tema_o_hex>" --cover "<ruta_o_none>"
  ```
- Esto inyecta `build/quiz_data.json`, incrusta todos los diagramas y portada en Base64, aplica la paleta de colores y añade la barra de **⭐ Dale Star al repo en GitHub** (`https://github.com/Alekztr/maquina-de-estudio`).

## Fase 6: Doble Auditoría Independiente
- Lanza en paralelo:
  1. `@auditor-fidelidad-visual`: Audita `build/quiz_data.json` contra `build/corpus.md` (liviano, sin Base64).
  2. `@qa-html-playwright`: Abre `output/estudio.html` en Chromium headless, prueba las 4 modalidades seleccionadas, verifica que al equivocarse despliegue la explicación paso a paso, comprueba `naturalWidth > 0` en diagramas y valida el botón `data-repo-star`.
- Solo entrega `output/estudio.html` cuando ambos subagentes respondan `APROBADO`.
