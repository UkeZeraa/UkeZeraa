#!/usr/bin/env python3
"""Gera todos os SVGs do perfil a partir dos mesmos tokens.

Uso:  python3 tools/gerar.py
Precisa de: pip install fonttools brotli
"""
import base64
import io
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
PAINEL = "#120a24"
PAINEL_2 = "#180e30"
LINHA = "#2a1d4a"
LINHA_FORTE = "#3b2a66"
TEXTO = "#f1ecff"
SUAVE = "#b4a8d6"
APAGADO = "#9284bd"
CIANO = "#00f0ff"
MAGENTA = "#ff2bd6"
VIOLETA = "#8b5cf6"
VERDE = "#39ff88"
VERMELHO = "#ff4d6d"
VIOLETA_TEXTO = "#a78bfa"  # violeta legível para texto (>= 4.5:1 no painel)

SANS = "Geist"
MONO = "JBMono"


# ---------------------------------------------------------------- fontes
@lru_cache(None)
def _fonte(mono: bool):
    nome = "jetbrains-mono-latin.woff2" if mono else "geist-latin.woff2"
    return TTFont(FONTES / nome)


@lru_cache(None)
def _instancia(mono: bool, peso: int):
    f = TTFont(FONTES / ("jetbrains-mono-latin.woff2" if mono else "geist-latin.woff2"))
    return instancer.instantiateVariableFont(f, {"wght": peso})


def largura(texto: str, tam: float, peso: int = 400, mono: bool = False, track: float = 0) -> float:
    f = _instancia(mono, peso)
    cmap = f.getBestCmap()
    hmtx = f["hmtx"]
    upm = f["head"].unitsPerEm
    total = 0
    for ch in texto:
        g = cmap.get(ord(ch))
        total += hmtx[g][0] if g else upm * 0.5
    return total * tam / upm + track * tam * max(len(texto) - 1, 0)


def _subset_b64(mono: bool, chars: str) -> str:
    f = TTFont(FONTES / ("jetbrains-mono-latin.woff2" if mono else "geist-latin.woff2"))
    op = Options()
    op.flavor = "woff2"
    op.layout_features = ["kern", "liga", "calt", "tnum"]
    op.notdef_outline = True
    s = Subsetter(op)
    s.populate(text=chars + " ")
    s.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def _css_fontes(corpo: str) -> str:
    """Embute só os glifos usados em cada SVG (fontes variáveis, todos os pesos)."""
    sans_txt, mono_txt = set(), set()
    for m in re.finditer(r'<text[^>]*class="([^"]*)"[^>]*>(.*?)</text>', corpo, re.S):
        txt = re.sub(r"<[^>]+>", "", m.group(2))
        txt = txt.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
        (mono_txt if "m" in m.group(1).split() else sans_txt).update(txt)
    for m in re.finditer(r"<tspan[^>]*>(.*?)</tspan>", corpo):
        sans_txt.update(m.group(1))
    css = ""
    if sans_txt:
        css += f"@font-face{{font-family:'{SANS}';font-weight:100 900;src:url(data:font/woff2;base64,{_subset_b64(False, ''.join(sans_txt))}) format('woff2')}}"
    if mono_txt:
        css += f"@font-face{{font-family:'{MONO}';font-weight:100 900;src:url(data:font/woff2;base64,{_subset_b64(True, ''.join(mono_txt))}) format('woff2')}}"
    return css


# ---------------------------------------------------------------- ícones
@lru_cache(None)
def _icone_src(nome: str) -> str:
    s = (ICONES / f"{nome}.svg").read_text()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<title>.*?</title>", "", s)
    return "".join(re.findall(r"<(?:path|rect|circle|line|polyline)[^>]*/?>", s))


def icone(nome: str, x: float, y: float, tam: float, cor: str, traco: float = 2) -> str:
    """lu-* = traço (lucide), si-* = marca preenchida (simple-icons)."""
    esc = tam / 24
    if nome.startswith("lu-"):
        return (f'<g transform="translate({x:.1f} {y:.1f}) scale({esc:.4f})" fill="none" stroke="{cor}" '
                f'stroke-width="{traco}" stroke-linecap="round" stroke-linejoin="round">{_icone_src(nome)}</g>')
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({esc:.4f})" fill="{cor}">{_icone_src(nome)}</g>'


