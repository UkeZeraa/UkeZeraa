#!/usr/bin/env python3
"""Gera todos os SVGs do perfil (visual synthwave) a partir dos mesmos tokens.

Uso:  python3 tools/gerar.py
Precisa de: pip install fonttools brotli
"""
import base64
import io
import math
import random
import re
from functools import lru_cache
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"
ICONES = Path(__file__).resolve().parent / "icones"
FONTES = ASSETS / "fonts"

# ---------------------------------------------------------------- tokens
INK = "#0b0518"
CEU_HORIZONTE = "#2a0b46"
PAINEL = "#120a24"
PAINEL_2 = "#180e30"
LINHA = "#2a1d4a"
LINHA_FORTE = "#3b2a66"
TEXTO = "#f1ecff"
SUAVE = "#c2b6e3"
APAGADO = "#9a8cc4"
CIANO = "#00f0ff"
MAGENTA = "#ff2bd6"
VIOLETA = "#8b5cf6"
VIOLETA_TEXTO = "#a78bfa"  # violeta legível para texto (>= 4.5:1 no painel)
VERDE = "#39ff88"
VERMELHO = "#ff4d6d"
AMARELO = "#ffd36b"

# famílias: classe css -> (nome, arquivos por peso, variável?)
FAMILIAS = {
    "o": ("Orbitron", {0: "orbitron-latin.woff2"}, True),  # títulos anos 80
    "r": ("Rajdhani", {500: "rajdhani-500-latin.woff2", 700: "rajdhani-700-latin.woff2"}, False),  # texto
    "m": ("ShareTechMono", {400: "share-tech-mono-400-latin.woff2"}, False),  # terminal, etiquetas
}
PILHA = {"o": "ui-sans-serif,sans-serif", "r": "ui-sans-serif,system-ui,sans-serif", "m": "ui-monospace,monospace"}


# ---------------------------------------------------------------- fontes
def _arquivo(fam, peso):
    _, arqs, var = FAMILIAS[fam]
    if var:
        return arqs[0]
    return arqs[min(arqs, key=lambda w: abs(w - peso))]


@lru_cache(None)
def _instancia(fam, peso):
    _, _, var = FAMILIAS[fam]
    f = TTFont(FONTES / _arquivo(fam, peso))
    return instancer.instantiateVariableFont(f, {"wght": peso}) if var else f


def largura(texto, tam, peso=500, fam="r", track=0):
    f = _instancia(fam, peso)
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    total = sum(hmtx[cmap[ord(c)]][0] if ord(c) in cmap else upm * .55 for c in texto)
    return total * tam / upm + track * tam * max(len(texto) - 1, 0)


def _subset_b64(arquivo, chars):
    f = TTFont(FONTES / arquivo)
    op = Options()
    op.flavor = "woff2"
    op.layout_features = ["kern", "liga", "tnum"]
    op.notdef_outline = True
    s = Subsetter(op)
    s.populate(text=chars + " ")
    s.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def _css_fontes(corpo):
    """Embute só os glifos usados em cada SVG."""
    usados = {}
    for m in re.finditer(r'<text class="(\w)"[^>]*font-weight="(\d+)"[^>]*>(.*?)</text>', corpo, re.S):
        fam, peso = m.group(1), int(m.group(2))
        txt = re.sub(r"<[^>]+>", "", m.group(3)).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
        usados.setdefault((fam, _arquivo(fam, peso)), set()).update(txt)
    css = ""
    for (fam, arq), chars in sorted(usados.items()):
        nome, arqs, var = FAMILIAS[fam]
        peso = "400 900" if var else next(w for w, a in arqs.items() if a == arq)
        css += f"@font-face{{font-family:'{nome}';font-weight:{peso};src:url(data:font/woff2;base64,{_subset_b64(arq, ''.join(chars))}) format('woff2')}}"
    return css


# ---------------------------------------------------------------- ícones
@lru_cache(None)
def _icone_src(nome):
    s = (ICONES / f"{nome}.svg").read_text()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<title>.*?</title>", "", s)
    return "".join(re.findall(r"<(?:path|rect|circle|line|polyline)[^>]*/?>", s))


def icone(nome, x, y, tam, cor, traco=2, brilho=False):
    """lu-* = traço (lucide), si-* = marca preenchida (simple-icons)."""
    esc = tam / 24
    f = ' filter="url(#brilhoP)"' if brilho else ""
    if nome.startswith("lu-"):
        return (f'<g transform="translate({x:.1f} {y:.1f}) scale({esc:.4f})" fill="none" stroke="{cor}" '
                f'stroke-width="{traco}" stroke-linecap="round" stroke-linejoin="round"{f}>{_icone_src(nome)}</g>')
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({esc:.4f})" fill="{cor}"{f}>{_icone_src(nome)}</g>'


def icone_marca(nome, x, y, tam, cor, brilho=False, fundo=INK):
    if nome == "linkedin":
        e = tam / 24
        f = ' filter="url(#brilhoP)"' if brilho else ""
        return (f'<g transform="translate({x} {y}) scale({e:.4f})"{f}><rect x="1" y="1" width="22" height="22" rx="4" fill="{cor}"/>'
                f'<g fill="{fundo}"><rect x="5" y="9.5" width="3" height="9" rx=".6"/><circle cx="6.5" cy="6.3" r="1.8"/>'
                f'<path d="M10.5 9.5h2.9v1.3c.5-.9 1.6-1.6 3-1.6 2.4 0 3.3 1.5 3.3 4v5.3h-3v-4.7c0-1.1-.3-1.9-1.4-1.9s-1.8.8-1.8 1.9v4.7h-3z"/></g></g>')
    if nome == "mail":
        return icone("lu-mail", x, y, tam, cor, brilho=brilho)
    if nome == "vscode":
        return icone("lu-code-xml", x, y, tam, cor, brilho=brilho)
    return icone(f"si-{nome}", x, y, tam, cor, brilho=brilho)


