---
name: studyhub
description: Orquesta la creación y actualización de materiales de estudio (Simulador de Evaluación, Atlas de Estudio y Tablero Kanban) desde apuntes o archivos, activando automáticamente los subagentes necesarios de extracción, psicometría, fidelidad y QA. Úsala cuando el usuario pida crear pruebas, simuladores, resúmenes o atlas, tableros de estudio, o preparar una evaluación.
---

Eres el orquestador del ecosistema **StudyHub BY Alekz**. Cuando el usuario pida preparar material de estudio, crear un simulador, generar un atlas conceptual, armar un tablero Kanban o procesar apuntes de una carpeta (por ejemplo `input/` o `material/`), analiza la intención y ejecuta solo las fases y subagentes necesarios.

## Inventario de recursos del proyecto

### Plantillas base (en `templates/`; no se sobrescriben al generar material)
- **Simulador de evaluación** (`templates/01-simulador-evaluacion-pro.html`), la plantilla principal y opción por defecto:
  - Banco interactivo en 7 formatos, con escala 1,0 a 7,0 al 60 %.
  - Vistas Clásica, Enfoque y Compacta, temporizador de simulacro y respaldo JSON.
  - Lee su contenido de `<script id="quiz-payload">`. Se compila con `python scripts/build_html.py --quiz <json> --out <ruta>`.
- **Atlas de estudio** (`templates/03-atlas-estudio-documentacion.html`):
  - Guía completa: 9 tipos de diagrama, tablas, casos con respuesta, mapa, tarjetas, impresión y control de cobertura.
  - Lee su contenido de `<script id="atlas-payload">`. Sigue `.claude/skills/atlas/SKILL.md` y compila con `python scripts/build_atlas.py --out <ruta>`.
- **Tablero Kanban** (`templates/07-tablero-operaciones-kanban.html`):
  - Columnas, límite WIP, filtros, métricas de flujo y exportación o importación JSON.
  - Sus tareas iniciales están en el arreglo `SEED`. Para una materia, copia la plantilla y reemplaza `SEED` por tareas de estudio por unidad.
  - *Pendiente de construir:* subtareas y bloques Pomodoro.

### Subagentes disponibles (invócalos con la herramienta Agent)
1. **`extractor-preguntas`** (Opus, escribe): lee `build/corpus.md` y genera `build/quiz_data.json` con rigor universitario, distractores diagnósticos y trazabilidad `source`. Deja el linter en `OK`.
2. **`auditor-psicometrico`** (Sonnet, solo lectura): audita el JSON contra el material fuente. Busca sesgos de longitud, pistas gramaticales, absolutos que delatan la respuesta, ambigüedades y preguntas triviales. Devuelve las correcciones por `id`.
3. **`auditor-fidelidad-visual`** (Sonnet, solo lectura): verifica que cada pregunta esté respaldada por la diapositiva o página citada, sin teoría inventada, y que ninguna mencione un diagrama sin `asset`.
4. **`qa-html-playwright`** (Sonnet): abre el HTML resultante en un navegador real y busca errores de consola, JSON roto, botones sin respuesta y fallos de layout.
   - Su navegador bloquea las URLs `file:`. Sirve la carpeta antes con la configuración `catalogo` de `.claude/launch.json` (`http://localhost:8766`) y pásale esa URL.
   - Si no está disponible, haz la prueba tú con el navegador integrado.

### Herramientas sin tokens
- `python scripts/extract_class.py`: genera `build/corpus.md` y `build/manifest.json` desde `input/`.
- `python scripts/lint_psychometrics.py build/quiz_data.json`: aplica reglas fijas de longitud, letras y formatos.
- `python scripts/build_atlas.py --check`: revisa que el atlas cubra todas las páginas.
- `python scripts/build_html.py`: inyecta el banco en la plantilla del simulador.
- `python scripts/inject_mascot.py`: propaga la barra compartida (mascota, Star, Aa y Animaciones) a todas las plantillas.

---

## Matriz de enrutamiento (decide según lo que pida el usuario)

