#!/usr/bin/env python3
"""
Módulo de aceleración GPU (NVIDIA CUDA) con respaldo automático a CPU:
  1. --check : Diagnostica PyTorch CUDA, Docling, RapidOCR y SentenceTransformers.
  2. --ocr-assets : Extrae texto incrustado dentro de diagramas/imágenes en GPU/ONNX
     para enriquecer build/corpus.md sin gastar tokens de visión en Claude.
  3. --dedup <quiz_data.json> : Elimina preguntas semánticamente duplicadas en lotes
     grandes (250-500 ítems) usando embeddings en GPU o similitud léxica en CPU.
"""
import argparse
import json
import re
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def detect_hardware() -> dict:
    info = {
        "cuda_available": False,
        "gpu_name": None,
        "vram_gb": None,
        "docling_installed": False,
        "rapidocr_installed": False,
        "sentence_transformers_installed": False,
    }
    try:
        import torch
        if torch.cuda.is_available():
            info["cuda_available"] = True
            info["gpu_name"] = torch.cuda.get_device_name(0)
            props = torch.cuda.get_device_properties(0)
            info["vram_gb"] = round(props.total_memory / (1024 ** 3), 2)
    except Exception:
        pass

    for pkg, key in [
        ("docling", "docling_installed"),
        ("rapidocr_onnxruntime", "rapidocr_installed"),
        ("sentence_transformers", "sentence_transformers_installed"),
    ]:
        try:
            __import__(pkg)
            info[key] = True
        except Exception:
            pass

    return info


def ocr_image_gpu(image_path: Path) -> str:
    """Lee texto dentro de un diagrama recortado usando RapidOCR (CUDA/ONNX) si está instalado."""
    try:
        from rapidocr_onnxruntime import RapidOCR
        engine = RapidOCR()
        result, _ = engine(str(image_path))
        if not result:
            return ""
        lines = [item[1].strip() for item in result if len(item) >= 2 and item[1].strip()]
        return " | ".join(lines)
    except Exception:
        return ""


def deduplicate_questions(quiz_path: Path, threshold: float = 0.86) -> dict:
    data = json.loads(quiz_path.read_text(encoding="utf-8"))
    questions = data.get("questions", [])
    if len(questions) <= 1:
        return {"before": len(questions), "after": len(questions), "removed": 0, "backend": "none"}

    texts = [q.get("question", "").strip() for q in questions]
    keep_indices = []
    backend = "cpu_lexical"

    try:
        from sentence_transformers import SentenceTransformer, util
        import torch

        device = "cuda" if torch.cuda.is_available() else "cpu"
        backend = f"sentence_transformers_{device}"
        model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", device=device)
        embeddings = model.encode(texts, convert_to_tensor=True, show_progress_bar=False)
        sim_matrix = util.cos_sim(embeddings, embeddings)

        for i in range(len(questions)):
            is_dup = False
            for j in keep_indices:
                if float(sim_matrix[i][j]) >= threshold:
                    is_dup = True
                    break
            if not is_dup:
                keep_indices.append(i)
    except Exception:
        # Respaldo CPU ligero sin descargar modelos
        norm_texts = [re.sub(r"\W+", " ", t.lower()).strip() for t in texts]
        for i, cand in enumerate(norm_texts):
            is_dup = False
            for j in keep_indices:
                if SequenceMatcher(None, cand, norm_texts[j]).ratio() >= 0.88:
                    is_dup = True
                    break
            if not is_dup:
                keep_indices.append(i)

    deduped = []
    for new_id, old_idx in enumerate(keep_indices, start=1):
        item = questions[old_idx]
        item["id"] = new_id
        deduped.append(item)

    removed = len(questions) - len(deduped)
    data["questions"] = deduped
    quiz_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"before": len(questions), "after": len(deduped), "removed": removed, "backend": backend}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Muestra estado de GPU CUDA y librerías.")
    parser.add_argument("--dedup", type=str, help="Ruta a build/quiz_data.json para deduplicar preguntas.")
    args = parser.parse_args()

    if args.check:
        print(json.dumps(detect_hardware(), indent=2, ensure_ascii=False))
        return

    if args.dedup:
        res = deduplicate_questions(Path(args.dedup))
        print(f"OK DEDUP ({res['backend']}): {res['before']} -> {res['after']} preguntas (eliminadas {res['removed']} duplicadas).")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