# ---------------------------------------------------------------- peças
def t(x, y, texto, tam, cor=TEXTO, peso=500, fam="r", anc="start", track=0, extra=""):
    ls = f' letter-spacing="{track}em"' if track else ""
    return (f'<text class="{fam}" x="{x:.1f}" y="{y:.1f}" font-size="{tam}" font-weight="{peso}" fill="{cor}" '
            f'text-anchor="{anc}"{ls}{extra}>{escape(texto)}</text>')


DEFS = (
    # sombra macia das janelas
    '<filter id="sombra" x="-20%" y="-20%" width="140%" height="160%">'
    '<feDropShadow dx="0" dy="12" stdDeviation="14" flood-color="#000" flood-opacity=".5"/></filter>'
    # brilho neon (grande e pequeno)
    '<filter id="brilho" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="7" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    '<filter id="brilhoP" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.6" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    '<filter id="halo" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>'
    # bordas em degradê e cromado
    f'<linearGradient id="borda" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{MAGENTA}"/>'
    f'<stop offset=".5" stop-color="{VIOLETA}"/><stop offset="1" stop-color="{CIANO}"/></linearGradient>'
    '<linearGradient id="cromo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/>'
    f'<stop offset=".55" stop-color="#f5d9ff"/><stop offset=".56" stop-color="#ff9ae9"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>'
)


def janela(x, y, w, h, titulo=None, barra=True, cor_borda="url(#borda)"):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{PAINEL}" filter="url(#sombra)"/>'
         f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" rx="15" fill="none" stroke="{cor_borda}" stroke-width="2" opacity=".55" filter="url(#halo)"/>'
         f'<rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" rx="15" fill="none" stroke="{cor_borda}" stroke-width="1.6"/>')
    if barra:
        for i, cor in enumerate(["#ff5f6d", "#ffc23d", VERDE]):
            s += f'<circle cx="{x + 30 + i * 22}" cy="{y + 27}" r="6.5" fill="{cor}"/>'
        if titulo:
            s += t(x + w / 2, y + 33, titulo, 17, APAGADO, 400, "m", anc="middle")
        s += f'<line x1="{x + 2}" y1="{y + 54}" x2="{x + w - 2}" y2="{y + 54}" stroke="{LINHA}"/>'
    return s


def tecla(x, y, rotulo=None, tam=15, minw=30, h=30, cor=SUAVE, ic=None):
    w = max(minw, (largura(rotulo, tam, 400, "m") + 18) if rotulo else minw)
    s = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="7" fill="{PAINEL_2}" stroke="{LINHA_FORTE}"/>'
         f'<rect x="{x + 1:.1f}" y="{y + h - 4:.1f}" width="{w - 2:.1f}" height="3" rx="1.5" fill="{LINHA}"/>')
    if ic:
        s += icone(ic, x + w / 2 - 7, y + h / 2 - 8, 14, cor, 2.4)
    else:
        s += t(x + w / 2, y + h / 2 + tam * .34, rotulo, tam, cor, 400, "m", anc="middle")
    return s, w


def chip(x, y, rotulo, cor=SUAVE, tam=15, h=30, fundo=True):
    w = largura(rotulo, tam, 400, "m", track=.08) + 26
    s = f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{PAINEL if fundo else "none"}"/>'
    s += (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{cor}" fill-opacity=".1" stroke="{cor}" stroke-opacity=".6"/>'
          + t(x + 13, y + h / 2 + tam * .34, rotulo, tam, cor, 400, "m", track=.08))
    return s, w


def tile(x, y, tam, nome, cor):
    r = tam * .26
    return (f'<rect x="{x}" y="{y}" width="{tam}" height="{tam}" rx="{r:.1f}" fill="{cor}" fill-opacity=".14" stroke="{cor}" stroke-opacity=".7"/>'
            + icone(nome, x + tam * .22, y + tam * .22, tam * .56, cor, brilho=True))


def svg(nome, w, h, rotulo, corpo, css_extra=""):
    css = _css_fontes(corpo)
    base = "".join(f".{k}{{font-family:'{v[0]}',{PILHA[k]}}}" for k, v in FAMILIAS.items())
    reduz = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(rotulo)}">'
           f'<title>{escape(rotulo)}</title><style>{css}{base}{css_extra}{reduz}</style>'
           f'<defs>{DEFS}</defs>{corpo}</svg>')
    (ASSETS / nome).write_text(doc)
    print(f"{nome:28s} {len(doc) / 1024:6.1f} KB")


PISCA = ".caret{animation:pisca 1.1s steps(1) infinite}@keyframes pisca{50%{opacity:0}}"