def icone_linkedin(x, y, tam, cor):
    e = tam / 24
    return (f'<g transform="translate({x} {y}) scale({e:.4f})"><rect x="1" y="1" width="22" height="22" rx="4" fill="{cor}"/>'
            f'<g fill="{INK}"><rect x="5" y="9.5" width="3" height="9" rx=".6"/><circle cx="6.5" cy="6.3" r="1.8"/>'
            f'<path d="M10.5 9.5h2.9v1.3c.5-.9 1.6-1.6 3-1.6 2.4 0 3.3 1.5 3.3 4v5.3h-3v-4.7c0-1.1-.3-1.9-1.4-1.9s-1.8.8-1.8 1.9v4.7h-3z"/></g></g>')


def icone_marca(nome, x, y, tam, cor):
    if nome == "linkedin":
        return icone_linkedin(x, y, tam, cor)
    if nome == "mail":
        return icone("lu-mail", x, y, tam, cor)
    if nome == "vscode":
        return icone("lu-code-xml", x, y, tam, cor)
    return icone(f"si-{nome}", x, y, tam, cor)


# ---------------------------------------------------------------- peças
def t(x, y, texto, tam, cor=TEXTO, peso=400, mono=False, anc="start", track=0, extra=""):
    cls = "m" if mono else "s"
    ls = f' letter-spacing="{track}em"' if track else ""
    return (f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" font-size="{tam}" font-weight="{peso}" fill="{cor}" '
            f'text-anchor="{anc}"{ls}{extra}>{escape(texto)}</text>')


def sombra(id_="sombra"):
    return (f'<filter id="{id_}" x="-20%" y="-20%" width="140%" height="160%">'
            f'<feDropShadow dx="0" dy="12" stdDeviation="14" flood-color="#000" flood-opacity=".5"/>'
            f'<feDropShadow dx="0" dy="2" stdDeviation="2" flood-color="#000" flood-opacity=".35"/></filter>')


def janela(x, y, w, h, titulo=None, barra=True):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{PAINEL}" filter="url(#sombra)"/>'
         f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="15.5" fill="none" stroke="{LINHA}"/>'
         f'<rect x="{x + 1.5}" y="{y + 1.5}" width="{w - 3}" height="{h - 3}" rx="14.5" fill="none" stroke="#ffffff" stroke-opacity=".04"/>')
    if barra:
        for i in range(3):
            s += f'<circle cx="{x + 28 + i * 20}" cy="{y + 26}" r="6" fill="{LINHA_FORTE}"/>'
        if titulo:
            s += t(x + w / 2, y + 32, titulo, 17, APAGADO, 500, anc="middle")
        s += f'<line x1="{x}" y1="{y + 52}" x2="{x + w}" y2="{y + 52}" stroke="{LINHA}"/>'
    return s


def tecla(x, y, rotulo, tam=17, minw=30, h=30, cor=SUAVE):
    w = max(minw, largura(rotulo, tam, 500) + 18)
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="7" fill="{PAINEL_2}" stroke="{LINHA_FORTE}"/>'
            f'<rect x="{x:.1f}" y="{y + h - 3:.1f}" width="{w:.1f}" height="3" rx="1.5" fill="{LINHA}"/>'
            + t(x + w / 2, y + h / 2 + tam * .36, rotulo, tam, cor, 500, anc="middle")), w


def chip(x, y, rotulo, cor=SUAVE, tam=15, h=30):
    w = largura(rotulo, tam, 500, track=.06) + 24
    return (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{cor}" fill-opacity=".08" stroke="{cor}" stroke-opacity=".35"/>'
            + t(x + 12, y + h / 2 + tam * .36, rotulo, tam, cor, 500, track=.06)), w


def svg(nome, w, h, rotulo, corpo, css_extra=""):
    css = _css_fontes(corpo)
    base = (f".s{{font-family:'{SANS}',ui-sans-serif,system-ui,sans-serif}}"
            f".m{{font-family:'{MONO}',ui-monospace,monospace}}")
    reduz = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(rotulo)}">'
           f'<title>{escape(rotulo)}</title><style>{css}{base}{css_extra}{reduz}</style>'
           f'<defs>{sombra()}</defs>{corpo}</svg>')
    (ASSETS / nome).write_text(doc)
    print(f"{nome:28s} {len(doc) / 1024:6.1f} KB")


