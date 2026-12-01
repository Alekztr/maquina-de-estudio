#!/usr/bin/env python3
"""
Extrae texto citado por página/diapositiva desde input/ (PDF, PPTX, DOCX, MD, TXT)
y recorta diagramas/figuras en build/assets/*.png filtrando logos repetitivos.
Si hay GPU NVIDIA + RapidOCR/Docling instalados, ejecuta OCR en GPU sobre cada diagrama
recortado para que Claude lea el texto interno del diagrama sin gastar tokens de imagen.
"""
import hashlib
import io
import json
import re
import shutil
from collections import Counter
from pathlib import Path
from gpu_pipeline import detect_hardware, ocr_image_gpu

ROOT = Path(__file__).resolve().parent.parent
INPUT_DIR = ROOT / "input"
BUILD_DIR = ROOT / "build"
ASSETS_DIR = BUILD_DIR / "assets"

MIN_IMG_WIDTH = 110
MIN_IMG_HEIGHT = 110
MAX_ASPECT_RATIO = 6.0


def slugify(name: str) -> str:
    stem = Path(name).stem
    clean = re.sub(r"[^a-zA-Z0-9_-]+", "_", stem).strip("_").lower()
    return clean or "doc"


def is_valid_dimensions(w: int, h: int) -> bool:
    if w < MIN_IMG_WIDTH or h < MIN_IMG_HEIGHT:
        return False
    ratio = max(w / max(h, 1), h / max(w, 1))
    return ratio <= MAX_ASPECT_RATIO


def register_diagram(rel_path: str, asset_file: Path, source: str, w: int, h: int, kind: str, corpus_lines: list, manifest_assets: list):
    ocr_text = ocr_image_gpu(asset_file)
    if ocr_text:
        corpus_lines.append(f"\n[DIAGRAMA DISPONIBLE: {rel_path} | TEXTO_OCR_DIAGRAMA: {ocr_text}]")
    else:
        corpus_lines.append(f"\n[DIAGRAMA DISPONIBLE: {rel_path}]")

    manifest_assets.append({
        "asset": rel_path,
        "source": source,
        "width": w,
        "height": h,
        "type": kind,
        "ocr_preview": ocr_text[:240] if ocr_text else ""
    })


def extract_pdf(pdf_path: Path, corpus_lines: list, manifest_assets: list):
    import fitz  # PyMuPDF

    doc = fitz.open(pdf_path)
    slug = slugify(pdf_path.name)
    total_pages = len(doc)

    xref_hash = {}
    hash_counts = Counter()
    for page in doc:
        seen_on_page = set()
        for img_info in page.get_images(full=True):
            xref = img_info[0]
            if xref not in xref_hash:
                try:
                    base_img = doc.extract_image(xref)
                    digest = hashlib.sha256(base_img["image"]).hexdigest()
                    xref_hash[xref] = (digest, base_img)
                except Exception:
                    xref_hash[xref] = None
            entry = xref_hash.get(xref)
            if entry and entry[0] not in seen_on_page:
                hash_counts[entry[0]] += 1
                seen_on_page.add(entry[0])

    repeat_threshold = max(3, int(total_pages * 0.25) + 1) if total_pages >= 4 else 3

    for page_idx, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        corpus_lines.append(f"\n---\n### [FUENTE: {pdf_path.name} | PÁG: {page_idx}]\n")
        corpus_lines.append(text if text else "_(Página sin texto seleccionable)_")

        fig_counter = 0
        saved_hashes_page = set()

        for img_info in page.get_images(full=True):
            xref = img_info[0]
            entry = xref_hash.get(xref)
            if not entry:
                continue
            digest, base_img = entry
            if hash_counts[digest] >= repeat_threshold or digest in saved_hashes_page:
                continue
            w, h = base_img.get("width", 0), base_img.get("height", 0)
            if not is_valid_dimensions(w, h):
                continue

            fig_counter += 1
            saved_hashes_page.add(digest)
            asset_name = f"{slug}_p{page_idx}_fig{fig_counter}.png"
            asset_path = ASSETS_DIR / asset_name

            pix = fitz.Pixmap(doc, xref)
            if pix.n - pix.alpha >= 4:
                pix = fitz.Pixmap(fitz.csRGB, pix)
            pix.save(asset_path)

            register_diagram(f"assets/{asset_name}", asset_path, f"{pdf_path.name}#p{page_idx}", w, h, "raster", corpus_lines, manifest_assets)

        if fig_counter == 0:
            drawings = page.get_drawings()
            if len(drawings) >= 12:
                rect = fitz.Rect()
                page_area = page.rect.width * page.rect.height
                valid_rects = 0
                for d in drawings:
                    r = d["rect"]
                    if (r.width * r.height) < page_area * 0.85 and (r.width > 5 or r.height > 5):
                        rect |= r
                        valid_rects += 1
                if valid_rects >= 8 and is_valid_dimensions(int(rect.width), int(rect.height)):
                    rect.x0 = max(0, rect.x0 - 8)
                    rect.y0 = max(0, rect.y0 - 8)
                    rect.x1 = min(page.rect.width, rect.x1 + 8)
                    rect.y1 = min(page.rect.height, rect.y1 + 8)
                    pix = page.get_pixmap(clip=rect, dpi=180)
                    asset_name = f"{slug}_p{page_idx}_vec1.png"
                    asset_path = ASSETS_DIR / asset_name
                    pix.save(asset_path)
                    register_diagram(f"assets/{asset_name}", asset_path, f"{pdf_path.name}#p{page_idx}", pix.width, pix.height, "vector_crop", corpus_lines, manifest_assets)


