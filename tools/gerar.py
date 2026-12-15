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


# ---------------------------------------------------------------- utilidades de layout
def quebra(texto, tam, maxw, peso=500, fam="r"):
    """Quebra um texto em linhas que cabem em maxw (sem mudar as palavras)."""
    linhas, atual = [], ""
    for p in texto.split(" "):
        teste = (atual + " " + p).strip()
        if atual and largura(teste, tam, peso, fam) > maxw:
            linhas.append(atual)
            atual = p
        else:
            atual = teste
    return linhas + ([atual] if atual else [])


def chips_em_linhas(x0, y0, tags, cor, maxw, tam=15, h=30, gap=10):
    """Chips que quebram de linha; devolve (svg, altura usada)."""
    s, x, y = "", x0, y0
    for tag in tags:
        w = largura(tag, tam, 400, "m", track=.08) + 26
        if x > x0 and x + w > x0 + maxw:
            x, y = x0, y + h + gap
        ch, _ = chip(x, y, tag, cor, tam, h)
        s += ch
        x += w + gap
    return s, y - y0 + h


def digita_uma_vez(itens, total=12):
    """itens: (classe, inicio%, fim%). Digita uma vez e o texto completo fica parado no fim.
    Sem animação (ou com movimento reduzido) o texto já aparece inteiro."""
    css = ""
    for cls, a, b in itens:
        css += (f".{cls}{{animation:{cls} {total}s steps(24,end) 1 both}}"
                f"@keyframes {cls}{{0%,{a:.1f}%{{clip-path:inset(-20% 100% -20% 0)}}{b:.1f}%,100%{{clip-path:inset(-20% 0 -20% 0)}}}}")
    return css


def cena(W, H, HZ, sol, picos, estrelas=70, semente=7, clip_rx=24, linhas_chao=9, id_="m", faixa_ini=.07):
    """Cenário synthwave: céu, estrelas, sol listrado, montanhas, horizonte e chão de grade que corre.
    sol = (cx, cy, r) ou None. picos = lista de (x, y) da linha das montanhas (ou [])."""
    rnd = random.Random(semente)
    c = (f'<clipPath id="moldura{id_}"><rect width="{W}" height="{H}" rx="{clip_rx}"/></clipPath>'
         f'<linearGradient id="ceu{id_}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05010c"/>'
         f'<stop offset=".72" stop-color="#160534"/><stop offset="1" stop-color="{CEU_HORIZONTE}"/></linearGradient>'
         f'<linearGradient id="sol{id_}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{AMARELO}"/>'
         f'<stop offset=".5" stop-color="#ff8a5c"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>'
         f'<linearGradient id="chao{id_}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a0630"/><stop offset="1" stop-color="{INK}"/></linearGradient>'
         f'<linearGradient id="nevoa{id_}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CEU_HORIZONTE}"/>'
         f'<stop offset=".35" stop-color="{CEU_HORIZONTE}" stop-opacity="0"/></linearGradient>')
    if sol:
        sx, sy, sr = sol
        faixas, yy, gap = "", sy + sr * faixa_ini, sr * .02
        while yy < sy + sr:
            faixas += f'<rect x="{sx - sr}" y="{yy:.1f}" width="{sr * 2}" height="{gap:.1f}" fill="#000"/>'
            yy += gap + sr * .075
            gap += sr * .015
        c += f'<mask id="faixas{id_}"><rect x="{sx - sr}" y="{sy - sr}" width="{sr * 2}" height="{sr * 2}" fill="#fff"/>{faixas}</mask>'
    c += f'<g clip-path="url(#moldura{id_})">'
    c += f'<rect width="{W}" height="{HZ}" fill="url(#ceu{id_})"/>'
    for i in range(estrelas):
        x, y = rnd.uniform(10, W - 10), rnd.uniform(10, HZ - 50)
        r = rnd.choice([.7, .9, 1.1, 1.5])
        cls = f' class="tw" style="animation-delay:{rnd.uniform(0, 3):.1f}s"' if i % 3 == 0 else ""
        c += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{rnd.uniform(.35, .9):.2f}"{cls}/>'
    if sol:
        c += f'<circle cx="{sx}" cy="{sy}" r="{sr * 1.27:.0f}" fill="{MAGENTA}" opacity=".35" filter="url(#halo)"/>'
        c += f'<g clip-path="url(#ceuclip{id_})"><circle class="sol" cx="{sx}" cy="{sy}" r="{sr}" fill="url(#sol{id_})" mask="url(#faixas{id_})"/></g>'
        c = c.replace(f'<g clip-path="url(#moldura{id_})">', f'<clipPath id="ceuclip{id_}"><rect width="{W}" height="{HZ}"/></clipPath><g clip-path="url(#moldura{id_})">', 1)
    if picos:
        pts = " ".join(f"{x:.0f},{y:.0f}" for x, y in picos)
        c += f'<polygon points="{pts}" fill="#12051f"/>'
        for (x1, y1), (x2, _) in zip(picos[1:-2], picos[2:-1]):
            c += f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{(x1 + x2) / 2:.0f}" y2="{HZ}" stroke="{MAGENTA}" stroke-opacity=".35"/>'
        c += f'<polyline points="{pts}" fill="none" stroke="{MAGENTA}" stroke-width="2" filter="url(#brilhoP)"/>'
    c += f'<rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#chao{id_})"/>'
    vx = W / 2
    passo = W / 10
    for k in range(-16, 17):
        c += f'<line x1="{vx + k * passo * .075:.0f}" y1="{HZ}" x2="{vx + k * passo:.0f}" y2="{H}" stroke="{MAGENTA}" stroke-opacity=".55" stroke-width="1.4"/>'
    css = ""
    for i in range(linhas_chao):
        y0 = HZ + (H - HZ) * (i / linhas_chao) ** 2
        y1 = HZ + (H - HZ) * ((i + 1) / linhas_chao) ** 2
        c += f'<line class="gl{i}" x1="0" y1="{y0:.1f}" x2="{W}" y2="{y0:.1f}" stroke="{MAGENTA}" stroke-opacity=".7" stroke-width="1.4"/>'
        css += f".gl{i}{{animation:gl{i} 1.6s linear infinite}}@keyframes gl{i}{{to{{transform:translateY({y1 - y0:.1f}px)}}}}"
    c += f'<rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#nevoa{id_})"/>'
    c += f'<line x1="0" y1="{HZ}" x2="{W}" y2="{HZ}" stroke="{MAGENTA}" stroke-width="2.5" filter="url(#brilho)"/>'
    c += "</g>"
    css += (".tw{animation:tw 3s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}"
            ".sol{animation:sol 6s ease-in-out infinite}@keyframes sol{50%{opacity:.85}}")
    return c, css