# ---------------------------------------------------------------- serviços (fonte única de texto)
SERVICOS = [
    ("IA & AUTOMAÇÕES", "IA & automações", "lu-bot", CIANO,
     ["Atendimento no WhatsApp com IA humanizada,", "agentes e integrações que trabalham 24h por você."],
     ["WHATSAPP IA", "AGENTES", "MCP"]),
    ("SITES & LANDING PAGES", "Sites & landing pages", "lu-globe", MAGENTA,
     ["Sites rápidos e bonitos, com animações que prendem o", "olhar e transformam visita em cliente."],
     ["NEXT.JS", "ANIMAÇÕES", "SEO"]),
    ("SISTEMAS & PAINÉIS", "Sistemas & painéis", "lu-layout-dashboard", VIOLETA,
     ["CRMs, dashboards e painéis sob medida para organizar", "vendas, equipe e operação."],
     ["CRM PIPELINE", "DASHBOARDS", "SUPABASE"]),
    ("CONTEÚDO & CRIADORES", "Conteúdo & criadores", "lu-clapperboard", VERDE,
     ["Ferramentas para publicar e agendar no TikTok,", "Instagram e YouTube, e o canal UkeZaraa de histórias", "animadas."],
     ["TIKTOK", "REELS", "SHORTS"]),
]


def tile(x, y, tam, nome, cor):
    r = tam * .26
    return (f'<rect x="{x}" y="{y}" width="{tam}" height="{tam}" rx="{r:.1f}" fill="{cor}" fill-opacity=".12" stroke="{cor}" stroke-opacity=".35"/>'
            + icone(nome, x + tam * .22, y + tam * .22, tam * .56, cor))


# ---------------------------------------------------------------- banner
def banner():
    W, H = 1200, 640
    c = f'<rect width="{W}" height="{H}" rx="24" fill="{INK}"/>'
    c += (f'<radialGradient id="aura" cx="50%" cy="62%" r="50%"><stop offset="0" stop-color="{VIOLETA}" stop-opacity=".22"/>'
          f'<stop offset="1" stop-color="{VIOLETA}" stop-opacity="0"/></radialGradient><rect width="{W}" height="{H}" rx="24" fill="url(#aura)"/>')
    c += t(W / 2, 112, "UkeZaraa", 88, TEXTO, 700, anc="middle", track=-.035)
    c += t(W / 2, 156, "KAIQUE PIRES  //  DEV", 20, SUAVE, 500, anc="middle", track=.18)

    x, y, w = 200, 200, 800
    h = 400
    c += janela(x, y, w, h, barra=False)
    # campo de busca
    c += icone("lu-search", x + 28, y + 26, 24, APAGADO)
    c += t(x + 68, y + 46, "SYS://UKEZARAA.DEV", 22, TEXTO, 500, mono=True)
    cx = x + 68 + largura("SYS://UKEZARAA.DEV", 22, 500, mono=True) + 4
    c += f'<rect class="caret" x="{cx:.1f}" y="{y + 26}" width="2.5" height="26" rx="1" fill="{CIANO}"/>'
    pw = largura("ONLINE", 15, 600, track=.12) + 44
    px = x + w - 28 - pw
    c += (f'<rect x="{px:.1f}" y="{y + 22}" width="{pw:.1f}" height="32" rx="16" fill="{VERDE}" fill-opacity=".1" stroke="{VERDE}" stroke-opacity=".4"/>'
          f'<circle class="pulso" cx="{px + 17:.1f}" cy="{y + 38}" r="4.5" fill="{VERDE}"/>'
          + t(px + 30, y + 43.5, "ONLINE", 15, VERDE, 600, track=.12))
    c += f'<line x1="{x}" y1="{y + 76}" x2="{x + w}" y2="{y + 76}" stroke="{LINHA}"/>'
    # lista
    ly = y + 92
    rh = 62
    c += (f'<g class="sel"><rect x="{x + 12}" y="{ly}" width="{w - 24}" height="{rh - 6}" rx="11" fill="{CIANO}" fill-opacity=".08" '
          f'stroke="{CIANO}" stroke-opacity=".38"/></g>')
    for i, (rot, _, ic, cor, _, _) in enumerate(SERVICOS):
        ry = ly + i * rh
        c += tile(x + 26, ry + 9, 38, ic, cor)
        c += t(x + 82, ry + 36, rot, 21, TEXTO, 600, track=.04)
        kx = x + w - 28 - 30
        k, _ = tecla(kx, ry + 13, str(i + 1))
        c += k
    # rodapé da janela
    fy = y + h - 52
    c += f'<line x1="{x}" y1="{fy}" x2="{x + w}" y2="{fy}" stroke="{LINHA}"/>'
    c += t(x + 28, fy + 33, "SÃO PAULO  //  BRASIL", 16, APAGADO, 500, track=.14)
    # atalhos de teclado (direita para a esquerda)
    hx = x + w - 28
    for rot, eh_tecla in [("abrir", False), ("Enter", True), ("navegar", False), ("↓", True), ("↑", True)]:
        if eh_tecla:
            kw = max(26, largura(rot, 14, 500) + 16)
            hx -= kw
            k, _ = tecla(hx, fy + 13, rot, 14, minw=26, h=26)
            c += k
            hx -= 6
        else:
            hx -= largura(rot, 15, 500)
            c += t(hx, fy + 31, rot, 15, APAGADO, 500)
            hx -= 10
    css = (".caret{animation:pisca 1.1s steps(1) infinite}@keyframes pisca{50%{opacity:0}}"
           f".sel{{animation:sel 10s cubic-bezier(.16,1,.3,1) infinite}}"
           f"@keyframes sel{{0%,22%{{transform:translateY(0)}}25%,47%{{transform:translateY({rh}px)}}"
           f"50%,72%{{transform:translateY({rh * 2}px)}}75%,97%{{transform:translateY({rh * 3}px)}}100%{{transform:translateY(0)}}}}")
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
        W, H = 1200, 104
        # fundo próprio: o título continua legível no tema claro do GitHub
        c = f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="{INK}" stroke="{LINHA}"/>'
        c += t(36, 66, titulo, 38, TEXTO, 650, track=-.02)
        tw = largura(titulo, 38, 650, track=-.02)
        c += f'<line x1="{36 + tw + 28:.1f}" y1="53" x2="{W - 36}" y2="53" stroke="{LINHA_FORTE}"/>'
        svg(nome, W, H, titulo, c)


