#!/usr/bin/env python3
"""
Validador psicométrico y de integridad visual para los 4 tipos de preguntas:
  - mcq (Selección múltiple)
  - matching (Términos pareados)
  - development (Desarrollo guiado con rúbrica)
  - applied_exercise (Ejercicios nuevos con pasos de resolución)
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD_DIR = ROOT / "build"

VISUAL_TRIGGERS = [
    "diagrama", "gráfico", "grafico", "figura", "esquema",
    "imagen", "tabla", "curva", "observa", "muestra en la"
]
BANNED_OPTIONS = [
    "todas las anteriores", "ninguna de las anteriores",
    "a y b son correctas", "b y c son correctas"
]


def main():
    if len(sys.argv) < 2:
        print("Uso: python scripts/lint_psychometrics.py build/quiz_data.json")
        sys.exit(1)

    quiz_path = Path(sys.argv[1])
    if not quiz_path.exists():
        print(f"ERROR: No existe {quiz_path}")
        sys.exit(1)

    data = json.loads(quiz_path.read_text(encoding="utf-8"))
    questions = data.get("questions", [])
    if not questions:
        print("ERROR: quiz_data.json no contiene preguntas.")
        sys.exit(1)

    errors = []
    mcq_correct_indices = []
    mcq_longest_is_correct = 0
    mcq_count = 0
    type_counts = Counter()

    for idx, q in enumerate(questions, start=1):
        q_type = q.get("type", "mcq")
        type_counts[q_type] += 1
        q_text = q.get("question", "").strip()
        source = q.get("source", "").strip()
        explanation = q.get("explanation", "").strip()
        asset = q.get("asset")

        if not q_text:
            errors.append(f"P{idx}: Enunciado vacío.")
        if not source:
            errors.append(f"P{idx}: Falta cita obligatoria 'source'.")
        if not explanation:
            errors.append(f"P{idx}: Falta 'explanation' para enseñar al estudiante cuando se equivoque.")

        # Validar integridad de diagramas en todos los tipos
        combined_text = (q_text + " " + explanation).lower()
        if any(w in combined_text for w in VISUAL_TRIGGERS) and not asset:
            errors.append(f"P{idx}: Menciona elemento visual pero 'asset' es null.")
        if asset and not (BUILD_DIR / asset).exists():
            errors.append(f"P{idx}: El archivo '{asset}' no existe en build/.")

        if q_type in {"mcq", "applied_exercise"}:
            opts = q.get("options", [])
            ans = q.get("correct_index")
            if len(opts) != 4 or ans not in {0, 1, 2, 3}:
                errors.append(f"P{idx} ({q_type}): Debe tener 4 opciones y correct_index en 0..3.")
                continue

            mcq_count += 1
            mcq_correct_indices.append(ans)
            lengths = [len(o.strip()) for o in opts]
            if lengths[ans] == max(lengths):
                mcq_longest_is_correct += 1

            distractor_lengths = [lengths[i] for i in range(4) if i != ans]
            avg_distractor = sum(distractor_lengths) / 3.0
            if avg_distractor > 0 and lengths[ans] > avg_distractor * 1.45:
                errors.append(
                    f"P{idx} ({q_type}): Correcta demasiado extensa ({lengths[ans]} vs {avg_distractor:.0f} chars distractores)."
                )

            for opt in opts:
                if any(b in opt.lower() for b in BANNED_OPTIONS):
                    errors.append(f"P{idx}: Opción prohibida ('{opt}').")

            if q_type == "applied_exercise" and not q.get("steps"):
                errors.append(f"P{idx} (applied_exercise): Debe incluir 'steps' paso a paso.")

        elif q_type == "matching":
            pairs = q.get("pairs", [])
            if len(pairs) < 3 or any(not p.get("left") or not p.get("right") for p in pairs):
                errors.append(f"P{idx} (matching): Debe tener al menos 3 pares válidos {{left, right}}.")

        elif q_type == "development":
            rubric = q.get("rubric_points", [])
            model_ans = q.get("model_answer", "").strip()
            if len(rubric) < 2 or not model_ans:
                errors.append(f"P{idx} (development): Requiere al menos 2 'rubric_points' y 'model_answer'.")

        elif q_type == "truefalse":
            if not isinstance(q.get("answer"), bool):
                errors.append(f"P{idx} (truefalse): 'answer' debe ser true o false.")
            if not str(q.get("justification", "")).strip():
                errors.append(f"P{idx} (truefalse): Falta 'justification' que explique por qué es verdadero o falso.")

        elif q_type == "ordering":
            items = q.get("items", [])
            if len(items) < 3 or any(not str(t).strip() for t in items):
                errors.append(f"P{idx} (ordering): Debe tener al menos 3 'items' en el orden correcto.")

        elif q_type == "cloze":
            blanks = q.get("blanks", [])
            if not 2 <= len(blanks) <= 3 or any(len(b.get("options", [])) < 2 or b.get("answer") not in b["options"] for b in blanks):
                errors.append(f"P{idx} (cloze): Requiere 2 o 3 'blanks' con 'answer' incluida en 'options'.")
            if any(q.get("text", "").count("{{%d}}" % k) != 1 for k in range(len(blanks))):
                errors.append(f"P{idx} (cloze): 'text' debe usar una vez cada marcador, desde el 0.")

        elif q_type == "numeric":
            if not isinstance(q.get("answer"), (int, float)) or isinstance(q.get("answer"), bool):
                errors.append(f"P{idx} (numeric): 'answer' debe ser un número.")
            if not q.get("steps"):
                errors.append(f"P{idx} (numeric): Debe incluir 'steps' paso a paso.")
        else:
            errors.append(f"P{idx}: Tipo de pregunta desconocido '{q_type}'.")

    if mcq_count > 0:
        ratio_longest = mcq_longest_is_correct / mcq_count
        if ratio_longest > 0.35:
            errors.append(
                f"Sesgo global de longitud: en {ratio_longest:.0%} de los ítems de alternativas la correcta es la más larga (máx 35%)."
            )
        counts = Counter(mcq_correct_indices)
        if mcq_count >= 8:
            for slot in range(4):
                share = counts[slot] / mcq_count
                if share > 0.40:
                    letter = "ABCD"[slot]
                    errors.append(f"Desbalance de letras: {letter} es correcta en {share:.0%} de los ítems (máx 40%).")

    if errors:
        print("FALLO DE VALIDACIÓN PSICOMÉTRICA:")
        for e in errors:
            print(" -", e)
        sys.exit(1)

    print(f"OK: {len(questions)} ítems validados | Tipos: {dict(type_counts)}")


if __name__ == "__main__":
    main()
