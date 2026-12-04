#!/usr/bin/env python3
"""Compila el Atlas (plantilla 03) desde build/atlas_data.json y exige que no se pierda contenido.

Falla (exit 1) si: una página del corpus no está citada ni justificada en "skip"; los bloques que
citan una página no recogen sus palabras (--min, 85 %) o alguno de sus números; un capítulo no tiene
diagrama o autoevaluación; o una cita apunta a una página que no existe.
Uso: python scripts/build_atlas.py --out output/<ramo>-<evaluacion>-atlas.html [--check]
"""
import argparse
import base64
import json
import mimetypes
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
TEMPLATE = ROOT / "templates" / "03-atlas-estudio-documentacion.html"
PAYLOAD = re.compile(r'(<script id="atlas-payload" type="application/json">)(.*?)(</script>)', re.S)
PAGE = re.compile(r"### \[FUENTE: (.+?) \| (?:PÁG|DIAPOSITIVA): (\d+)\]\n(.*?)(?=\n---\n### |\Z)", re.S)
KINDS = {"hub", "cycle", "flow", "decision", "matrix", "line", "bars", "ladder", "tree"}
BLOCKS = {"p", "h", "list", "table", "compare", "formula", "note", "diagram", "case", "qa", "fig"}
STOP = set("para como este esta estos estas sobre entre desde hasta cada cual cuando donde tiene tienen puede pueden".split())


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def words(s):
    return {w[:6] for w in re.findall(r"[a-z]{4,}", norm(s)) if w not in STOP}


def numbers(s):
    return {n.replace(".", "") for n in re.findall(r"\d+(?:[.,]\d+)*", s)}


def texts(o):
    """Todo el texto visible de un bloque."""
    if isinstance(o, str):
        yield o
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        yield str(o)
    elif isinstance(o, list):
        for x in o:
            yield from texts(x)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in {"t", "s", "kind", "src"}:
                yield from texts(v)


def cites(s):
    """'C6#p3-5, G#p2' -> {('C6', 3), ...}"""
    out = set()
    for part in filter(None, (x.strip() for x in (s or "").split(","))):
        m = re.fullmatch(r"(\w+)#[ps](\d+)(?:-(\d+))?", part)
        if not m:
            sys.exit(f"ERROR: cita inválida {part!r}")
        out |= {(m[1], n) for n in range(int(m[2]), int(m[3] or m[2]) + 1)}
    return out


def read_pages(corpus, sources, boiler):
    key = {v["file"]: k for k, v in sources.items()}
    pages = {}
    for f, n, body in PAGE.findall(corpus):
        if f not in key:
            sys.exit(f"ERROR: falta declarar la fuente {f!r} en 'sources'")
        body = re.sub(r"\[DIAGRAMA DISPONIBLE:.*?\]|https?://\S+|www\.\S+|\\[a-z]+", " ", body)
        # la numeración de títulos y listas ("3. TCO", "Tema 4") no es contenido
        body = re.sub(r"Tema\s\d+", "Tema", body)
        body = re.sub(r"(?m)^\s*\d{1,2}\. (?=\D)", "", body)
        pages[(key[f], int(n))] = "\n".join(
            line for line in body.splitlines()
            if norm(line.strip()) not in boiler and not re.fullmatch(r"\s*\d+\s*|Page \d+ of \d+\s*", line)
        )
    return pages