# ---------------------------------------------------------------- terminal
def terminal():
    W, H = 1200, 590
    linhas = [
        ("whoami", "Kaique Pires, o Dev UkeZaraa · Ascend Digital"),
        ("cat foco.txt", "IA que atende, sistemas que organizam e sites que vendem."),
        ("ls ./projetos", "ukezaraa-hub/   whatsapp-ia/   crm-pipeline/   site-essencial/"),
        ("echo $STATUS", "Aberto a novos projetos, freelas e parcerias."),
    ]
    c = janela(0, 8, W, H - 70, "kaique@ukezaraa: ~")
    y = 8 + 52
    bh = 98
    for i, (cmd, saida) in enumerate(linhas):
        by = y + 12 + i * bh
        if i == 3:
            c += (f'<rect x="12" y="{by - 2}" width="{W - 24}" height="{bh - 10}" rx="10" fill="{VERDE}" fill-opacity=".06" '
                  f'stroke="{VERDE}" stroke-opacity=".3"/>')
        elif i:
            c += f'<line x1="24" y1="{by - 6}" x2="{W - 24}" y2="{by - 6}" stroke="{LINHA}"/>'
        pr = "kaique@ukezaraa:~$"
        c += t(36, by + 32, pr, 20, VIOLETA_TEXTO, 500, mono=True)
        c += t(36 + largura(pr + " ", 20, 500, mono=True), by + 32, cmd, 20, TEXTO, 600, mono=True)
        cor = VERDE if i == 3 else SUAVE
        c += t(36, by + 68, "›", 20, CIANO, 600, mono=True)
        c += t(64, by + 68, saida, 20, cor if i == 3 else TEXTO, 400, mono=True)
    fy = y + 12 + 4 * bh + 22
    pr = "kaique@ukezaraa:~$"
    c += t(36, fy, pr, 20, VIOLETA_TEXTO, 500, mono=True)
    cx = 36 + largura(pr + " ", 20, 500, mono=True)
    c += f'<rect class="caret" x="{cx:.1f}" y="{fy - 19}" width="11" height="23" rx="1.5" fill="{CIANO}"/>'
    css = ".caret{animation:pisca 1.1s steps(1) infinite}@keyframes pisca{50%{opacity:0}}"
    svg("terminal.svg", W, H, "Terminal: Kaique Pires, o Dev UkeZaraa", c, css)