# ---------------------------------------------------------------- serviços (fonte única de texto)
SERVICOS = [
    ("IA & AUTOMAÇÕES", "lu-bot", CIANO,
     ["Atendimento no WhatsApp com IA humanizada,", "agentes e integrações que trabalham 24h por você."],
     ["WHATSAPP IA", "AGENTES", "MCP"]),
    ("SITES & LANDING PAGES", "lu-globe", MAGENTA,
     ["Sites rápidos e bonitos, com animações que prendem o", "olhar e transformam visita em cliente."],
     ["NEXT.JS", "ANIMAÇÕES", "SEO"]),
    ("SISTEMAS & PAINÉIS", "lu-layout-dashboard", VIOLETA,
     ["CRMs, dashboards e painéis sob medida para organizar", "vendas, equipe e operação."],
     ["CRM PIPELINE", "DASHBOARDS", "SUPABASE"]),
    ("CONTEÚDO & CRIADORES", "lu-clapperboard", VERDE,
     ["Ferramentas para publicar e agendar no TikTok,", "Instagram e YouTube, e o canal UkeZaraa de histórias", "animadas."],
     ["TIKTOK", "REELS", "SHORTS"]),
]


def selecao_ciclica(passos_y, dur=10):
    """Keyframes para o destaque que percorre as linhas (passos_y = deslocamento de cada linha)."""
    n = len(passos_y)
    quadros = []
    for i, dy in enumerate(passos_y):
        a, b = i * 100 / n, (i + 1) * 100 / n - 3
        quadros.append(f"{a:.0f}%,{b:.0f}%{{transform:translateY({dy}px)}}")
    return (f".sel{{animation:sel {dur}s cubic-bezier(.16,1,.3,1) infinite}}"
            f"@keyframes sel{{{''.join(quadros)}100%{{transform:translateY(0)}}}}")


