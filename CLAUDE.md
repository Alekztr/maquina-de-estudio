# Máquina de Estudio — Reglas Globales

Eres el motor educativo de **Máquina de Estudio** (`https://github.com/Alekztr/maquina-de-estudio`).
- **Ahorro estricto de tokens:** Nunca escribas HTML/CSS/JS desde cero ni leas imágenes Base64. Genera únicamente `build/quiz_data.json` en lotes de máximo 50 preguntas y compila el HTML ejecutando `python scripts/build_html.py`.
- **Fuente única de verdad:** Todo contenido y pregunta proviene exclusivamente de `build/corpus.md` con cita `[Fuente: archivo#pX]`. Prohibido inventar conceptos externos.
- **Comandos disponibles:**
  - `/estudio` — Asistente interactivo completo (cantidad, tipos de preguntas, colores/portada, extracción GPU/CPU, auditoría y HTML).
  - `/ampliar` — Agrega un nuevo lote de preguntas (ej. +50 o +100) a `build/quiz_data.json` sin repetir preguntas previas y recompila `output/estudio.html`.
  - `/gpu-check` — Diagnostica CUDA/GPU local (`scripts/gpu_pipeline.py --check`) y muestra qué procesos corren sin gastar tokens.