# ---------------------------------------------------------------- serviços
def servicos():
    W = 1200
    rh = [170, 170, 170, 196]
    H = 8 + 24 + sum(rh) + 8 + 70
    c = janela(0, 8, W, H - 70, barra=False)
    c += (f'<rect x="12" y="20" width="{W - 24}" height="{rh[0] - 8}" rx="12" fill="{CIANO}" fill-opacity=".07" '
          f'stroke="{CIANO}" stroke-opacity=".35"/>')
    y = 24
    for i, (_, titulo, ic, cor, desc, tags) in enumerate(SERVICOS):
        if i > 1:
            c += f'<line x1="28" y1="{y - 8}" x2="{W - 28}" y2="{y - 8}" stroke="{LINHA}"/>'
        c += tile(28, y + 14, 56, ic, cor)
        c += t(108, y + 42, titulo, 26, TEXTO, 650, track=-.01)
        for j, ln in enumerate(desc):
            c += t(108, y + 76 + j * 28, ln, 20, SUAVE, 400)
        tx = 108
        ty = y + 76 + len(desc) * 28 - 6
        for tag in tags:
            ch, cw = chip(tx, ty, tag, cor)
            c += ch
            tx += cw + 10
        k, _ = tecla(W - 28 - 30, y + 26, str(i + 1))
        c += k
        y += rh[i]
    svg("servicos.svg", W, H, "O que eu faço: IA e automações, sites e landing pages, sistemas e painéis, conteúdo e criadores", c)