# ---------------------------------------------------------------- banner
def banner():
    W, H = 1200, 740
    HZ = 450  # horizonte
    rnd = random.Random(7)
    c = (f'<clipPath id="moldura"><rect width="{W}" height="{H}" rx="24"/></clipPath>'
         f'<linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05010c"/>'
         f'<stop offset=".72" stop-color="#160534"/><stop offset="1" stop-color="{CEU_HORIZONTE}"/></linearGradient>'
         f'<linearGradient id="sol" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{AMARELO}"/>'
         f'<stop offset=".5" stop-color="#ff8a5c"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>'
         f'<linearGradient id="chao" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a0630"/><stop offset="1" stop-color="{INK}"/></linearGradient>'
         f'<linearGradient id="nevoa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CEU_HORIZONTE}"/>'
         f'<stop offset=".35" stop-color="{CEU_HORIZONTE}" stop-opacity="0"/></linearGradient>')
    # máscara de faixas do sol (mais grossas perto do horizonte)
    sx, sy, sr = 925, 330, 150
    faixas = ""
    yy, gap = sy + 10, 3
    while yy < sy + sr:
        faixas += f'<rect x="{sx - sr}" y="{yy:.1f}" width="{sr * 2}" height="{gap:.1f}" fill="#000"/>'
        yy += gap + 11
        gap += 2.2
    c += f'<mask id="faixas"><rect x="{sx - sr}" y="{sy - sr}" width="{sr * 2}" height="{sr * 2}" fill="#fff"/>{faixas}</mask>'
    c += '<g clip-path="url(#moldura)">'
    c += f'<rect width="{W}" height="{HZ}" fill="url(#ceu)"/>'
    # estrelas
    for i in range(70):
        x, y = rnd.uniform(10, W - 10), rnd.uniform(10, HZ - 60)
        r = rnd.choice([.7, .9, 1.1, 1.5])
        cls = f' class="tw" style="animation-delay:{rnd.uniform(0, 3):.1f}s"' if i % 3 == 0 else ""
        c += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{rnd.uniform(.35, .9):.2f}"{cls}/>'
    # sol
    c += f'<circle cx="{sx}" cy="{sy}" r="{sr + 40}" fill="{MAGENTA}" opacity=".35" filter="url(#halo)"/>'
    c += f'<circle class="sol" cx="{sx}" cy="{sy}" r="{sr}" fill="url(#sol)" mask="url(#faixas)"/>'
    # montanhas em wireframe
    picos = [(560, HZ), (640, 392), (700, 420), (790, 330), (860, 400), (930, 362), (1010, 408), (1080, 318), (1150, 384), (1200, 360), (1200, HZ)]
    pts = " ".join(f"{x},{y}" for x, y in picos)
    c += f'<polygon points="{pts}" fill="#12051f"/>'
    for (x1, y1), (x2, y2) in zip(picos[1:-2], picos[2:-1]):
        meio = (x1 + x2) / 2
        c += f'<line x1="{x1}" y1="{y1}" x2="{meio:.0f}" y2="{HZ}" stroke="{MAGENTA}" stroke-opacity=".35"/>'
    c += f'<polyline points="{pts}" fill="none" stroke="{MAGENTA}" stroke-width="2" filter="url(#brilhoP)"/>'
    # chão com grade em perspectiva
    c += f'<rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#chao)"/>'
    vx = W / 2
    for k in range(-16, 17):
        xb = vx + k * 120
        c += f'<line x1="{vx + k * 9:.0f}" y1="{HZ}" x2="{xb:.0f}" y2="{H}" stroke="{MAGENTA}" stroke-opacity=".55" stroke-width="1.4"/>'
    css_linhas = ""
    n = 9
    for i in range(n):
        y0 = HZ + (H - HZ) * (i / n) ** 2
        y1 = HZ + (H - HZ) * ((i + 1) / n) ** 2
        c += f'<line class="gl{i}" x1="0" y1="{y0:.1f}" x2="{W}" y2="{y0:.1f}" stroke="{MAGENTA}" stroke-opacity=".7" stroke-width="1.4"/>'
        css_linhas += f".gl{i}{{animation:gl{i} 1.6s linear infinite}}@keyframes gl{i}{{to{{transform:translateY({y1 - y0:.1f}px)}}}}"
    c += f'<rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#nevoa)"/>'
    c += f'<line x1="0" y1="{HZ}" x2="{W}" y2="{HZ}" stroke="{MAGENTA}" stroke-width="2.5" filter="url(#brilho)"/>'
    c += '</g>'
    # cantos de HUD
    for (x, y, dx, dy) in [(22, 22, 1, 1), (W - 22, 22, -1, 1), (22, H - 22, 1, -1), (W - 22, H - 22, -1, -1)]:
        c += f'<path d="M{x} {y + dy * 30}V{y}H{x + dx * 30}" fill="none" stroke="{CIANO}" stroke-width="2.5" filter="url(#brilhoP)"/>'
    c += t(W - 60, H - 38, "@ASCENDDIGITALOFICIAL", 15, SUAVE, 400, "m", anc="end", track=.22)

    # nome
    X = 64
    c += t(X, 88, "KAIQUE PIRES  //  DEV", 20, MAGENTA, 700, "o", track=.3, extra=' filter="url(#brilhoP)"')
    nome = "UkeZaraa"
    c += f'<g class="g1">{t(X - 4, 182, nome, 84, CIANO, 900, "o", track=.02)}</g>'
    c += f'<g class="g2">{t(X + 4, 182, nome, 84, MAGENTA, 900, "o", track=.02)}</g>'
    c += t(X, 182, nome, 84, "url(#cromo)", 900, "o", track=.02, extra=' filter="url(#brilho)"')

    # janela de comandos sobre a grade
    x, y, w, h = X, 226, 600, 396
    c += janela(x, y, w, h, barra=False)
    c += icone("lu-search", x + 24, y + 22, 24, APAGADO)
    c += t(x + 62, y + 41, "SYS://UKEZARAA.DEV", 22, TEXTO, 400, "m", track=.04)
    cx = x + 62 + largura("SYS://UKEZARAA.DEV", 22, 400, "m", track=.04) + 4
    c += f'<rect class="caret" x="{cx:.1f}" y="{y + 22}" width="12" height="24" rx="1" fill="{CIANO}"/>'
    pw = largura("ONLINE", 15, 400, "m", track=.16) + 42
    px = x + w - 24 - pw
    c += (f'<rect x="{px:.1f}" y="{y + 18}" width="{pw:.1f}" height="32" rx="16" fill="{VERDE}" fill-opacity=".12" stroke="{VERDE}" stroke-opacity=".7"/>'
          f'<circle cx="{px + 17:.1f}" cy="{y + 34}" r="4.5" fill="{VERDE}" filter="url(#brilhoP)"/>'
          + t(px + 29, y + 39.5, "ONLINE", 15, VERDE, 400, "m", track=.16))
    c += f'<line x1="{x + 2}" y1="{y + 68}" x2="{x + w - 2}" y2="{y + 68}" stroke="{LINHA}"/>'
    ly, rh = y + 80, 64
    c += (f'<g class="sel"><rect x="{x + 12}" y="{ly}" width="{w - 24}" height="{rh - 8}" rx="11" fill="{CIANO}" fill-opacity=".1" '
          f'stroke="{CIANO}" stroke-opacity=".8" filter="url(#brilhoP)"/></g>')
    for i, (rot, ic, cor, _, _) in enumerate(SERVICOS):
        ry = ly + i * rh
        c += tile(x + 24, ry + 8, 40, ic, cor)
        c += t(x + 80, ry + 35, rot, 17, TEXTO, 700, "o", track=.06)
        k, _ = tecla(x + w - 24 - 30, ry + 13, str(i + 1))
        c += k
    fy = y + h - 50
    c += f'<line x1="{x + 2}" y1="{fy}" x2="{x + w - 2}" y2="{fy}" stroke="{LINHA}"/>'
    c += t(x + 24, fy + 31, "SÃO PAULO  //  BRASIL", 15, APAGADO, 400, "m", track=.16)
    hx = x + w - 24
    for rot, kind in [("abrir", "txt"), ("Enter", "key"), ("navegar", "txt"), ("lu-arrow-down", "ic"), ("lu-arrow-up", "ic")]:
        if kind == "txt":
            hx -= largura(rot, 15, 400, "m")
            c += t(hx, fy + 30, rot, 15, APAGADO, 400, "m")
            hx -= 10
        else:
            kw = 28 if kind == "ic" else largura(rot, 13, 400, "m") + 16
            hx -= kw
            k, _ = tecla(hx, fy + 12, rot if kind == "key" else None, 13, minw=kw, h=26, ic=rot if kind == "ic" else None)
            c += k
            hx -= 6
    css = (PISCA + css_linhas + selecao_ciclica([i * rh for i in range(4)])
           + ".tw{animation:tw 3s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}"
           ".g1,.g2{opacity:0}.g1{animation:g1 5s infinite}.g2{animation:g2 5s infinite}"
           "@keyframes g1{0%,88%,100%{opacity:0;transform:translate(0,0)}89%{opacity:.9;transform:translate(-5px,2px)}91%{opacity:.9;transform:translate(4px,-2px)}93%{opacity:.8;transform:translate(-2px,0)}95%{opacity:0}}"
           "@keyframes g2{0%,88%,100%{opacity:0;transform:translate(0,0)}89%{opacity:.9;transform:translate(5px,-2px)}91%{opacity:.9;transform:translate(-4px,2px)}93%{opacity:.8;transform:translate(3px,1px)}95%{opacity:0}}"
           ".sol{animation:sol 6s ease-in-out infinite}@keyframes sol{50%{opacity:.85}}")
    svg("banner.svg", W, H, "UkeZaraa, Kaique Pires, dev: IA e automações, sites, sistemas e conteúdo", c, css)


