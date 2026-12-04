---
name: atlas
description: Cómo escribir y compilar un Atlas de estudio completo y visual (build/atlas_data.json), con cobertura comprobada de todas las páginas. Úsala al crear o actualizar un atlas, guía de estudio o resumen de una materia.
---

# Atlas de estudio completo

**Meta:** que el estudiante pueda estudiar solo con el atlas. Debe ser igual o mejor que el material recibido. No es un resumen.

## Pasos
1. Ejecuta `python scripts/extract_class.py` y lee **todo** `build/corpus.md`, sin saltar páginas.
2. Mira también las láminas como imagen. Los ciclos, matrices y anillos no aparecen en el texto. Arma un mosaico con PyMuPDF para gastar pocos tokens.
3. Lista cada página y decide a qué capítulo va. Solo se omiten portadas y contraportadas, con su motivo en `skip`.
4. Escribe `build/atlas_data.json` con un script de Python. Si hay una pauta o prueba, copia sus preguntas completas con una expresión regular; no las resumas.
5. Ejecuta `python scripts/build_atlas.py --check`. Agrega lo que falte hasta que no haya `FALLO`. No bajes `--min` para aprobar.
6. Compila con `--out`, pide revisión a `auditor-fidelidad-visual` y prueba en el navegador: sin errores, sin textos cortados, en computador y celular.

## Reglas de contenido
- Conserva cada definición, lista, fórmula, número, ley, excepción, ejemplo, truco y tabla.
- Usa palabras simples y oraciones cortas. Explica toda sigla la primera vez.
- Si dos fuentes se contradicen, muestra ambas y avísalo.
- Nada inventado. Todo bloque lleva cita en `s`, por ejemplo `"C6#p3-5, G#p2"`.
- **El porcentaje mide palabras, no comprensión.** Nunca pongas listas de palabras sueltas para subirlo.

## Reglas visuales
- Mínimo un diagrama por capítulo. Además, convierte en diagrama **toda** secuencia, ciclo, clasificación, decisión, antes/después, matriz y comparación de números.
- Reproduce los esquemas de la clase con los datos del corpus. Si un esquema no calza en ningún tipo, usa `fig` con su archivo de `build/assets/`.

| `kind` | Sirve para | Campos |
| :--- | :--- | :--- |
| `hub` | componentes de una idea | `center`, `items` |
| `cycle` | ciclo; con `arrows: false`, rueda | `center`, `items` (3 a 6) |
| `flow` | pasos en orden | `items`: texto o `[título, detalle]` |
| `decision` | preguntas sí/no | `items`: `{q, yes, out, no, c}`; `end` |
| `matrix` | cuadrante 2×2 | `x`, `y`, `cells` (4), `key` |
| `line` | antes y después | `point`, `labels`, `before`, `after` |
| `bars` | comparar números | `rows`: `{label, parts: [[nombre, valor]], note, out}`; `ref`, `max` |
| `ladder` | niveles crecientes | `items` |
| `tree` | jerarquía | `root`, `items` |

Todos llevan además `t: "diagram"`, `title` y `s`.

## Forma del JSON
- **Raíz:** `subject`, `slug`, `intro`, `sources` (`{"C6": {"file", "name"}}`), `skip`, `boilerplate` (líneas repetidas de encabezado), `chapters`, `nodes`, `edges`, `cards`, `mapBox`.
- **Capítulo:** `id`, `t`, `lead`, `goals`, `blocks`, `check` (`[pregunta, respuesta, cita]`).
- **Bloques:** `h{x}`, `p{x}`, `list{x, items, n}`, `table{head, rows, foot}`, `compare{sides: [{h, items}]}`, `formula{x}`, `note{kind: clave|truco|trampa|ejemplo, title, x}`, `diagram`, `case{q, o, a, why, ctx, tag}`, `qa{q, a}`, `fig{src, x}`. La negrita se escribe `**así**`.
- **Orden sugerido:** método para la prueba, temas, cálculos paso a paso, prueba anterior resuelta, repaso rápido.