# ---------------------------------------------------------------- hub
def hub():
    W, H = 1200, 690
    c = janela(0, 8, W, H - 70, "hub / agenda")
    x0, y0 = 44, 60
    c += tile(x0, y0 + 30, 52, "lu-calendar-days" if (ICONES / "lu-calendar-days.svg").exists() else "lu-sparkles", MAGENTA)
    c += t(x0 + 72, y0 + 70, "UkeZaraa Hub", 44, TEXTO, 700, track=-.03)
    desc = ["Estúdio que publica e agenda vídeos no TikTok, Instagram e",
            "YouTube de uma vez, com servidor MCP para a IA agendar posts",
            "por conversa."]
    for j, ln in enumerate(desc):
        c += t(x0, y0 + 128 + j * 30, ln, 20, SUAVE)
    feats = ["Publica em TikTok, Reels e Shorts num clique só",
             "Agenda com calendário arrasta e solta e postagem automática",
             "Carrossel, Stories com modelos e agendamento em lote",
             "Servidor MCP com OAuth: o Claude agenda posts conversando",
             "Mídia no Cloudflare R2 e chaves criptografadas no banco"]
    fy = y0 + 240
    for j, f in enumerate(feats):
        yy = fy + j * 44
        c += (f'<circle cx="{x0 + 12}" cy="{yy - 7}" r="12" fill="{VERDE}" fill-opacity=".12"/>'
              + icone("lu-check", x0 + 4, yy - 15, 16, VERDE, 2.6))
        c += t(x0 + 36, yy, f, 19, TEXTO)
    tx, ty = x0, fy + 5 * 44 + 6
    for tag in ["NEXT.JS 16", "REACT 19", "SUPABASE", "CLOUDFLARE R2", "VERCEL", "MCP"]:
        ch, cw = chip(tx, ty, tag, CIANO if tag == "MCP" else SUAVE, 14, 28)
        c += ch
        tx += cw + 8

    # calendário
    cx, cy, cw_, ch_ = 700, 76, 472, 520
    c += f'<rect x="{cx}" y="{cy}" width="{cw_}" height="{ch_}" rx="14" fill="{PAINEL_2}" stroke="{LINHA}"/>'
    c += t(cx + 24, cy + 44, "DEZEMBRO", 18, TEXTO, 650, track=.14)
    lx = cx + cw_ - 24
    for rot, cor in [("TT", CIANO), ("IG", MAGENTA), ("YT", VERMELHO)]:
        lw = largura(rot, 14, 600) + 22
        lx -= lw
        c += f'<circle cx="{lx + 6}" cy="{cy + 38}" r="5" fill="{cor}"/>' + t(lx + 16, cy + 43, rot, 14, SUAVE, 600)
        lx -= 10
    cel_w, cel_h = (cw_ - 32) / 7, 70
    gx, gy = cx + 16, cy + 70
    for i, d in enumerate("DSTQQSS"):
        c += t(gx + cel_w * i + cel_w / 2, gy + 10, d, 14, APAGADO, 600, anc="middle")
    posts = {1: [CIANO], 3: [MAGENTA, CIANO], 4: [VERMELHO], 6: [CIANO], 8: [MAGENTA], 10: [CIANO, VERMELHO],
             11: [MAGENTA], 13: [CIANO], 15: [CIANO, MAGENTA, VERMELHO], 16: [MAGENTA], 17: [CIANO], 18: [VERMELHO],
             20: [CIANO, MAGENTA], 22: [MAGENTA], 23: [CIANO], 25: [VERMELHO, CIANO], 27: [MAGENTA], 29: [CIANO], 30: [MAGENTA, VERMELHO]}
    inicio = 2  # 1º de dezembro de 2026 cai numa terça
    for dia in range(1, 32):
        p = inicio + dia - 1
        col, lin = p % 7, p // 7
        x = gx + col * cel_w
        y = gy + 26 + lin * cel_h
        hoje = dia == 15
        c += (f'<rect x="{x + 3:.1f}" y="{y:.1f}" width="{cel_w - 6:.1f}" height="{cel_h - 8}" rx="9" '
              f'fill="{CIANO if hoje else PAINEL}" fill-opacity="{.1 if hoje else 1}" stroke="{CIANO if hoje else LINHA}" stroke-opacity="{.6 if hoje else 1}"/>')
        c += t(x + 13, y + 24, str(dia), 15, TEXTO if hoje else SUAVE, 600 if hoje else 500)
        for k_, cor in enumerate(posts.get(dia, [])):
            c += f'<rect x="{x + 11 + k_ * 15:.1f}" y="{y + 38}" width="11" height="11" rx="3" fill="{cor}"/>'
    by = cy + ch_ - 40
    c += f'<line x1="{cx}" y1="{by - 18}" x2="{cx + cw_}" y2="{by - 18}" stroke="{LINHA}"/>'
    c += f'<circle class="pulso" cx="{cx + 30}" cy="{by + 6}" r="5" fill="{VERDE}"/>'
    c += t(cx + 46, by + 12, "publicação automática a cada 5 min", 16, SUAVE, 500)
    svg("ukezaraa-hub.svg", W, H, "UkeZaraa Hub: estúdio de publicação e agendamento para TikTok, Instagram e YouTube com servidor MCP", c)


# ---------------------------------------------------------------- stack
STACK = [("nextdotjs", "Next.js", TEXTO), ("react", "React", "#61dafb"), ("javascript", "JavaScript", "#f7df1e"),
         ("nodedotjs", "Node.js", "#5fa04e"), ("html5", "HTML", "#e34f26"), ("css", "CSS", "#663399"),
         ("supabase", "Supabase", "#3ecf8e"), ("postgresql", "Postgres", "#6b9bd1"), ("vercel", "Vercel", TEXTO),
         ("cloudflare", "Cloudflare", "#f38020"), ("git", "Git", "#f05032"), ("github", "GitHub", TEXTO),
         ("vscode", "VS Code", "#3ba0f2")]
CAPAC = [("anthropic", "IA generativa", MAGENTA), ("openid", "MCP + OAuth", CIANO), ("whatsapp", "WhatsApp com IA", VERDE),
         ("tiktok", "TikTok API", CIANO), ("instagram", "Instagram Graph API", MAGENTA), ("youtube", "YouTube Data API", VERMELHO)]


