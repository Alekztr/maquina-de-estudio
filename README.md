<div align="center">

# 🧠 Máquina de Estudio

**Transforma tus apuntes, PDFs y diapositivas en simuladores interactivos de alto rendimiento con Claude Code.**

[![Claude Code](https://img.shields.io/badge/Claude_Code-Skill_&_Workflow-D97757?style=for-the-badge&logo=anthropic&logoColor=white)](https://github.com/Alekztr/maquina-de-estudio)
[![Offline HTML](https://img.shields.io/badge/Output-HTML_100%25_Offline-10B981?style=for-the-badge&logo=html5&logoColor=white)](#)
[![CUDA Ready](https://img.shields.io/badge/NVIDIA_CUDA-Acelerado-76B900?style=for-the-badge&logo=nvidia&logoColor=white)](#)
[![License: MIT](https://img.shields.io/badge/Licencia-MIT-blue?style=for-the-badge)](LICENSE)

*Optimizado para mínimo consumo de tokens, extracción inteligente de documentos y estudio sin distracciones.*

</div>

---

<!-- 💡 TIP PRO: Sube una captura de tu simulador en una carpeta `assets/` de tu repo y descomenta la línea de abajo para que se vea apenas entren al perfil: -->
<!-- <p align="center"><img src="assets/preview.png" alt="Vista previa de Máquina de Estudio" width="850"></p> -->

## ✨ ¿Por qué Máquina de Estudio?

Estudiar leyendo diapositivas pasivamente no funciona. **Máquina de Estudio** convierte cualquier material académico (`PDF`, `PPTX`, `DOCX`, `MD`, `TXT`) en una plataforma web autocontenida en un solo archivo `.html` lista para usar en PC o celular, sin servidores ni internet.

* ⚡ **Mínimo consumo de tokens:** Procesa documentos pesados localmente antes de generar preguntas, evitando gastar cuota innecesaria en contexto repetitivo.
* 🎯 **Modalidades tipo examen real:** Combina selección múltiple, verdadero/falso con justificación, términos pareados, ejercicios nuevos y preguntas de desarrollo con pauta y rúbrica.
* 🖥️ **Aceleración por GPU (NVIDIA CUDA):** Integración opcional con `RapidOCR`, `Docling` y `SentenceTransformers` para extraer texto escaneado y eliminar preguntas duplicadas semánticamente.
* 💾 **100% Portable y Offline:** Todo el diseño, lógica, atajos de teclado y guardado de progreso (`localStorage`) viven dentro de un único archivo `.html`.

---

## 🛠️ Comandos en Claude Code

Una vez instalado, puedes invocar los comandos directamente dentro de tu sesión de **Claude Code**:

### `/estudio` — Asistente de generación interactivo
Lanza el flujo guiado paso a paso para construir tu simulador desde cero:
* **Cantidad de preguntas:** Elige entre lotes rápidos (`50`), completos (`250`, `500`) o personalizados (`Other`) con estimación transparente de consumo de tokens.
* **Modalidades:** Selección múltiple, Términos pareados, Desarrollo guiado y Ejercicios nuevos.
* **Personalización:** Define paleta de colores, estilo visual e imagen de portada.

### `/ampliar` — Expansión incremental sin reprocesar
Suma lotes adicionales de preguntas (`+50`, `+100`, `+200`) a un simulador ya creado **sin volver a leer los PDFs ni regenerar el HTML desde cero**, manteniendo el progreso previo intacto.

### `/gpu-check` — Diagnóstico de aceleración por hardware
Verifica el estado de tu entorno local para procesamiento acelerado:
* Disponibilidad de **CUDA** en GPU NVIDIA.
* Motores de extracción y OCR (**RapidOCR** y **Docling**).
* Deduplicación semántica mediante **SentenceTransformers**.

---

## 🚀 Instalación Rápida

Clona el repositorio e instala las dependencias base:

```bash
git clone [https://github.com/Alekztr/maquina-de-estudio.git](https://github.com/Alekztr/maquina-de-estudio.git)
cd maquina-de-estudio
pip install -r requirements.txt