def hud(W, H, m=22):
    s = ""
    for (x, y, dx, dy) in [(m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)]:
        s += f'<path d="M{x} {y + dy * 30}V{y}H{x + dx * 30}" fill="none" stroke="{CIANO}" stroke-width="2.5" filter="url(#brilhoP)"/>'
    return s


GLITCH = (".g1,.g2{opacity:0}.g1{animation:g1 5s infinite}.g2{animation:g2 5s infinite}"
          "@keyframes g1{0%,88%,100%{opacity:0;transform:translate(0,0)}89%{opacity:.9;transform:translate(-5px,2px)}91%{opacity:.9;transform:translate(4px,-2px)}93%{opacity:.8;transform:translate(-2px,0)}95%{opacity:0}}"
          "@keyframes g2{0%,88%,100%{opacity:0;transform:translate(0,0)}89%{opacity:.9;transform:translate(5px,-2px)}91%{opacity:.9;transform:translate(-4px,2px)}93%{opacity:.8;transform:translate(3px,1px)}95%{opacity:0}}")


def marca_nome(x, y, tam, anc="start"):
    nome = "UkeZaraa"
    return (f'<g class="g1">{t(x - 4, y, nome, tam, CIANO, 900, "o", anc=anc, track=.02)}</g>'
            f'<g class="g2">{t(x + 4, y, nome, tam, MAGENTA, 900, "o", anc=anc, track=.02)}</g>'
            + t(x, y, nome, tam, "url(#cromo)", 900, "o", anc=anc, track=.02, extra=' filter="url(#brilho)"'))


