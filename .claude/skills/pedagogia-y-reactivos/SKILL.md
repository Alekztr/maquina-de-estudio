---
name: pedagogia-y-reactivos
description: Reglas de fidelidad documental, integridad de diagramas, calibración de alternativas y tutoría paso a paso al equivocarse para los 4 tipos de preguntas.
---

# Reglas de Construcción de Reactivos y Tutoría Activa

## 1. Cero Invención (Grounding Estricto)
- Usa EXCLUSIVAMENTE conceptos, fórmulas, datos y criterios presentes en `build/corpus.md`.
- Todo ítem requiere `"source": "archivo#pX"`.

## 2. Integridad Visual de Diagramas
- Prohibido mencionar *"en el gráfico"*, *"según el diagrama"*, *"observa la figura"* o *"en la tabla"* si `"asset"` es `null`.
- Cuando `build/corpus.md` indique `[DIAGRAMA DISPONIBLE: assets/...]`, inclúyelo en `"asset"` al formular preguntas sobre esa figura.

## 3. Esquema JSON de los 4 Tipos de Reactivos (`build/quiz_data.json`)

Cada objeto dentro de `"questions"` debe incluir `"type"` con uno de estos 4 valores exactos:

### A. `"type": "mcq"` (Selección Múltiple — Default)
- 4 alternativas (`options`) de extensión equilibrada: la correcta nunca debe superar `1.45x` el promedio de caracteres de los distractores, y en el total del cuestionario la más larga solo puede ser correcta en `<= 35%` de los ítems.
- `"explanation"` debe enseñar al estudiante cuando falla: primero indica **por qué los distractores confunden** y luego explica **el razonamiento correcto paso a paso** citando el apunte.
```json
{
  "id": 1,
  "type": "mcq",
  "question": "...",
  "options": ["...", "...", "...", "..."],
  "correct_index": 1,
  "explanation": "Por qué se falla y resolución paso a paso...",
  "source": "clase1.pdf#p4",
  "asset": null
}
```

### B. `"type": "matching"` (Términos Pareados)
- Entre 4 y 6 pares (`pairs`) extraídos de la misma unidad/clase para relacionar concepto/fórmula (`left`) con su definición/efecto/resultado (`right`).
```json
{
  "id": 2,
  "type": "matching",
  "question": "Relaciona cada concepto de la clase con su definición o efecto correspondiente:",
  "pairs": [
    {"left": "Concepto A", "right": "Definición A"},
    {"left": "Concepto B", "right": "Definición B"},
    {"left": "Concepto C", "right": "Definición C"},
    {"left": "Concepto D", "right": "Definición D"}
  ],
  "explanation": "Guía de diferenciación entre los conceptos...",
  "source": "clase1.pdf#p7",
  "asset": null
}
```

### C. `"type": "development"` (Desarrollo Guiado con Rúbrica)
- Pregunta abierta de análisis, comparación o justificación basada en la clase.
- Incluye `"rubric_points"` (lista de 3 a 4 ideas clave obligatorias que debe contener una respuesta completa) y `"model_answer"` (respuesta ejemplar paso a paso).
```json
{
  "id": 3,
  "type": "development",
  "question": "Explica y contrasta...",
  "rubric_points": [
    "Punto clave 1 respaldado en el texto",
    "Punto clave 2 respaldado en el texto",
    "Conclusión o condición de borde vista en clase"
  ],
  "model_answer": "Desarrollo completo paso a paso...",
  "explanation": "Errores frecuentes al desarrollar este tema...",
  "source": "clase1.pdf#p9",
  "asset": null
}
```

### D. `"type": "applied_exercise"` (Ejercicios Nuevos de Aplicación)
- Problema inédito creado **cambiando valores numéricos, parámetros o contexto empresarial/clínico/técnico** sobre una fórmula, algoritmo o regla presente en `build/corpus.md` (nunca inventando fórmulas que no estén en la clase).
- Puede evaluarse con 4 alternativas numéricas/conclusivas (`options` + `correct_index`) y **obligatoriamente** incluye `"steps"` (lista ordenada de pasos de resolución) para enseñar al estudiante paso a paso cuando se equivoca.
```json
{
  "id": 4,
  "type": "applied_exercise",
  "question": "Nuevo escenario con datos modificados basado en la fórmula de pág. 12...",
  "options": ["Resultado A", "Resultado B", "Resultado C", "Resultado D"],
  "correct_index": 2,
  "steps": [
    "Paso 1: Identificar datos y fórmula del apunte...",
    "Paso 2: Sustituir valores...",
    "Paso 3: Interpretar el resultado..."
  ],
  "explanation": "Diagnóstico del error típico de cálculo o signo...",
  "source": "clase1.pdf#p12",
  "asset": null
}
```
