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
     - `Atlas de estudio` — *Guía de lectura con mapa conceptual y tarjetas de recuerdo activo (`templates/03-atlas-estudio-documentacion.html`).*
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
- **Atlas o Kanban (solo si el usuario los pidió):** copia la plantilla correspondiente a `output/<ramo>-atlas.html` o `output/<ramo>-kanban.html` y reemplaza únicamente sus datos de ejemplo por contenido de `build/corpus.md` (capítulos, nodos y tarjetas en el Atlas; tareas por unidad en el Kanban). No reescribas HTML, CSS ni JS.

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
