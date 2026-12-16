#!/usr/bin/env python3
"""Monta site/index.html a partir de tools/site-modelo.html + sprite de ícones (tools/icones).

Uso:  python3 tools/gerar_site.py
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LINKEDIN = ('<symbol id="linkedin" viewBox="0 0 24 24"><path fill-rule="evenodd" d="M5 1h14a4 4 0 0 1 4 4v14a4 4 0 0 1-4 4H5a4 4 0 0 1-4-4V5a4 4 0 0 1 4-4zm.6 8.5a.6.6 0 0 0-.6.6v7.8a.6.6 0 0 0 .6.6h1.8a.6.6 0 0 0 .6-.6v-7.8a.6.6 0 0 0-.6-.6zM6.5 4.5a1.8 1.8 0 1 0 0 3.6 1.8 1.8 0 0 0 0-3.6zm4 5v9h3v-4.7c0-1.1.7-1.9 1.8-1.9s1.4.8 1.4 1.9v4.7h3v-5.3c0-2.5-.9-4-3.3-4-1.4 0-2.5.7-3 1.6V9.5z"/></symbol>')

modelo = (RAIZ / "tools" / "site-modelo.html").read_text()
usados = set(re.findall(r'#((?:lu|si)-[\w-]+)', modelo)) | set(re.findall(r'ico\("((?:lu|si)-[\w-]+)"', modelo))
usados |= set(re.findall(r'ic:"((?:lu|si)-[\w-]+)"', modelo))
simbolos = []
for nome in sorted(usados):
    f = RAIZ / "tools" / "icones" / f"{nome}.svg"
    if not f.exists():
        raise SystemExit(f"ícone faltando: {nome}")
    s = re.sub(r"<!--.*?-->", "", f.read_text(), flags=re.S)
    s = re.sub(r"<title>.*?</title>", "", s)
    corpo = "".join(re.findall(r"<(?:path|rect|circle|line|polyline|polygon|ellipse)[^>]*/?>", s))
    simbolos.append(f'<symbol id="{nome}" viewBox="0 0 24 24">{corpo}</symbol>')
simbolos.append(LINKEDIN)
sprite = '<svg width="0" height="0" style="position:absolute" aria-hidden="true">' + "".join(simbolos) + "</svg>"
(RAIZ / "site" / "index.html").write_text(modelo.replace("<!--SPRITE-->", sprite))
print("site/index.html ok,", len(simbolos), "ícones")
