#!/usr/bin/env python3
"""
Inyecta (o actualiza) la mascota BY Alekz y el botón "Calma" en el catálogo y
en todas las plantillas de templates/ desde una única fuente:
templates/partials/mascota-alekz.html

Es idempotente: reemplaza el bloque entre los marcadores alekz-mascot:start/end
y agrega un script temprano en <head> que aplica el modo calma antes de pintar.
Uso: python scripts/inject_mascot.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTIAL = (ROOT / "templates" / "partials" / "mascota-alekz.html").read_text(encoding="utf-8").strip()
BLOCK_RE = re.compile(r"<!-- alekz-mascot:start -->.*?<!-- alekz-mascot:end -->", re.DOTALL)
EARLY = "<script data-alekz-calm>try{var h=document.documentElement,f=localStorage.getItem('studyhub:prefs:font');if(localStorage.getItem('alekz-calm')==='1')h.classList.add('calm','still');if(f&&f!=='original')h.dataset.type=f}catch(e){}</script>"
EARLY_RE = re.compile(r"<script data-alekz-calm>.*?</script>")
TARGETS = [ROOT / "index.html"] + sorted((ROOT / "templates").glob("0*.html"))


def main() -> None:
    for path in TARGETS:
        html = path.read_text(encoding="utf-8")
        if BLOCK_RE.search(html):
            html = BLOCK_RE.sub(lambda _m: PARTIAL, html, count=1)
        else:
            html = html.replace("</body>", PARTIAL + "\n</body>", 1)
        if EARLY_RE.search(html):
            html = EARLY_RE.sub(lambda _m: EARLY, html, count=1)
        else:
            html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + EARLY, 1)
        path.write_text(html, encoding="utf-8")
        print(f"OK mascota: {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
