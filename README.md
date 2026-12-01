# Máquina de Estudio

Generador open source para **Claude Code** que convierte tus apuntes y presentaciones (`PDF`, `PPTX`, `DOCX`, `MD`, `TXT`) en plataformas de estudio interactivas en **HTML autocontenido** (100% offline), optimizado para **mínimo consumo de tokens** y **aceleración GPU NVIDIA (CUDA)**.

Repositorio oficial: **[github.com/Alekztr/maquina-de-estudio](https://github.com/Alekztr/maquina-de-estudio)**

---

## Comandos Incluidos en Claude Code

| Comando | Qué hace |
| :--- | :--- |
| **`/estudio`** | Lanza el asistente interactivo: te pregunta cantidad de preguntas (`50`, `250`, `500` u `Other` explicando el consumo de tokens), modalidades (`Selección múltiple`, `Términos pareados`, `Desarrollo guiado`, `Ejercicios nuevos`), colores e imagen de portada. |
| **`/ampliar`** | Suma lotes extra de preguntas (`+50`, `+100`, `+200`) sin volver a extraer los PDFs ni regenerar el HTML desde cero. |
| **`/gpu-check`** | Diagnostica tu GPU NVIDIA (`CUDA`), OCR acelerado (`RapidOCR`), `Docling` y deduplicación semántica (`SentenceTransformers`). |

---

## Instalación

```bash
git clone https://github.com/Alekztr/maquina-de-estudio.git
cd maquina-de-estudio
pip install -r requirements.txt
# Opcional para aceleración NVIDIA CUDA:
# pip install -r requirements-gpu.txt
```

Coloca tus archivos de clase en `input/` (opcionalmente una imagen `input/portada.png`), abre Claude Code dentro de la carpeta y escribe `/estudio`.