def stack():
    W = 1200
    cols = 7
    gap = 12
    tw = (W - gap * (cols - 1)) / cols
    th = 128
    c = ""
    for i, (ic, nome, cor) in enumerate(STACK):
        col, lin = i % cols, i // cols
        x = col * (tw + gap)
        y = 8 + lin * (th + gap)
        c += f'<rect x="{x + .5:.1f}" y="{y + .5}" width="{tw - 1:.1f}" height="{th - 1}" rx="14" fill="{PAINEL}" stroke="{LINHA}"/>'
        c += icone_marca(ic, x + tw / 2 - 20, y + 24, 40, cor)
        c += t(x + tw / 2, y + 100, nome, 18, SUAVE, 500, anc="middle")
    y = 8 + 2 * (th + gap) + 14
    # capacidades: duas linhas de 3
    pw = (W - 2 * gap) / 3
    for i, (ic, nome, cor) in enumerate(CAPAC):
        col, lin = i % 3, i // 3
        x = col * (pw + gap)
        yy = y + lin * 76
        c += f'<rect x="{x + .5:.1f}" y="{yy + .5}" width="{pw - 1:.1f}" height="63" rx="12" fill="{PAINEL}"/>'
        c += (f'<rect x="{x + .5:.1f}" y="{yy + .5}" width="{pw - 1:.1f}" height="63" rx="12" fill="{cor}" fill-opacity=".06" '
              f'stroke="{cor}" stroke-opacity=".3"/>')
        c += icone_marca(ic, x + 22, yy + 20, 24, cor)
        c += t(x + 62, yy + 39, nome, 19, TEXTO, 500)
    H = int(y + 2 * 76 + 4)
    svg("stack.svg", W, H, "Next.js, React, JavaScript, Node.js, HTML, CSS, Supabase, Postgres, Vercel, Cloudflare, Git, GitHub, VS Code; IA generativa, MCP + OAuth, WhatsApp com IA, TikTok API, Instagram Graph API, YouTube Data API", c)


# ---------------------------------------------------------------- rodapé
def rodape():
    W, H = 1200, 300
    c = (f'<radialGradient id="aura" cx="50%" cy="100%" r="60%"><stop offset="0" stop-color="{MAGENTA}" stop-opacity=".16"/>'
         f'<stop offset="1" stop-color="{MAGENTA}" stop-opacity="0"/></radialGradient>')
    c += f'<rect x=".5" y="8.5" width="{W - 1}" height="{H - 17}" rx="20" fill="{PAINEL}" stroke="{LINHA}"/>'
    c += f'<rect x="1" y="9" width="{W - 2}" height="{H - 18}" rx="20" fill="url(#aura)"/>'
    c += t(W / 2, 128, "Tem uma ideia?", 60, TEXTO, 700, anc="middle", track=-.03)
    c += t(W / 2, 198, "Bora tirar do papel.", 60, MAGENTA, 700, anc="middle", track=-.03)
    c += t(W / 2, 256, "UKEZARAA  //  KAIQUE PIRES  //  ASCEND DIGITAL", 16, APAGADO, 500, anc="middle", track=.16)
    svg("rodape.svg", W, H, "Tem uma ideia? Bora tirar do papel.", c)


# ---------------------------------------------------------------- botões
def botao(nome, rotulo, valor, marca, cor, primario=False):
    W, H = 600, 128
    fundo = cor if primario else PAINEL
    c = (f'<rect x="4" y="4" width="{W - 8}" height="{H - 12}" rx="22" fill="{fundo}" filter="url(#sb)"/>'
         f'<rect x="4.5" y="4.5" width="{W - 9}" height="{H - 13}" rx="21.5" fill="none" stroke="{cor if not primario else "#ffffff"}" stroke-opacity="{.4 if not primario else .25}"/>')
    ic_cor = INK if primario else cor
    c += icone_marca(marca, 40, H / 2 - 4 - 20, 40, ic_cor)
    if valor:
        c += t(104, 54, rotulo, 22, INK if primario else SUAVE, 500)
        c += t(104, 88, valor, 28, INK if primario else TEXTO, 650, track=-.01)
    else:
        c += t(104, H / 2 + 6, rotulo, 30, INK if primario else TEXTO, 650, track=-.01)
    c += icone("lu-arrow-up-right", W - 76, H / 2 - 4 - 16, 32, INK if primario else cor, 2.4)
    css_def = ('<filter id="sb" x="-10%" y="-20%" width="120%" height="160%">'
               '<feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#000" flood-opacity=".45"/></filter>')
    doc_corpo = css_def + c
    svg(nome, W, H, f"{rotulo} {valor}".strip(), doc_corpo)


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