def lancador(x, y, w, rh=64, tam_rot=17, tam_busca=22, teclas_rodape=True, ciclo=True, rodape=True):
    """Janela de comandos: busca, ONLINE, 4 serviços com atalhos 1-4 e rodapé."""
    h = 80 + 4 * rh + 8 + (50 if rodape else 0)
    c = janela(x, y, w, h, barra=False)
    c += icone("lu-search", x + 24, y + 22, 24, APAGADO)
    c += t(x + 62, y + 41, "SYS://UKEZARAA.DEV", tam_busca, TEXTO, 400, "m", track=.04)
    cx = x + 62 + largura("SYS://UKEZARAA.DEV", tam_busca, 400, "m", track=.04) + 4
    c += f'<rect class="caret" x="{cx:.1f}" y="{y + 22}" width="12" height="24" rx="1" fill="{CIANO}"/>'
    pw = largura("ONLINE", 15, 400, "m", track=.16) + 42
    px = x + w - 24 - pw
    c += (f'<rect x="{px:.1f}" y="{y + 18}" width="{pw:.1f}" height="32" rx="16" fill="{VERDE}" fill-opacity=".12" stroke="{VERDE}" stroke-opacity=".7"/>'
          f'<circle cx="{px + 17:.1f}" cy="{y + 34}" r="4.5" fill="{VERDE}" filter="url(#brilhoP)"/>'
          + t(px + 29, y + 39.5, "ONLINE", 15, VERDE, 400, "m", track=.16))
    c += f'<line x1="{x + 2}" y1="{y + 68}" x2="{x + w - 2}" y2="{y + 68}" stroke="{LINHA}"/>'
    ly = y + 80
    c += (f'<g class="sel"><rect x="{x + 12}" y="{ly}" width="{w - 24}" height="{rh - 8}" rx="11" fill="{CIANO}" fill-opacity=".1" '
          f'stroke="{CIANO}" stroke-opacity=".8" filter="url(#brilhoP)"/></g>')
    for i, (rot, ic, cor, _, _) in enumerate(SERVICOS):
        ry = ly + i * rh
        ts = rh * .63
        c += tile(x + 24, ry + (rh - 8 - ts) / 2, ts, ic, cor)
        c += t(x + 36 + ts, ry + (rh - 8) / 2 + tam_rot * .36, rot, tam_rot, TEXTO, 700, "o", track=.06)
        k, _ = tecla(x + w - 24 - 30, ry + (rh - 8) / 2 - 15, str(i + 1))
        c += k
    fy = y + h - 50
    if rodape:
        c += f'<line x1="{x + 2}" y1="{fy}" x2="{x + w - 2}" y2="{fy}" stroke="{LINHA}"/>'
        c += t(x + 24, fy + 31, "SÃO PAULO  //  BRASIL", 15, APAGADO, 400, "m", track=.16)
    if rodape and teclas_rodape:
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
    css = PISCA + (selecao_ciclica([i * rh for i in range(4)]) if ciclo else "")
    return c, css, h


# ---------------------------------------------------------------- banner
def banner(estreito=False):
    if not estreito:
        W, H, HZ = 1200, 740, 450
        picos = [(560, HZ), (640, 392), (700, 420), (790, 330), (860, 400), (930, 362), (1010, 408), (1080, 318), (1150, 384), (1200, 360), (1200, HZ)]
        c, css = cena(W, H, HZ, (925, 330, 150), picos)
        X = 64
        c += marca_nome(X, 128, 84)
        c += t(X + 4, 172, "KAIQUE PIRES  //  DEV", 20, MAGENTA, 700, "o", track=.3, extra=' filter="url(#brilhoP)"')
        lc, lcss, _ = lancador(X, 214, 600)
        c += lc
        c += hud(W, H)
        c += t(W - 60, H - 38, "@ASCENDDIGITALOFICIAL", 15, SUAVE, 400, "m", anc="end", track=.22)
        nome = "banner.svg"
    else:
        # versão de celular mais baixa: os contatos do README cabem na primeira tela
        W, HZ, rh = 640, 290, 66
        y_lanc = 312
        h_lanc = 80 + 4 * rh + 8
        H = y_lanc + h_lanc + 66
        picos = [(250, HZ), (300, 256), (350, 276), (420, 206), (480, 262), (540, 226), (600, 258), (640, 240), (640, HZ)]
        c, css = cena(W, H, HZ, (500, 222, 92), picos, estrelas=45)
        X = 40
        c += marca_nome(X, 104, 72)
        c += t(X + 4, 146, "KAIQUE PIRES  //  DEV", 20, MAGENTA, 700, "o", track=.22, extra=' filter="url(#brilhoP)"')
        lc, lcss, _ = lancador(24, y_lanc, W - 48, rh=rh, tam_rot=21, tam_busca=23, rodape=False)
        c += lc
        c += f'<rect x="34" y="{H - 54}" width="{W - 68}" height="36" rx="8" fill="{INK}" fill-opacity=".82"/>'
        c += hud(W, H, 18)
        c += t(46, H - 30, "SÃO PAULO  //  BRASIL", 16, SUAVE, 400, "m", track=.14)
        c += t(W - 46, H - 30, "@ASCENDDIGITALOFICIAL", 16, SUAVE, 400, "m", anc="end", track=.1)
        nome = "banner-estreito.svg"
    svg(nome, W, H, "UkeZaraa, Kaique Pires, dev: IA e automações, sites, sistemas e conteúdo", c, css + lcss + GLITCH)


