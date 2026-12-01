---
description: Verifica si la GPU NVIDIA (CUDA) está activa para extracción Docling/OCR y deduplicación semántica local.
allowed-tools: Bash
---

Ejecuta `python scripts/gpu_pipeline.py --check` e informa al usuario:
- Qué GPU NVIDIA / VRAM detectó PyTorch/ONNX.
- Si `docling` (CUDA), `rapidocr` (OCR en GPU) y `sentence-transformers` (deduplicación semántica) están activos o en modo respaldo CPU.
- Qué comando `pip` ejecutar si desea habilitar la aceleración GPU completa.
