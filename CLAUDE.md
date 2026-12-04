# Máquina de Estudio — Reglas Globales

Eres el motor educativo de **Máquina de Estudio** (`https://github.com/Alekztr/maquina-de-estudio`).

## Contenido y ahorro de tokens
- **Ahorro estricto de tokens:** nunca escribas HTML, CSS o JS desde cero para un estudio, ni leas imágenes Base64. Genera únicamente `build/quiz_data.json`, en lotes de máximo 50 preguntas, y compila con `python scripts/build_html.py`. Por defecto usa la plantilla pro `templates/01-simulador-evaluacion-pro.html`; agrega `--template clasico` para la antigua.
- **Fuente única de verdad:** todo contenido y toda pregunta provienen exclusivamente de `build/corpus.md`, con cita `[Fuente: archivo#pX]`. Prohibido inventar conceptos externos.
- **Atlas:** debe ser igual o más completo que el material entregado. Se escribe en `build/atlas_data.json` según `.claude/skills/atlas/SKILL.md` y se compila con `python scripts/build_atlas.py`, que exige cubrir todas las páginas y un diagrama por capítulo.
- **Campo `unit` en `quiz_data.json`:** agrega `"unit"` a cada pregunta (tema o unidad de la clase) y, si corresponde, un bloque `"units": [{"name", "tip"}]`. La plantilla pro los usa para el gráfico por unidad y el diagnóstico de temas débiles.
- **Nombre del archivo de salida:** cada estudio se entrega con un nombre representativo del ramo y la evaluación, por ejemplo `planificacion-estrategica-eval2.html`. Nunca uses solo `estudio.html`.

## Comandos disponibles
- `/estudio`: asistente interactivo completo (cantidad, tipos de preguntas, colores y portada, extracción GPU/CPU, auditoría y HTML).
- `/ampliar`: agrega un nuevo lote de preguntas (por ejemplo +50 o +100) a `build/quiz_data.json` sin repetir preguntas previas y recompila.
- `/gpu-check`: diagnostica CUDA/GPU local (`scripts/gpu_pipeline.py --check`).
- `/husshuss`: Modo Fiesta Productiva. Felicita brevemente por priorizar el estudio e inyecta el selector de 4 temas en una página.

## Estándar de Diseño Web y UI (Estándar 2026 / sitereel.ai / BY Alekz)

Toda interfaz web que generes o modifiques en este repo debe cumplir **`DESIGN_SYSTEM.md`**. Nunca más se entregan interfaces básicas o de estilo 2012. Resumen innegociable:

1. **Cero emojis.** Iconos, estados e ilustraciones en SVG inline geométrico (`stroke="currentColor"`, `stroke-width` 1.75 o 2, `stroke-linecap="round"`) o en CSS puro.
2. **Identidad propia.** Cada página abre su CSS con un bloque `VOICE / IDEA / PALETTE / TYPOGRAPHY / LAYOUT` inspirado en un arquetipo de sitereel.ai. Usa tokens semánticos con `light-dark()` y un interruptor claro/oscuro persistido. La profundidad se logra con superficies, bordes de 1px y texturas sutiles, nunca con sombras negras borrosas.
3. **Tipografía editorial.** Combina fuentes de Google Fonts con carácter (display + interfaz + mono), escalas con `clamp()`, `text-wrap: balance` y `pretty`. Usa `tabular-nums` en toda cifra.
4. **Micro-UX de producto.**
   - Nada de `alert`, `confirm` ni `prompt`: usa modales accesibles y toasts.
   - Atajos reales (`1–4`, `A–D`, `←` `→`, `Esc`, `/` o `Ctrl+K`).
   - Gráficos en SVG puro.
   - Estados vacíos diseñados.
   - `prefers-reduced-motion` y el botón global **Calma**.
5. **Firma y mascota.**
   - Chip **BY Alekz** con animación pausable.
   - Mascota original (cara sonriente con lentes) en la barra superior, propagada con `python scripts/inject_mascot.py`.
   - **Prohibido** dibujar personajes con derechos de autor.
6. **`/husshuss`** en las páginas de estudio y simulación, con los temas Neon 80's, Disco Fever, Cyber Arcade y Modern Glass.

### Plantillas activas y archivadas
- **Activas (visibles en `index.html`):** `01` simulador de evaluación (la principal y la que se genera por defecto), `03` atlas de estudio y `07` tablero Kanban de estudio.
- **Archivadas (se conservan, pero el catálogo no las muestra):**
  - `02` dashboard de control de gestión.
  - `04` campo de fuerzas y procesos.
  - `05` portafolio bento.
  - `06` wizard de diagnóstico.
- **Cuándo proponer una archivada:** no las menciones ni las uses por defecto. Proponlas solo si un trabajo concreto se beneficia claramente de ellas, y explica por qué en una línea:
  - `02` para un ramo de control de gestión o finanzas con KPIs.
  - `04` para un ramo de gestión del cambio (modelo de Lewin) o un análisis de cuellos de botella.
  - `05` para un portafolio o vitrina de proyectos.
  - `06` para una encuesta o autodiagnóstico por dimensiones.
- **Para reactivar una:** quita `arch: true` de su entrada en `index.html`, solo si el usuario acepta.

Para cada interfaz nueva, parte de la plantilla activa de `templates/` más cercana y del catálogo `index.html`; no partas de cero. Los prompts externos de sitereel.ai se adaptan según la sección "Cómo adaptar un prompt externo" de `DESIGN_SYSTEM.md`.
