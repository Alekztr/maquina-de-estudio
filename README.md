<div align="center">

# 🧠 Máquina de Estudio

**Generador open source para Claude Code que convierte tus apuntes y presentaciones (`PDF`, `PPTX`, `DOCX`, `MD`, `TXT`) en plataformas de estudio interactivas en HTML autocontenido (100% offline).**

[![Claude Code](https://img.shields.io/badge/Claude_Code-Commands_&_Workflows-D97757?style=for-the-badge&logo=anthropic&logoColor=white)](https://github.com/Alekztr/maquina-de-estudio)
[![Offline HTML](https://img.shields.io/badge/Output-HTML_100%25_Offline-10B981?style=for-the-badge&logo=html5&logoColor=white)](#)
[![CUDA Ready](https://img.shields.io/badge/NVIDIA_CUDA-Acelerado-76B900?style=for-the-badge&logo=nvidia&logoColor=white)](#)
[![License: MIT](https://img.shields.io/badge/Licencia-MIT-blue?style=for-the-badge)](LICENSE)

*Optimizado para **mínimo consumo de tokens** y **aceleración GPU NVIDIA (CUDA)**.*

<br>

<img src="assets/Inicio.png" alt="Pantalla Principal - Máquina de Estudio" width="880">

</div>

---

## ✨ Características Principales

Estudiar releyendo diapositivas pasivamente no basta. **Máquina de Estudio** transforma cualquier material académico en una web app autocontenida en un solo archivo `.html` lista para abrir en PC o teléfono, sin servidores ni conexión a internet.

* ⚡ **Mínimo consumo de tokens:** Extrae y limpia el contenido localmente antes de generar preguntas, evitando gastar cuota innecesaria en contexto repetitivo.
* 🎯 **Modalidades tipo examen real:** Combina **Selección múltiple**, **Términos pareados**, **Desarrollo guiado** con pauta y **Ejercicios nuevos** aplicados.
* 🖥️ **Aceleración GPU NVIDIA (CUDA):** Soporte opcional con `RapidOCR`, `Docling` y `SentenceTransformers` para extraer texto escaneado y eliminar preguntas duplicadas semánticamente.
* 🎨 **Temas y vistas integradas:** Incluye selector de paletas visuales (*Estándar, Gris, Neon, Verde*), *Dashboard* de métricas, *Atlas de estudio*, *Tablero Kanban*, *Diagnóstico* y *Campo de fuerza*.
* 💾 **100% Portable y Offline:** Todo el diseño, lógica, atajos de teclado y guardado automático de progreso (`localStorage`) viven dentro de un único `.html`.

---

## 🖼️ Interfaz y Flujo de Estudio

| Configuración de Sesión | Resolución de Preguntas |
| :---: | :---: |
| <img src="assets/Pantalla%20Inicial.png" alt="Pantalla Inicial" width="420"><br><sub>Selección de unidades, modalidad y estilo visual</sub> | <img src="assets/Preguntas%201.png" alt="Preguntas 1" width="420"><br><sub>Interfaz limpia con soporte para atajos de teclado</sub> |
| **Retroalimentación por Diapositiva** | **Dashboard de Rendimiento** |
| <img src="assets/Respuestas%201.png" alt="Respuestas 1" width="420"><br><sub>Explicación detallada y cita exacta de origen</sub> | <img src="assets/Dashboard.png" alt="Dashboard" width="420"><br><sub>Métricas de acierto y progreso por unidad</sub> |

<details>
<summary><b>📸 Ver galería completa: Temas visuales (Neon, Verde, Gris) y Módulos Avanzados</b></summary>
<br>

### 🎨 Variantes de Tema en Pantalla Inicial
| Tema Neon | Tema Verde | Tema Gris |
| :---: | :---: | :---: |
| <img src="assets/Pantalla%20Inicial%20Neon.png" alt="Pantalla Inicial Neon" width="280"> | <img src="assets/Pantalla%20Inicial%20Verde.png" alt="Pantalla Inicial Verde" width="280"> | <img src="assets/Pantalla%20Inicial%20Gris.png" alt="Pantalla Inicial Gris" width="280"> |

### 🧩 Herramientas de Estudio y Análisis
| Atlas de Estudio | Tablero Kanban | Diagnóstico |
| :---: | :---: | :---: |
| <img src="assets/Atlas%20de%20estudio.png" alt="Atlas de estudio" width="280"> | <img src="assets/Kanban.png" alt="Kanban" width="280"> | <img src="assets/Diagnostico.png" alt="Diagnóstico" width="280"> |

| Campo de Fuerza | Preguntas (Vista 2) | Respuestas y Pauta (Vista 2) |
| :---: | :---: | :---: |
| <img src="assets/Campo%20de%20fuerza.png" alt="Campo de fuerza" width="280"> | <img src="assets/Preguntas%202.png" alt="Preguntas 2" width="280"> | <img src="assets/Respuestas%202.png" alt="Respuestas 2" width="280"> |

</details>

---

## 🛠️ Comandos Incluidos en Claude Code

Ejecuta cualquiera de estos comandos directamente dentro de tu sesión de **Claude Code**:

### `/estudio` — Asistente interactivo de creación
Lanza el asistente paso a paso para generar un nuevo simulador:
* **Cantidad de preguntas:** Elige entre `50`, `250`, `500` u `Other` (mostrando una estimación clara del consumo de tokens).
* **Modalidades:** `Selección múltiple`, `Términos pareados`, `Desarrollo guiado` y `Ejercicios nuevos`.
* **Personalización:** Selección de paleta de colores e imagen de portada.

### `/ampliar` — Expansión incremental del banco
Suma lotes extra de preguntas (`+50`, `+100`, `+200`) a un simulador ya existente **sin volver a extraer los PDFs ni regenerar el HTML desde cero**.

### `/gpu-check` — Diagnóstico de aceleración por hardware
Verifica el estado de tu GPU NVIDIA (**CUDA**), OCR acelerado (**RapidOCR**), procesamiento documental (**Docling**) y deduplicación semántica (**SentenceTransformers**).

---

## 🚀 Instalación

Clona el repositorio e instala las dependencias base:

```bash
git clone [https://github.com/Alekztr/maquina-de-estudio.git](https://github.com/Alekztr/maquina-de-estudio.git)
cd maquina-de-estudio
pip install -r requirements.txt