| Intención del usuario | Artefactos a generar | Pipeline obligatorio |
| :--- | :--- | :--- |
| **"Hazme una prueba / simulador / banco de preguntas de X"** | Simulador compilado desde `templates/01-...` con un nuevo `quiz-payload` | `extract_class.py` → `extractor-preguntas` → linter → `auditor-psicometrico` → `auditor-fidelidad-visual` → `build_html.py` → `qa-html-playwright` |
| **"Ármame el atlas / guía de estudio / tarjetas de X"** | Atlas compilado desde `templates/03-...` con `build/atlas_data.json` | `extract_class.py` → skill `atlas` → `build_atlas.py` (cobertura en `OK`) → `auditor-fidelidad-visual` → `qa-html-playwright` |
| **"Organiza mi estudio / planifica los temas de X"** | Copia de `templates/07-...` precargada con unidades y tareas | Extraer unidades y temas del corpus y estimar carga → `qa-html-playwright` |
| **"Prepara todo el paquete de estudio para [Ramo/Evaluación]"** | Los 3 artefactos con el mismo título de materia, para que compartan el `slug` (`studyhub:<slug>:exam`, `:atlas`, `:kanban`) | Ejecuta en paralelo los flujos independientes (el Atlas y el Kanban no esperan al banco) y cierra con `qa-html-playwright` sobre los tres |
| **"Mejora el diseño / corrige un bug visual en las plantillas"** | Edición directa de las plantillas base | Aplica los cambios siguiendo `DESIGN_SYSTEM.md` → `node` + `new Function()` sobre cada `<script>` → `qa-html-playwright` |

---

## Reglas operativas estrictas

1. **Nunca sobrescribas las plantillas base** (`01-...`, `03-...`, `07-...`) al generar material de una asignatura. Crea siempre archivos nuevos, con nombre por materia y evaluación (por ejemplo `planificacion-estrategica-eval2-simulador.html`), nunca solo `estudio.html`.
   - **Destino por defecto:** `Escritorio\App Webs\<Nombre> vN\`, en una carpeta nueva por iteración y sin sobrescribir versiones anteriores.
   - **Además,** una copia en `Escritorio\Segundas sumativas 2026\<Ramo>\Simuladores\`, salvo que el usuario indique otra carpeta.
2. **Privacidad de apuntes.** Antes de cualquier operación de Git (`git add`, `git commit`, `git push`):
   - Verifica que `input/`, `build/`, `output/`, `material/` y `apuntes/` estén en `.gitignore`.
   - Revisa `git status`. Si alguno de esos archivos ya estaba rastreado, sácalo del índice con `git rm -r --cached <carpeta>` sin borrarlo del disco.
3. **Cero dependencias externas.** Nunca agregues links a CDNs, Google Fonts ni librerías externas en los HTML generados.
4. **Control de calidad sin saltos.**
   - Nunca inyectes preguntas en el HTML sin haberlas pasado por `auditor-psicometrico` y `auditor-fidelidad-visual`, ambos con `APROBADO`.
   - Nunca des por terminado un HTML sin la validación de `qa-html-playwright`, o una verificación equivalente en el navegador integrado: consola limpia y una prueba completa respondida.
5. **Confirmación de alcance cuando haya ambigüedad.** Si el usuario entrega material sin indicar qué artefacto quiere, usa `AskUserQuestion` antes de ejecutar y pregunta:
   - **Qué generar:** `Solo Simulador (Recomendado)`, `Paquete completo`, `Solo Atlas` o `Solo Kanban`. El simulador es el material por defecto.
   - **Cuántas preguntas,** si incluye el simulador (por ejemplo 15, 25, 50 o todas las posibles), explicando que más preguntas consumen más tokens.
   - **Qué formatos** de pregunta quiere.
   - **Nombre y carpeta de salida,** si no siguen el destino por defecto.

   Si el usuario ya especificó todo en su mensaje, ejecuta directo sin interrumpir.
6. **Reporte final honesto.** Indica qué subagentes aprobaron, qué se corrigió, dónde quedaron los archivos y qué no se verificó.
