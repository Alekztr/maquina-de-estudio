---
description: Agrega más preguntas (ej. +50 o +100) a build/quiz_data.json sin re-extraer clases ni gastar tokens en HTML.
allowed-tools: Bash, Read, Write, Edit, AskUserQuestion
---

1. Verifica que existan `build/corpus.md` y `build/quiz_data.json`. Si no existen, indica al usuario que ejecute primero `/estudio`.
2. Pregunta con `AskUserQuestion` cuántas preguntas nuevas desea sumar (`+50`, `+100`, `+200`, `Other`) y de qué tipos (`Selección múltiple`, `Términos pareados`, `Desarrollo guiado`, `Ejercicios nuevos`).
3. Lee los enunciados existentes en `build/quiz_data.json` y genera el nuevo lote en bloques de 50 sin repetir temas ya cubiertos, conservando las citas `"source"` y `"asset"`.
4. Ejecuta en secuencia:
   ```bash
   python scripts/gpu_pipeline.py --dedup build/quiz_data.json
   python scripts/lint_psychometrics.py build/quiz_data.json
   python scripts/build_html.py
   ```