# ---------------------------------------------------------------- títulos de seção
SECOES = [
    ("secao-01.svg", "Quem sou"),
    ("secao-02.svg", "O que eu faço"),
    ("secao-03.svg", "Projeto em destaque"),
    ("secao-04.svg", "Stack"),
    ("secao-05.svg", "Atividade"),
    ("secao-06.svg", "Bora conversar"),
]


def secoes():
    for nome, titulo in SECOES:
        W, H = 1200, 108
        txt = titulo.upper()
        tw = largura(txt, 32, 900, "o", track=.04)
        x1, x2 = 36 + tw + 30, W - 52
        # userSpaceOnUse: degradê em linha reta (altura zero) não renderiza com objectBoundingBox
        c = (f'<linearGradient id="trilho" gradientUnits="userSpaceOnUse" x1="{x1:.0f}" y1="0" x2="{x2}" y2="0"><stop offset="0" stop-color="{MAGENTA}"/>'
             f'<stop offset="1" stop-color="{CIANO}" stop-opacity=".6"/></linearGradient>')
        # fundo próprio: o título continua legível no tema claro do GitHub
        c += f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{INK}" stroke="url(#borda)" stroke-opacity=".5"/>'
        c += t(36, 68, txt, 32, TEXTO, 900, "o", track=.04, extra=' filter="url(#brilhoP)"')
        c += f'<line x1="{x1:.1f}" y1="56" x2="{x2}" y2="56" stroke="url(#trilho)" stroke-width="2"/>'
        c += f'<rect class="corre" x="{x1:.1f}" y="53" width="70" height="6" rx="3" fill="{CIANO}" filter="url(#brilhoP)"/>'
        c += f'<rect x="{x2 + 6}" y="50" width="12" height="12" transform="rotate(45 {x2 + 12} 56)" fill="{CIANO}" filter="url(#brilhoP)"/>'
        dist = x2 - x1 - 70
        css = f".corre{{animation:corre 3.2s cubic-bezier(.65,0,.35,1) infinite alternate}}@keyframes corre{{to{{transform:translateX({dist:.0f}px)}}}}"
        svg(nome, W, H, titulo, c, css)


# ---------------------------------------------------------------- terminal
def digitacao(itens, ciclo=20):
    """itens: lista de (classe, inicio%, fim%). Revela da esquerda p/ direita e reinicia no fim do ciclo.
    Sem animação (ou com movimento reduzido) todo o texto fica visível."""
    css = ""
    for cls, a, b in itens:
        css += (f".{cls}{{animation:{cls} {ciclo}s steps(28,end) infinite}}"
                f"@keyframes {cls}{{0%,{a:.1f}%{{clip-path:inset(-20% 100% -20% 0)}}{b:.1f}%,94%{{clip-path:inset(-20% 0 -20% 0)}}"
                f"97%,100%{{clip-path:inset(-20% 100% -20% 0)}}}}")
    return css


def terminal():
    W, H = 1200, 600
    linhas = [
        ("whoami", "Kaique Pires, o Dev UkeZaraa · Ascend Digital"),
        ("cat foco.txt", "IA que atende, sistemas que organizam e sites que vendem."),
        ("ls ./projetos", "ukezaraa-hub/   whatsapp-ia/   crm-pipeline/   site-essencial/"),
        ("echo $STATUS", "Aberto a novos projetos, freelas e parcerias."),
    ]
    c = janela(0, 8, W, H - 70, "kaique@ukezaraa: ~")
    y = 8 + 54
    bh = 100
    pr = "kaique@ukezaraa:~$"
    anim = []
    for i, (cmd, saida) in enumerate(linhas):
        by = y + 12 + i * bh
        if i == 3:
            c += (f'<rect x="12" y="{by - 2}" width="{W - 24}" height="{bh - 10}" rx="10" fill="{VERDE}" fill-opacity=".07" '
                  f'stroke="{VERDE}" stroke-opacity=".45"/>')
        elif i:
            c += f'<line x1="24" y1="{by - 6}" x2="{W - 24}" y2="{by - 6}" stroke="{LINHA}"/>'
        c += t(36, by + 34, pr, 22, MAGENTA, 400, "m")
        ini = i * 15
        c += f'<g class="c{i}">' + t(36 + largura(pr + " ", 22, 400, "m"), by + 34, cmd, 22, TEXTO, 400, "m") + "</g>"
        c += t(36, by + 70, "›", 22, CIANO, 400, "m")
        cor = VERDE if i == 3 else TEXTO
        c += f'<g class="s{i}">' + t(62, by + 70, saida, 22, cor, 400, "m", extra=' filter="url(#brilhoP)"' if i == 3 else "") + "</g>"
        anim += [(f"c{i}", ini + 1, ini + 5), (f"s{i}", ini + 6, ini + 13)]
    fy = y + 12 + 4 * bh + 24
    c += t(36, fy, pr, 22, MAGENTA, 400, "m")
    cx = 36 + largura(pr + " ", 22, 400, "m")
    c += f'<rect class="caret" x="{cx:.1f}" y="{fy - 20}" width="12" height="24" rx="1.5" fill="{CIANO}"/>'
    svg("terminal.svg", W, H, "Terminal: Kaique Pires, o Dev UkeZaraa", c, PISCA + digitacao(anim))


# ---------------------------------------------------------------- serviços
def servicos():
    W = 1200
    rh = [176, 176, 176, 204]
    H = 8 + 24 + sum(rh) + 8 + 70
    c = janela(0, 8, W, H - 70, barra=False)
    # destaque que percorre as linhas (mesmo gesto da janela de comandos)
    c += (f'<g class="sel"><rect x="12" y="20" width="{W - 24}" height="{rh[0] - 8}" rx="12" fill="{CIANO}" fill-opacity=".08" '
          f'stroke="{CIANO}" stroke-opacity=".7" filter="url(#brilhoP)"/></g>')
    y = 24
    for i, (titulo, ic, cor, desc, tags) in enumerate(SERVICOS):
        if i:
            c += f'<line x1="28" y1="{y - 8}" x2="{W - 28}" y2="{y - 8}" stroke="{LINHA}"/>'
        c += tile(28, y + 14, 60, ic, cor)
        c += t(112, y + 44, titulo, 24, TEXTO, 800, "o", track=.04, extra=' filter="url(#brilhoP)"')
        for j, ln in enumerate(desc):
            c += t(112, y + 80 + j * 29, ln, 23, SUAVE, 500)
        tx, ty = 112, y + 80 + len(desc) * 29 - 4
        for tag in tags:
            ch, cw = chip(tx, ty, tag, cor)
            c += ch
            tx += cw + 10
        k, _ = tecla(W - 28 - 30, y + 26, str(i + 1))
        c += k
        y += rh[i]
    passos = [sum(rh[:i]) for i in range(4)]
    svg("servicos.svg", W, H, "O que eu faço: IA e automações, sites e landing pages, sistemas e painéis, conteúdo e criadores", c,
        selecao_ciclica(passos, dur=12))


# ---------------------------------------------------------------- hub
def hub():
    W, H = 1200, 700
    c = janela(0, 8, W, H - 70, "hub / agenda")
    x0, y0 = 44, 62
    c += tile(x0, y0 + 30, 56, "lu-calendar-days", MAGENTA)
    c += t(x0 + 76, y0 + 74, "UKEZARAA HUB", 40, "url(#cromo)", 900, "o", track=.03, extra=' filter="url(#brilho)"')
    desc = ["Estúdio que publica e agenda vídeos no TikTok, Instagram e",
            "YouTube de uma vez, com servidor MCP para a IA agendar posts",
            "por conversa."]
    for j, ln in enumerate(desc):
        c += t(x0, y0 + 130 + j * 30, ln, 22, SUAVE, 500)
    feats = ["Publica em TikTok, Reels e Shorts num clique só",
             "Agenda com calendário arrasta e solta e postagem automática",
             "Carrossel, Stories com modelos e agendamento em lote",
             "Servidor MCP com OAuth: o Claude agenda posts conversando",
             "Mídia no Cloudflare R2 e chaves criptografadas no banco"]
    fy = y0 + 244
    for j, f in enumerate(feats):
        yy = fy + j * 42
        c += f'<rect x="{x0 + 4}" y="{yy - 15}" width="12" height="12" transform="rotate(45 {x0 + 10} {yy - 9})" fill="{CIANO}" filter="url(#brilhoP)"/>'
        c += t(x0 + 30, yy, f, 21, TEXTO, 500)
    tx, ty = x0, fy + 5 * 42 + 4
    for tag in ["NEXT.JS 16", "REACT 19", "SUPABASE", "CLOUDFLARE R2", "VERCEL", "MCP"]:
        ch, cw = chip(tx, ty, tag, CIANO, 13, 28)
        c += ch
        tx += cw + 8

    # calendário
    cx, cy, cw_, ch_ = 690, 78, 482, 520
    c += f'<rect x="{cx}" y="{cy}" width="{cw_}" height="{ch_}" rx="14" fill="{INK}" stroke="{LINHA_FORTE}"/>'
    c += t(cx + 24, cy + 44, "DEZEMBRO", 18, TEXTO, 800, "o", track=.12)
    lx = cx + cw_ - 24
    for rot, cor in [("YT", VERMELHO), ("IG", MAGENTA), ("TT", CIANO)]:
        lw = largura(rot, 14, 400, "m") + 20
        lx -= lw
        c += (f'<rect x="{lx:.1f}" y="{cy + 24}" width="{lw:.1f}" height="26" rx="6" fill="{cor}" fill-opacity=".12" stroke="{cor}"/>'
              + t(lx + lw / 2, cy + 42, rot, 14, cor, 400, "m", anc="middle"))
        lx -= 8
    cel_w, cel_h = (cw_ - 32) / 7, 68
    gx, gy = cx + 16, cy + 70
    for i, d in enumerate("DSTQQSS"):
        c += t(gx + cel_w * i + cel_w / 2, gy + 10, d, 15, APAGADO, 400, "m", anc="middle")
    posts = {1: [CIANO], 3: [MAGENTA, CIANO], 4: [VERMELHO], 6: [CIANO], 8: [MAGENTA], 10: [CIANO, VERMELHO],
             11: [MAGENTA], 13: [CIANO], 15: [CIANO, MAGENTA, VERMELHO], 16: [MAGENTA], 17: [CIANO], 18: [VERMELHO],
             20: [CIANO, MAGENTA], 23: [CIANO], 25: [VERMELHO, CIANO], 27: [MAGENTA], 29: [CIANO], 30: [MAGENTA, VERMELHO]}
    inicio = 2  # 1º de dezembro de 2026 cai numa terça
    pos = {}
    for dia in range(1, 32):
        p = inicio + dia - 1
        col, lin = p % 7, p // 7
        x = gx + col * cel_w
        y = gy + 26 + lin * cel_h
        pos[dia] = (x, y)
        hoje = dia == 15
        c += (f'<rect x="{x + 3:.1f}" y="{y:.1f}" width="{cel_w - 6:.1f}" height="{cel_h - 8}" rx="9" '
              f'fill="{CIANO if hoje else PAINEL}" fill-opacity="{.12 if hoje else 1}" stroke="{CIANO if hoje else LINHA}"/>')
        c += t(x + 12, y + 23, str(dia), 15, TEXTO if hoje else SUAVE, 400, "m")
        for k_, cor in enumerate(posts.get(dia, [])):
            c += f'<rect x="{x + 11 + k_ * 15:.1f}" y="{y + 36}" width="11" height="11" rx="3" fill="{cor}"/>'
    # post sendo arrastado do dia 22 para o dia 24
    (ax, ay), (bx, _) = pos[22], pos[24]
    dx = bx - ax
    c += (f'<g class="arrasta"><rect x="{ax + 9:.1f}" y="{ay + 30}" width="{cel_w - 18:.1f}" height="18" rx="5" fill="{MAGENTA}" filter="url(#brilhoP)"/>'
          + icone("lu-mouse-pointer-2", ax + cel_w - 22, ay + 38, 22, "#ffffff", 2) + '</g>')
    by = cy + ch_ - 40
    c += f'<line x1="{cx}" y1="{by - 18}" x2="{cx + cw_}" y2="{by - 18}" stroke="{LINHA}"/>'
    c += f'<circle cx="{cx + 30}" cy="{by + 6}" r="5" fill="{VERDE}" filter="url(#brilhoP)"/>'
    c += t(cx + 46, by + 12, "publicação automática a cada 5 min", 16, SUAVE, 400, "m")
    css = (f".arrasta{{animation:arrasta 6s cubic-bezier(.65,0,.35,1) infinite}}"
           f"@keyframes arrasta{{0%,15%{{transform:translate(0,0);opacity:0}}20%{{opacity:1;transform:translate(0,-6px)}}"
           f"55%,85%{{opacity:1;transform:translate({dx:.0f}px,-6px)}}90%{{opacity:1;transform:translate({dx:.0f}px,0)}}100%{{opacity:0;transform:translate({dx:.0f}px,0)}}}}")
    svg("ukezaraa-hub.svg", W, H, "UkeZaraa Hub: estúdio de publicação e agendamento para TikTok, Instagram e YouTube com servidor MCP", c, css)


# ---------------------------------------------------------------- stack
STACK = [("nextdotjs", "Next.js", TEXTO), ("react", "React", "#61dafb"), ("javascript", "JavaScript", "#f7df1e"),
         ("nodedotjs", "Node.js", "#5fa04e"), ("html5", "HTML", "#e34f26"), ("css", "CSS", "#8f63d2"),
         ("supabase", "Supabase", "#3ecf8e"), ("postgresql", "Postgres", "#6b9bd1"), ("vercel", "Vercel", TEXTO),
         ("cloudflare", "Cloudflare", "#f38020"), ("git", "Git", "#f05032"), ("github", "GitHub", TEXTO),
         ("vscode", "VS Code", "#3ba0f2")]
CAPAC = [("anthropic", "IA generativa", MAGENTA), ("openid", "MCP + OAuth", CIANO), ("whatsapp", "WhatsApp com IA", VERDE),
         ("tiktok", "TikTok API", CIANO), ("instagram", "Instagram Graph API", MAGENTA), ("youtube", "YouTube Data API", VERMELHO)]


def stack():
    W, cols, gap = 1200, 7, 12
    tw = (W - gap * (cols - 1)) / cols
    th = 128
    c = ""
    for i, (ic, nome, cor) in enumerate(STACK):
        col, lin = i % cols, i // cols
        x, y = col * (tw + gap), 8 + lin * (th + gap)
        c += (f'<rect x="{x + 1:.1f}" y="{y + 1}" width="{tw - 2:.1f}" height="{th - 2}" rx="14" fill="{PAINEL}" stroke="url(#borda)" stroke-opacity=".45"/>')
        c += icone_marca(ic, x + tw / 2 - 20, y + 24, 40, cor, brilho=True, fundo=PAINEL)
        c += t(x + tw / 2, y + 102, nome, 19, SUAVE, 700, anc="middle")
    y = 8 + 2 * (th + gap) + 14
    pw = (W - 2 * gap) / 3
    for i, (ic, nome, cor) in enumerate(CAPAC):
        col, lin = i % 3, i // 3
        x, yy = col * (pw + gap), y + lin * 76
        c += f'<rect x="{x + .5:.1f}" y="{yy + .5}" width="{pw - 1:.1f}" height="63" rx="12" fill="{PAINEL}"/>'
        c += (f'<rect x="{x + .5:.1f}" y="{yy + .5}" width="{pw - 1:.1f}" height="63" rx="12" fill="{cor}" fill-opacity=".08" '
              f'stroke="{cor}" stroke-opacity=".6"/>')
        c += icone_marca(ic, x + 22, yy + 20, 24, cor, brilho=True)
        c += t(x + 62, yy + 40, nome, 21, TEXTO, 700)
    H = int(y + 2 * 76 + 4)
    svg("stack.svg", W, H, "Next.js, React, JavaScript, Node.js, HTML, CSS, Supabase, Postgres, Vercel, Cloudflare, Git, GitHub, VS Code; IA generativa, MCP + OAuth, WhatsApp com IA, TikTok API, Instagram Graph API, YouTube Data API", c)


# ---------------------------------------------------------------- rodapé
def onda(amp, comp, fase, y, W):
    pts = [f"{x},{y + amp * math.sin(2 * math.pi * x / comp + fase):.1f}" for x in range(0, 2 * W + comp, 8)]
    return "M" + " L".join(pts)


def rodape():
    W, H = 1200, 380
    c = (f'<radialGradient id="aura" cx="50%" cy="100%" r="65%"><stop offset="0" stop-color="{MAGENTA}" stop-opacity=".28"/>'
         f'<stop offset="1" stop-color="{MAGENTA}" stop-opacity="0"/></radialGradient>'
         f'<clipPath id="caixa"><rect x="1" y="9" width="{W - 2}" height="{H - 18}" rx="20"/></clipPath>')
    c += f'<rect x="1" y="9" width="{W - 2}" height="{H - 18}" rx="20" fill="{INK}"/>'
    c += f'<rect x="1" y="9" width="{W - 2}" height="{H - 18}" rx="20" fill="url(#aura)"/>'
    c += '<g clip-path="url(#caixa)">'
    for i, (cor, amp, comp, fase) in enumerate([(MAGENTA, 18, 300, 0), (CIANO, 14, 240, 1.4), (VIOLETA, 22, 360, 2.6)]):
        c += (f'<path class="o{i}" d="{onda(amp, comp, fase, H - 72, W)}" fill="none" stroke="{cor}" stroke-width="2.5" '
              f'stroke-opacity=".85" filter="url(#brilhoP)"/>')
    c += '</g>'
    c += f'<rect x="1" y="9" width="{W - 2}" height="{H - 18}" rx="20" fill="none" stroke="url(#borda)" stroke-opacity=".6"/>'
    c += t(W / 2, 112, "TEM UMA IDEIA?", 50, TEXTO, 900, "o", anc="middle", track=.03, extra=' filter="url(#brilhoP)"')
    c += t(W / 2, 180, "BORA TIRAR DO PAPEL.", 50, MAGENTA, 900, "o", anc="middle", track=.03, extra=' filter="url(#brilho)"')
    c += t(W / 2, 232, "UKEZARAA  //  KAIQUE PIRES  //  ASCEND DIGITAL", 17, SUAVE, 400, "m", anc="middle", track=.3)
    css = "".join(f".o{i}{{animation:o{i} {d}s linear infinite}}@keyframes o{i}{{to{{transform:translateX(-{cmp}px)}}}}"
                  for i, (d, cmp) in enumerate([(7, 300), (5.5, 240), (9, 360)]))
    svg("rodape.svg", W, H, "Tem uma ideia? Bora tirar do papel.", c, css)


# ---------------------------------------------------------------- botões
def botao(nome, rotulo, valor, marca, cor, primario=False):
    W, H = 600, 132
    c = ""
    if primario:
        c += f'<rect x="10" y="10" width="{W - 20}" height="{H - 24}" rx="22" fill="{cor}" opacity=".6" filter="url(#halo)"/>'
        c += f'<rect x="8" y="8" width="{W - 16}" height="{H - 20}" rx="22" fill="{cor}"/>'
    else:
        c += f'<rect x="8" y="8" width="{W - 16}" height="{H - 20}" rx="22" fill="{PAINEL}"/>'
        c += f'<rect x="9" y="9" width="{W - 18}" height="{H - 22}" rx="21" fill="none" stroke="{cor}" stroke-width="2" opacity=".55" filter="url(#halo)"/>'
        c += f'<rect x="9" y="9" width="{W - 18}" height="{H - 22}" rx="21" fill="none" stroke="{cor}" stroke-width="1.8"/>'
    tinta = INK if primario else TEXTO
    c += icone_marca(marca, 42, H / 2 - 4 - 20, 40, INK if primario else cor, brilho=not primario, fundo=cor if primario else PAINEL)
    if valor:
        c += t(104, 56, rotulo, 22, INK if primario else SUAVE, 500)
        c += t(104, 92, valor, 31, tinta, 700)
    else:
        c += t(104, H / 2 + 7, rotulo, 32, tinta, 700)
    c += icone("lu-arrow-up-right", W - 80, H / 2 - 4 - 16, 32, INK if primario else cor, 2.4)
    svg(nome, W, H, f"{rotulo} {valor}".strip(), c)


def botoes():
    botao("botao-whatsapp.svg", "WhatsApp", "(11) 96956-7522", "whatsapp", VERDE)
    botao("botao-email.svg", "E-mail", "kaique_09@live.com", "mail", VIOLETA)
    botao("botao-linkedin.svg", "LinkedIn", "Kaique Pires", "linkedin", CIANO)
    botao("botao-instagram.svg", "Instagram", "@ascenddigitaloficial", "instagram", MAGENTA)
    botao("cta-whatsapp.svg", "Chamar no WhatsApp", "", "whatsapp", VERDE, primario=True)
    botao("cta-email.svg", "Mandar e-mail", "", "mail", MAGENTA)
    botao("cta-linkedin.svg", "Conectar no LinkedIn", "", "linkedin", CIANO)
    botao("cta-codigo.svg", "Ver o código", "", "github", CIANO)
    botao("cta-site.svg", "Abrir o site", "", "vercel", MAGENTA)


if __name__ == "__main__":
    banner()
    secoes()
    terminal()
    servicos()
    hub()
    stack()
    rodape()
    botoes()