def extract_pptx(pptx_path: Path, corpus_lines: list, manifest_assets: list):
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    from PIL import Image

    prs = Presentation(pptx_path)
    slug = slugify(pptx_path.name)
    total_slides = len(prs.slides)

    hash_counts = Counter()
    for slide in prs.slides:
        seen = set()
        for shape in slide.shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                digest = hashlib.sha256(shape.image.blob).hexdigest()
                if digest not in seen:
                    hash_counts[digest] += 1
                    seen.add(digest)

    repeat_threshold = max(3, int(total_slides * 0.25) + 1) if total_slides >= 4 else 3

    for slide_idx, slide in enumerate(prs.slides, start=1):
        texts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                t = shape.text_frame.text.strip()
                if t:
                    texts.append(t)
            if shape.has_table:
                rows = []
                for row in shape.table.rows:
                    rows.append(" | ".join(c.text.strip().replace("\n", " ") for c in row.cells))
                texts.append("\n".join(rows))

        corpus_lines.append(f"\n---\n### [FUENTE: {pptx_path.name} | DIAPOSITIVA: {slide_idx}]\n")
        corpus_lines.append("\n".join(texts) if texts else "_(Diapositiva sin texto)_")

        fig_counter = 0
        for shape in slide.shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                blob = shape.image.blob
                digest = hashlib.sha256(blob).hexdigest()
                if hash_counts[digest] >= repeat_threshold:
                    continue
                img = Image.open(io.BytesIO(blob))
                w, h = img.size
                if not is_valid_dimensions(w, h):
                    continue
                fig_counter += 1
                asset_name = f"{slug}_s{slide_idx}_fig{fig_counter}.png"
                asset_path = ASSETS_DIR / asset_name
                img.save(asset_path, format="PNG")
                register_diagram(f"assets/{asset_name}", asset_path, f"{pptx_path.name}#s{slide_idx}", w, h, "pptx_picture", corpus_lines, manifest_assets)


def extract_docx(docx_path: Path, corpus_lines: list):
    from docx import Document

    doc = Document(docx_path)
    corpus_lines.append(f"\n---\n### [FUENTE: {docx_path.name} | SECCIÓN: 1]\n")
    for p in doc.paragraphs:
        if p.text.strip():
            corpus_lines.append(p.text.strip())
    for table in doc.tables:
        corpus_lines.append("")
        for row in table.rows:
            corpus_lines.append(" | ".join(c.text.strip().replace("\n", " ") for c in row.cells))


def main():
    if ASSETS_DIR.exists():
        shutil.rmtree(ASSETS_DIR)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # Ignorar archivos ocultos y la imagen opcional de portada (`portada.*`)
    files = sorted([
        f for f in INPUT_DIR.iterdir()
        if f.is_file() and not f.name.startswith(".") and not f.stem.lower().startswith("portada")
    ])
    if not files:
        print("ERROR: La carpeta input/ está vacía. Agrega PDF, PPTX, DOCX, MD o TXT.")
        raise SystemExit(1)

    hw = detect_hardware()
    corpus_lines = ["# Corpus Extraído de Clases\n"]
    manifest_assets = []
    processed_files = []

    for f in files:
        ext = f.suffix.lower()
        if ext == ".pdf":
            extract_pdf(f, corpus_lines, manifest_assets)
            processed_files.append(f.name)
        elif ext == ".pptx":
            extract_pptx(f, corpus_lines, manifest_assets)
            processed_files.append(f.name)
        elif ext == ".docx":
            extract_docx(f, corpus_lines)
            processed_files.append(f.name)
        elif ext in {".md", ".txt"}:
            corpus_lines.append(f"\n---\n### [FUENTE: {f.name} | PÁG: 1]\n")
            corpus_lines.append(f.read_text(encoding="utf-8", errors="replace"))
            processed_files.append(f.name)

    (BUILD_DIR / "corpus.md").write_text("\n".join(corpus_lines) + "\n", encoding="utf-8")

    manifest = {
        "hardware": hw,
        "processed_files": processed_files,
        "total_assets": len(manifest_assets),
        "assets": manifest_assets,
    }
    (BUILD_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    gpu_tag = f"GPU {hw['gpu_name']}" if hw["cuda_available"] else "Modo CPU"
    print(f"OK [{gpu_tag}]: {len(processed_files)} archivos | {len(manifest_assets)} diagramas válidos en build/assets/.")


if __name__ == "__main__":
    main()