# ---------------------------------------------------------------- títulos de seção
SECOES = [
    ("secao-01", "Quem sou"),
    ("secao-02", "O que eu faço"),
    ("secao-03", "Projeto em destaque"),
    ("secao-04", "Stack"),
    ("secao-05", "Atividade"),
    ("secao-06", "Bora conversar"),
]


def secoes():
    for base, titulo in SECOES:
        for W, H, tam, sufixo in [(1200, 108, 32, ""), (640, 100, 30, "-estreito")]:
            txt = titulo.upper()
            tw = largura(txt, tam, 900, "o", track=.04)
            if 36 + tw + 30 + 90 > W - 20:  # sem espaço para o trilho: o título vem um pouco menor
                tam = tam * (W - 36 - 30 - 90 - 20) / tw
                tw = largura(txt, tam, 900, "o", track=.04)
            x1, x2 = 36 + tw + 30, W - 52
            c = (f'<linearGradient id="trilho" gradientUnits="userSpaceOnUse" x1="{x1:.0f}" y1="0" x2="{x2}" y2="0"><stop offset="0" stop-color="{MAGENTA}"/>'
                 f'<stop offset="1" stop-color="{CIANO}" stop-opacity=".6"/></linearGradient>')
            # fundo próprio: o título continua legível no tema claro do GitHub
            c += f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{INK}" stroke="url(#borda)" stroke-opacity=".5"/>'
            ym = H / 2
            c += t(36, ym + tam * .36, txt, round(tam, 1), TEXTO, 900, "o", track=.04, extra=' filter="url(#brilhoP)"')
            c += f'<line x1="{x1:.1f}" y1="{ym}" x2="{x2}" y2="{ym}" stroke="url(#trilho)" stroke-width="2"/>'
            corre = min(70, (x2 - x1) * .4)
            c += f'<rect class="corre" x="{x1:.1f}" y="{ym - 3}" width="{corre:.0f}" height="6" rx="3" fill="{CIANO}" filter="url(#brilhoP)"/>'
            c += f'<rect x="{x2 + 6}" y="{ym - 6}" width="12" height="12" transform="rotate(45 {x2 + 12} {ym})" fill="{CIANO}" filter="url(#brilhoP)"/>'
            dist = x2 - x1 - corre
            css = f".corre{{animation:corre 3.2s cubic-bezier(.65,0,.35,1) infinite alternate}}@keyframes corre{{to{{transform:translateX({dist:.0f}px)}}}}"
            svg(f"{base}{sufixo}.svg", W, H, titulo, c, css)


# ---------------------------------------------------------------- terminal
TERMINAL = [
    ("whoami", "Kaique Pires, o Dev UkeZaraa · Ascend Digital"),
    ("cat foco.txt", "IA que atende, sistemas que organizam e sites que vendem."),
    ("ls ./projetos", "ukezaraa-hub/   whatsapp-ia/   crm-pipeline/   site-essencial/"),
    ("echo $STATUS", "Aberto a novos projetos, freelas e parcerias."),
]


def terminal(estreito=False):
    W = 640 if estreito else 1200
    tam = 23 if estreito else 22
    lh = tam * 1.5
    pr = "kaique@ukezaraa:~$"
    blocos, anim = "", []
    y = 8 + 54 + 12
    passo = 100 / (len(TERMINAL) * 2 + 1)
    for i, (cmd, saida) in enumerate(TERMINAL):
        linhas = quebra(saida, tam, W - 110, 400, "m") if estreito else [saida]
        bh = 20 + lh + 8 + lh * len(linhas) + 16
        if i == 3:
            blocos += (f'<rect x="12" y="{y - 4:.1f}" width="{W - 24}" height="{bh:.1f}" rx="10" fill="{VERDE}" fill-opacity=".07" '
                       f'stroke="{VERDE}" stroke-opacity=".45"/>')
        elif i:
            blocos += f'<line x1="24" y1="{y - 8:.1f}" x2="{W - 24}" y2="{y - 8:.1f}" stroke="{LINHA}"/>'
        by = y + 20 + tam * .8
        blocos += t(32, by, pr, tam, MAGENTA, 400, "m")
        blocos += f'<g class="c{i}">' + t(32 + largura(pr + " ", tam, 400, "m"), by, cmd, tam, TEXTO, 400, "m") + "</g>"
        a = (2 * i) * passo
        anim.append((f"c{i}", a, a + passo * .6))
        cor = VERDE if i == 3 else TEXTO
        for j, ln in enumerate(linhas):
            yy = by + lh + 6 + j * lh
            if j == 0:
                blocos += t(32, yy, "›", tam, CIANO, 400, "m")
            classe = f"s{i}_{j}"
            blocos += (f'<g class="{classe}">' + t(58, yy, ln, tam, cor, 400, "m", extra=' filter="url(#brilhoP)"' if i == 3 else "") + "</g>")
            a2 = (2 * i + 1) * passo + j * passo / len(linhas)
            anim.append((classe, a2, a2 + passo / len(linhas) * .85))
        y += bh + 14
    fy = y + 16 + tam * .8
    blocos += t(32, fy, pr, tam, MAGENTA, 400, "m")
    cx = 32 + largura(pr + " ", tam, 400, "m")
    blocos += f'<rect class="caret" x="{cx:.1f}" y="{fy - tam * .85:.1f}" width="12" height="{tam * 1.05:.0f}" rx="1.5" fill="{CIANO}"/>'
    H = int(fy + 40 + 70)
    c = janela(0, 8, W, H - 70, "kaique@ukezaraa: ~") + blocos
    nome = "terminal-estreito.svg" if estreito else "terminal.svg"
    svg(nome, W, H, "Terminal: Kaique Pires, o Dev UkeZaraa", c, PISCA + digita_uma_vez(anim))


# ---------------------------------------------------------------- serviços
def servicos(estreito=False):
    W = 640 if estreito else 1200
    linhas_svg, alturas = "", []
    y = 24
    for i, (titulo, ic, cor, desc, tags) in enumerate(SERVICOS):
        if estreito:
            ts, tam_t, tam_d = 56, 22, 25
            ds = quebra(" ".join(desc), tam_d, W - 64, 500)
            corpo_x, desc_y = 28, y + 14 + ts + 34
        else:
            ts, tam_t, tam_d = 60, 24, 23
            ds = desc
            corpo_x, desc_y = 112, y + 80
        if i:
            linhas_svg += f'<line x1="28" y1="{y - 8}" x2="{W - 28}" y2="{y - 8}" stroke="{LINHA}"/>'
        linhas_svg += tile(28, y + 14, ts, ic, cor)
        tx = 28 + ts + 22 if estreito else 112
        ty = y + 14 + ts / 2 + tam_t * .36 if estreito else y + 44
        linhas_svg += t(tx, ty, titulo, tam_t, TEXTO, 800, "o", track=.04, extra=' filter="url(#brilhoP)"')
        for j, ln in enumerate(ds):
            linhas_svg += t(corpo_x, desc_y + j * tam_d * 1.25, ln, tam_d, SUAVE, 500)
        cy_ = desc_y + (len(ds) - 1) * tam_d * 1.25 + 22
        ch, hch = chips_em_linhas(corpo_x, cy_, tags, cor, W - corpo_x - 28, 16 if estreito else 15, 32 if estreito else 30)
        linhas_svg += ch
        alt = cy_ + hch + 26 - y
        alturas.append(alt)
        y += alt
    H = int(y + 8 + 70)
    c = janela(0, 8, W, H - 70, barra=False)
    if estreito:
        c += (f'<rect x="12" y="20" width="{W - 24}" height="{alturas[0] - 8:.0f}" rx="12" fill="{CIANO}" fill-opacity=".08" '
              f'stroke="{CIANO}" stroke-opacity=".7" filter="url(#brilhoP)"/>')
        css = ""
    else:
        c += (f'<g class="sel"><rect x="12" y="20" width="{W - 24}" height="{alturas[0] - 8:.0f}" rx="12" fill="{CIANO}" fill-opacity=".08" '
              f'stroke="{CIANO}" stroke-opacity=".7" filter="url(#brilhoP)"/></g>')
        css = selecao_ciclica([round(sum(alturas[:i])) for i in range(4)], dur=12)
    c += linhas_svg
    nome = "servicos-estreito.svg" if estreito else "servicos.svg"
    svg(nome, W, H, "O que eu faço: IA e automações, sites e landing pages, sistemas e painéis, conteúdo e criadores", c, css)


# ---------------------------------------------------------------- hub
HUB_DESC = "Estúdio que publica e agenda vídeos no TikTok, Instagram e YouTube de uma vez, com servidor MCP para a IA agendar posts por conversa."
HUB_FEATS = ["Publica em TikTok, Reels e Shorts num clique só",
             "Agenda com calendário arrasta e solta e postagem automática",
             "Carrossel, Stories com modelos e agendamento em lote",
             "Servidor MCP com OAuth: o Claude agenda posts conversando",
             "Mídia no Cloudflare R2 e chaves criptografadas no banco"]
HUB_TAGS = ["NEXT.JS 16", "REACT 19", "SUPABASE", "CLOUDFLARE R2", "VERCEL", "MCP"]
POSTS = {1: [CIANO], 3: [MAGENTA, CIANO], 4: [VERMELHO], 6: [CIANO], 8: [MAGENTA], 10: [CIANO, VERMELHO],
         11: [MAGENTA], 13: [CIANO], 15: [CIANO, MAGENTA, VERMELHO], 16: [MAGENTA], 17: [CIANO], 18: [VERMELHO],
         20: [CIANO, MAGENTA], 23: [CIANO], 25: [VERMELHO, CIANO], 27: [MAGENTA], 29: [CIANO], 30: [MAGENTA, VERMELHO]}


def calendario(cx, cy, cw_, cel_h, tam_n=15):
    """Agenda de dezembro (exemplo ilustrativo) com um post sendo arrastado do dia 22 para o 24."""
    cel_w = (cw_ - 32) / 7
    ch_ = 70 + 26 + 5 * cel_h + 70
    c = f'<rect x="{cx}" y="{cy}" width="{cw_}" height="{ch_}" rx="14" fill="{INK}" stroke="{LINHA_FORTE}"/>'
    c += t(cx + 24, cy + 44, "DEZEMBRO", 18, TEXTO, 800, "o", track=.12)
    lx = cx + cw_ - 24
    for rot, cor in [("YT", VERMELHO), ("IG", MAGENTA), ("TT", CIANO)]:
        lw = largura(rot, 14, 400, "m") + 20
        lx -= lw
        c += (f'<rect x="{lx:.1f}" y="{cy + 24}" width="{lw:.1f}" height="26" rx="6" fill="{cor}" fill-opacity=".12" stroke="{cor}"/>'
              + t(lx + lw / 2, cy + 42, rot, 14, cor, 400, "m", anc="middle"))
        lx -= 8
    gx, gy = cx + 16, cy + 70
    for i, d in enumerate("DSTQQSS"):
        c += t(gx + cel_w * i + cel_w / 2, gy + 10, d, 15, APAGADO, 400, "m", anc="middle")
    pos = {}
    for dia in range(1, 32):
        p = 2 + dia - 1  # 1º de dezembro de 2026 cai numa terça
        x, y = gx + (p % 7) * cel_w, gy + 26 + (p // 7) * cel_h
        pos[dia] = (x, y)
        hoje = dia == 15
        c += (f'<rect x="{x + 3:.1f}" y="{y:.1f}" width="{cel_w - 6:.1f}" height="{cel_h - 8}" rx="9" '
              f'fill="{CIANO if hoje else PAINEL}" fill-opacity="{.12 if hoje else 1}" stroke="{CIANO if hoje else LINHA}"/>')
        c += t(x + 12, y + tam_n + 8, str(dia), tam_n, TEXTO if hoje else SUAVE, 400, "m")
        for k_, cor in enumerate(POSTS.get(dia, [])):
            c += f'<rect x="{x + 11 + k_ * 15:.1f}" y="{y + cel_h - 32}" width="11" height="11" rx="3" fill="{cor}"/>'
    (ax, ay), (bx, _) = pos[22], pos[24]
    dx = bx - ax
    c += (f'<g class="arrasta"><rect x="{ax + 9:.1f}" y="{ay + cel_h - 38}" width="{cel_w - 18:.1f}" height="18" rx="5" fill="{MAGENTA}" filter="url(#brilhoP)"/>'
          + icone("lu-mouse-pointer-2", ax + cel_w - 22, ay + cel_h - 30, 22, "#ffffff", 2) + "</g>")
    by = cy + ch_ - 34
    c += f'<line x1="{cx}" y1="{by - 22}" x2="{cx + cw_}" y2="{by - 22}" stroke="{LINHA}"/>'
    c += f'<circle cx="{cx + 30}" cy="{by + 2}" r="5" fill="{VERDE}" filter="url(#brilhoP)"/>'
    c += t(cx + 46, by + 8, "publicação automática a cada 5 min", 16, SUAVE, 400, "m")
    css = (f".arrasta{{animation:arrasta 6s cubic-bezier(.65,0,.35,1) infinite}}"
           f"@keyframes arrasta{{0%,15%{{transform:translate(0,0);opacity:0}}20%{{opacity:1;transform:translate(0,-6px)}}"
           f"55%,85%{{opacity:1;transform:translate({dx:.0f}px,-6px)}}90%{{opacity:1;transform:translate({dx:.0f}px,0)}}100%{{opacity:0;transform:translate({dx:.0f}px,0)}}}}")
    return c, css, ch_


def hub(estreito=False):
    W = 640 if estreito else 1200
    x0 = 32 if estreito else 44
    y0 = 62
    col_w = W - 2 * x0 if estreito else 600
    corpo = tile(x0, y0 + 30, 56, "lu-calendar-days", MAGENTA)
    corpo += t(x0 + 76, y0 + 74, "UKEZARAA HUB", 36 if estreito else 40, "url(#cromo)", 900, "o", track=.03, extra=' filter="url(#brilho)"')
    tam_d = 25 if estreito else 22
    ds = quebra(HUB_DESC, tam_d, col_w, 500)
    y = y0 + 130
    for ln in ds:
        corpo += t(x0, y, ln, tam_d, SUAVE, 500)
        y += tam_d * 1.36
    y += 22
    tam_f = 24 if estreito else 21
    for f in HUB_FEATS:
        fl = quebra(f, tam_f, col_w - 30, 500)
        corpo += f'<rect x="{x0 + 4}" y="{y - 15}" width="12" height="12" transform="rotate(45 {x0 + 10} {y - 9})" fill="{CIANO}" filter="url(#brilhoP)"/>'
        for ln in fl:
            corpo += t(x0 + 30, y, ln, tam_f, TEXTO, 500)
            y += tam_f * 1.3
        y += tam_f * .7
    ch, hch = chips_em_linhas(x0, y - 8, HUB_TAGS, CIANO, col_w, 15 if estreito else 13, 30 if estreito else 28, 8)
    corpo += ch
    y_fim_texto = y - 8 + hch
    if estreito:
        cal, css, alt_cal = calendario(x0 - 8, y_fim_texto + 30, W - 2 * x0 + 16, 76, 17)
        H = int(y_fim_texto + 30 + alt_cal + 28 + 70)
    else:
        cal, css, alt_cal = calendario(690, 78, 482, 68)
        H = int(max(y_fim_texto, 78 + alt_cal) + 32 + 70)
    c = janela(0, 8, W, H - 70, "hub / agenda") + corpo + cal
    nome = "ukezaraa-hub-estreito.svg" if estreito else "ukezaraa-hub.svg"
    svg(nome, W, H, "UkeZaraa Hub: estúdio de publicação e agendamento para TikTok, Instagram e YouTube com servidor MCP", c, css)


# ---------------------------------------------------------------- stack
STACK = [("nextdotjs", "Next.js", TEXTO), ("react", "React", "#61dafb"), ("javascript", "JavaScript", "#f7df1e"),
         ("nodedotjs", "Node.js", "#5fa04e"), ("html5", "HTML", "#e34f26"), ("css", "CSS", "#8f63d2"),
         ("supabase", "Supabase", "#3ecf8e"), ("postgresql", "Postgres", "#6b9bd1"), ("vercel", "Vercel", TEXTO),
         ("cloudflare", "Cloudflare", "#f38020"), ("git", "Git", "#f05032"), ("github", "GitHub", TEXTO),
         ("vscode", "VS Code", "#3ba0f2")]
CAPAC = [("anthropic", "IA generativa", MAGENTA), ("openid", "MCP + OAuth", CIANO), ("whatsapp", "WhatsApp com IA", VERDE),
         ("tiktok", "TikTok API", CIANO), ("instagram", "Instagram Graph API", MAGENTA), ("youtube", "YouTube Data API", VERMELHO)]


def stack(estreito=False):
    W, gap = (640, 10) if estreito else (1200, 12)
    cols = 4 if estreito else 7
    tw = (W - gap * (cols - 1)) / cols
    th = 132 if estreito else 128
    tam_l = 22 if estreito else 19
    c = ""
    for i, (ic, nome, cor) in enumerate(STACK):
        col, lin = i % cols, i // cols
        x, y = col * (tw + gap), 8 + lin * (th + gap)
        c += f'<rect x="{x + 1:.1f}" y="{y + 1}" width="{tw - 2:.1f}" height="{th - 2}" rx="14" fill="{PAINEL}" stroke="url(#borda)" stroke-opacity=".45"/>'
        c += icone_marca(ic, x + tw / 2 - 22, y + 22, 44, cor, brilho=True, fundo=PAINEL)
        c += t(x + tw / 2, y + th - 24, nome, tam_l, SUAVE, 700, anc="middle")
    linhas_tiles = -(-len(STACK) // cols)
    y = 8 + linhas_tiles * (th + gap) + 14
    pc = 1 if estreito else 3
    pw = (W - (pc - 1) * gap) / pc
    ph = 70 if estreito else 63
    for i, (ic, nome, cor) in enumerate(CAPAC):
        col, lin = i % pc, i // pc
        x, yy = col * (pw + gap), y + lin * (ph + 13)
        c += f'<rect x="{x + .5:.1f}" y="{yy + .5}" width="{pw - 1:.1f}" height="{ph}" rx="12" fill="{PAINEL}"/>'
        c += (f'<rect x="{x + .5:.1f}" y="{yy + .5}" width="{pw - 1:.1f}" height="{ph}" rx="12" fill="{cor}" fill-opacity=".08" '
              f'stroke="{cor}" stroke-opacity=".6"/>')
        c += icone_marca(ic, x + 22, yy + ph / 2 - 13, 26, cor, brilho=True)
        c += t(x + 64, yy + ph / 2 + 8, nome, 24 if estreito else 21, TEXTO, 700)
    H = int(y + (-(-len(CAPAC) // pc)) * (ph + 13) + 4)
    nome = "stack-estreito.svg" if estreito else "stack.svg"
    svg(nome, W, H, "Next.js, React, JavaScript, Node.js, HTML, CSS, Supabase, Postgres, Vercel, Cloudflare, Git, GitHub, VS Code; IA generativa, MCP + OAuth, WhatsApp com IA, TikTok API, Instagram Graph API, YouTube Data API", c)


# ---------------------------------------------------------------- rodapé: fecha no mesmo horizonte do topo
def onda(amp, comp, fase, y, W):
    pts = [f"{x},{y + amp * math.sin(2 * math.pi * x / comp + fase):.1f}" for x in range(0, 2 * W + comp, 8)]
    return "M" + " L".join(pts)


def rodape(estreito=False):
    if estreito:
        W, H, HZ, tam = 640, 560, 400, 34
        sol = (W / 2, HZ, 120)
        y1, y2, y3 = 110, 168, 222
    else:
        W, H, HZ, tam = 1200, 520, 370, 50
        sol = (W / 2, HZ, 120)
        y1, y2, y3 = 104, 176, 228
    picos = [(0, HZ), (0, HZ - 50), (W * .09, HZ - 22), (W * .17, HZ - 70), (W * .25, HZ - 30), (W * .31, HZ - 48), (W * .36, HZ),
             (W * .64, HZ), (W * .7, HZ - 46), (W * .77, HZ - 18), (W * .85, HZ - 76), (W * .93, HZ - 34), (W, HZ - 60), (W, HZ)]
    c, css = cena(W, H, HZ, sol, picos, estrelas=40 if estreito else 60, semente=11, clip_rx=20, linhas_chao=6, id_="r", faixa_ini=-.62)
    c += f'<g clip-path="url(#molduraR)">'
    for i, (cor, amp, comp, fase) in enumerate([(MAGENTA, 12, 300, 0), (CIANO, 9, 240, 1.4), (VIOLETA, 14, 360, 2.6)]):
        c += (f'<path class="o{i}" d="{onda(amp, comp, fase, H - 46, W)}" fill="none" stroke="{cor}" stroke-width="2.5" '
              f'stroke-opacity=".85" filter="url(#brilhoP)"/>')
    c += "</g>"
    c = c.replace("<g clip-path=\"url(#molduraR)\">", "<g clip-path=\"url(#molduraR2)\">", 1)
    c = f'<clipPath id="molduraR2"><rect width="{W}" height="{H}" rx="20"/></clipPath>' + c
    c += f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="none" stroke="url(#borda)" stroke-opacity=".6"/>'
    c += t(W / 2, y1, "TEM UMA IDEIA?", tam, "url(#cromo)", 900, "o", anc="middle", track=.03, extra=' filter="url(#brilhoP)"')
    c += t(W / 2, y2, "BORA TIRAR DO PAPEL.", tam, MAGENTA, 900, "o", anc="middle", track=.03, extra=' filter="url(#brilho)"')
    assin = "UKEZARAA  //  KAIQUE PIRES  //  ASCEND DIGITAL"
    c += t(W / 2, y3, assin, 15 if estreito else 17, SUAVE, 400, "m", anc="middle", track=.18 if estreito else .3)
    css += "".join(f".o{i}{{animation:o{i} {d}s linear infinite}}@keyframes o{i}{{to{{transform:translateX(-{cmp}px)}}}}"
                   for i, (d, cmp) in enumerate([(7, 300), (5.5, 240), (9, 360)]))
    nome = "rodape-estreito.svg" if estreito else "rodape.svg"
    svg(nome, W, H, "Tem uma ideia? Bora tirar do papel.", c, css)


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
    for estreito in (False, True):  # 1200 px (computador) e 640 px (celular)
        banner(estreito)
        terminal(estreito)
        servicos(estreito)
        hub(estreito)
        stack(estreito)
        rodape(estreito)
    secoes()
    botoes()