def audit(data, pages, minimum):
    errors, by_page = [], {}
    for c in data["chapters"]:
        if not any(b["t"] == "diagram" for b in c["blocks"]):
            errors.append(f"{c['id']}: capítulo sin diagrama")
        if not c.get("check") and not any(b["t"] in {"case", "qa"} for b in c["blocks"]):
            errors.append(f"{c['id']}: capítulo sin autoevaluación")
        extra = [{"t": "qa", "q": q[0], "a": q[1], "s": q[2]} for q in c.get("check", [])]
        for b in c["blocks"] + extra:
            if b["t"] not in BLOCKS or (b["t"] == "diagram" and b["kind"] not in KINDS):
                errors.append(f"{c['id']}: bloque desconocido {b['t']}/{b.get('kind')}")
            if b["t"] == "fig" and not (BUILD / b["src"]).exists():
                errors.append(f"{c['id']}: no existe {b['src']}")
            if b["t"] != "h" and not b.get("s"):
                errors.append(f"{c['id']}: bloque '{b['t']}' sin cita")
            for pg in cites(b.get("s")):
                if pg not in pages:
                    errors.append(f"{c['id']}: cita inexistente {pg}")
                by_page.setdefault(pg, []).append((c["t"], " ".join(texts(b))))
    for name, s in [(x["t"], x["s"]) for x in data["nodes"]] + [(x[0], x[2]) for x in data["cards"]]:
        for pg in cites(s) - set(pages):
            errors.append(f"{name}: cita inexistente {pg}")
    skip, cover = data.get("skip", {}), []
    for pg, body in pages.items():
        name = f"{pg[0]}#p{pg[1]}"
        if name in skip:
            cover.append([name, None, skip[name]])
            continue
        if pg not in by_page:
            errors.append(f"{name}: página sin cubrir")
            continue
        blob = " ".join(x[1] for x in by_page[pg])
        need = words(body)
        miss = need - words(blob)
        pct = 100 * (1 - len(miss) / max(1, len(need)))
        nums = numbers(body) - numbers(blob)
        cover.append([name, int(pct), " · ".join(sorted({x[0] for x in by_page[pg]}))])
        if pct < minimum:
            errors.append(f"{name}: {pct:.0f} % de cobertura; falta: {', '.join(sorted(miss))}")
        if nums:
            errors.append(f"{name}: números ausentes: {', '.join(sorted(nums))}")
    return errors, cover


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(BUILD / "atlas_data.json"))
    ap.add_argument("--corpus", default=str(BUILD / "corpus.md"))
    ap.add_argument("--out", default="")
    ap.add_argument("--min", type=float, default=85)
    ap.add_argument("--check", action="store_true", help="solo audita la cobertura")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    data = json.loads(Path(a.data).read_text(encoding="utf-8"))
    boiler = {norm(x) for x in data.get("boilerplate", [])}
    pages = read_pages(Path(a.corpus).read_text(encoding="utf-8"), data["sources"], boiler)
    errors, cover = audit(data, pages, a.min)
    for e in errors:
        print("FALLO", e)
    done = [c[1] for c in cover if c[1] is not None]
    dg = sum(b["t"] == "diagram" for c in data["chapters"] for b in c["blocks"])
    print(f"Cobertura: {len(done)} páginas, mínimo {min(done or [0])} %, promedio {sum(done) / max(1, len(done)):.0f} % | "
          f"{len(data.get('skip', {}))} omitidas con motivo | {dg} diagramas | {len(data['chapters'])} capítulos")
    if errors or not pages:
        sys.exit(1)
    if a.check:
        return
    if not a.out:
        sys.exit("ERROR: indica --out")
    for c in data["chapters"]:
        for b in c["blocks"]:
            if b["t"] == "fig":
                p = BUILD / b["src"]
                b["src"] = f"data:{mimetypes.guess_type(p.name)[0]};base64," + base64.b64encode(p.read_bytes()).decode()
    data["coverage"] = cover
    html = TEMPLATE.read_text(encoding="utf-8")
    safe = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html, n = PAYLOAD.subn(lambda m: m[1] + safe + m[3], html, count=1)
    if n != 1:
        sys.exit("ERROR: la plantilla 03 no contiene atlas-payload")
    html = re.sub(r"<title>.*?</title>", lambda m: f"<title>Atlas de Estudio · {data['subject']} — BY Alekz</title>", html, count=1)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(html, encoding="utf-8")
    print("OK:", a.out)


if __name__ == "__main__":
    main()
