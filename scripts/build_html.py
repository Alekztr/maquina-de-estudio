#!/usr/bin/env python3
"""
Compila output/estudio.html en 0 tokens combinando:
  - templates/estudio_base.html
  - build/quiz_data.json
  - Imágenes de build/assets/ incrustadas en Base64
  - Imagen opcional de portada (--cover o input/portada.*)
  - Paleta de colores (--theme: auto, tecnico, esmeralda, oscuro, editorial o #HEX)
  - Barra de GitHub Star apuntando a https://github.com/Alekztr/maquina-de-estudio
"""
import argparse
import base64
import json
import mimetypes
import re
import sys
from pathlib import Path
from repo_meta import get_repo_metadata

ROOT = Path(__file__).resolve().parent.parent
BUILD_DIR = ROOT / "build"
INPUT_DIR = ROOT / "input"
OUTPUT_DIR = ROOT / "output"
TEMPLATE_PATH = ROOT / "templates" / "estudio_base.html"

THEMES = {
    "tecnico": {
        "bg": "#f1f5f9", "surface": "#ffffff", "surface_alt": "#f8fafc",
        "text": "#0f172a", "muted": "#475569", "border": "#cbd5e1", "accent": "#2563eb"
    },
    "esmeralda": {
        "bg": "#f0fdf4", "surface": "#ffffff", "surface_alt": "#f7fee7",
        "text": "#052e16", "muted": "#3f6212", "border": "#bbf7d0", "accent": "#059669"
    },
    "oscuro": {
        "bg": "#0b1120", "surface": "#111827", "surface_alt": "#1e293b",
        "text": "#f1f5f9", "muted": "#94a3b8", "border": "#334155", "accent": "#38bdf8"
    },
    "editorial": {
        "bg": "#fafaf9", "surface": "#ffffff", "surface_alt": "#f5f5f4",
        "text": "#1c1917", "muted": "#57534e", "border": "#d6d3d1", "accent": "#b45309"
    }
}


def file_to_data_uri(path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(path))
    mime = mime or "image/png"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def resolve_theme(theme_arg: str) -> dict:
    key = (theme_arg or "auto").strip().lower()
    if key in THEMES:
        return THEMES[key]
    if key.startswith("#") and len(key) in {4, 7}:
        t = THEMES["tecnico"].copy()
        t["accent"] = key
        return t
    return THEMES["tecnico"]


def resolve_cover(cover_arg: str) -> str:
    if cover_arg and cover_arg.lower() not in {"none", "no", "sin"}:
        p = Path(cover_arg)
        if not p.is_absolute():
            p = ROOT / cover_arg
        if p.exists() and p.is_file():
            return f'<img class="hero-cover" src="{file_to_data_uri(p)}" alt="Portada de la asignatura" />'

    # Detección automática si el usuario dejó input/portada.*
    for f in INPUT_DIR.iterdir():
        if f.is_file() and f.stem.lower().startswith("portada") and f.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            return f'<img class="hero-cover" src="{file_to_data_uri(f)}" alt="Portada de la asignatura" />'
    return ""


PRO_TEMPLATE_PATH = ROOT / "templates" / "01-simulador-evaluacion-pro.html"
PAYLOAD_RE = re.compile(r'(<script id="quiz-payload" type="application/json">)(.*?)(</script>)', re.DOTALL)


def build_pro(data: dict, out_path: Path, theme_arg: str, embedded_count: int) -> None:
    """Inyecta quiz_data.json en la plantilla pro (01) reemplazando su payload de muestra."""
    html = PRO_TEMPLATE_PATH.read_text(encoding="utf-8")
    safe_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html, n = PAYLOAD_RE.subn(lambda m: m.group(1) + safe_json + m.group(3), html, count=1)
    if n != 1:
        print("ERROR: la plantilla pro no contiene <script id=\"quiz-payload\">.")
        sys.exit(1)
    key = (theme_arg or "auto").strip().lower()
    if key in {"oscuro", "dark"}:
        html = html.replace('<html lang="es">', '<html lang="es" data-theme="dark">', 1)
    elif key in {"tecnico", "editorial", "esmeralda", "light", "claro"}:
        html = html.replace('<html lang="es">', '<html lang="es" data-theme="light">', 1)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    print(
        f"OK: {out_path} generado (plantilla pro) | {len(data.get('questions', []))} preguntas | "
        f"{embedded_count} diagramas Base64"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quiz", default=str(BUILD_DIR / "quiz_data.json"))
    parser.add_argument("--out", default=str(OUTPUT_DIR / "estudio.html"))
    parser.add_argument("--theme", default="auto")
    parser.add_argument("--cover", default="none")
    parser.add_argument(
        "--template",
        default="pro",
        choices=["pro", "clasico"],
        help="pro = templates/01-simulador-evaluacion-pro.html (estándar 2026); clasico = templates/estudio_base.html",
    )
    args = parser.parse_args()

    quiz_path = Path(args.quiz)
    if not quiz_path.exists():
        print(f"ERROR: No existe {quiz_path}")
        sys.exit(1)

    data = json.loads(quiz_path.read_text(encoding="utf-8"))

    # Convertir assets de preguntas y bloques resumen a Data URIs Base64
    embedded_count = 0
    for item in data.get("questions", []) + data.get("summary_blocks", []):
        asset_rel = item.get("asset")
        if asset_rel and not str(asset_rel).startswith("data:"):
            asset_file = BUILD_DIR / asset_rel
            if asset_file.exists():
                item["asset"] = file_to_data_uri(asset_file)
                embedded_count += 1

    if args.template == "pro":
        build_pro(data, Path(args.out), args.theme, embedded_count)
        return

    meta = get_repo_metadata()
    theme = resolve_theme(args.theme)
    cover_tag = resolve_cover(args.cover)
    shield_url = f"https://img.shields.io/github/stars/{meta['owner']}/{meta['repo_name']}?style=social"

    # Evitar ruptura si el JSON contiene </script>
    safe_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

    html = TEMPLATE_PATH.read_text(encoding="utf-8")
    replacements = {
        "__PAGE_TITLE__": data.get("title", "Máquina de Estudio"),
        "__PROJECT_NAME__": meta["project_name"],
        "__REPO_URL__": meta["repo_url"],
        "__SHIELD_URL__": shield_url,
        "__COVER_IMG_TAG__": cover_tag,
        "__VAR_BG__": theme["bg"],
        "__VAR_SURFACE__": theme["surface"],
        "__VAR_SURFACE_ALT__": theme["surface_alt"],
        "__VAR_TEXT__": theme["text"],
        "__VAR_MUTED__": theme["muted"],
        "__VAR_BORDER__": theme["border"],
        "__VAR_ACCENT__": theme["accent"],
        "__QUIZ_JSON__": safe_json,
    }
    for k, v in replacements.items():
        html = html.replace(k, v)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    print(
        f"OK: {out_path} generado | {len(data.get('questions', []))} preguntas | "
        f"{embedded_count} diagramas Base64 | Repo Star: {meta['repo_url']}"
    )


if __name__ == "__main__":
    main()
