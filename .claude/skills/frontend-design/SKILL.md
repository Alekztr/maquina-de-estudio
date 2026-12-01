---
name: frontend-design
description: Personalización visual de output/estudio.html mediante templates/estudio_base.html y scripts/build_html.py sin reescribir código desde cero.
---

# Personalización Visual sin Desperdicio de Tokens

El repositorio ya cuenta con la plantilla interactiva completa **`templates/estudio_base.html`**, que soporta:
- Renderizado de los 4 tipos de preguntas (`mcq`, `matching`, `development`, `applied_exercise`), filtro por tipo y modo **"Repasar solo mis errores"**.
- Tutoría pedagógica inmediata al equivocarse (diagnóstico del error, pasos de resolución, rúbrica interactiva y cita exacta `[Fuente: archivo#pX]`).
- Visor de diagramas con zoom modal (lightbox) y soporte para imagen de portada personalizada en Base64.
- Barra de apoyo open source con botón **⭐ Dale Star al repo en GitHub** (`https://github.com/Alekztr/maquina-de-estudio`).

Para compilar o ajustar los colores/portada, ejecuta `scripts/build_html.py`:
```bash
python scripts/build_html.py --theme "auto" --cover "none"
```
Valores soportados en `--theme`: `"auto"`, `"tecnico"`, `"esmeralda"`, `"oscuro"`, `"editorial"`, o cualquier código hexadecimal (ej. `"#0ea5e9"`).
