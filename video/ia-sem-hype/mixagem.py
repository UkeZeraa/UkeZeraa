#!/usr/bin/env python3
"""mixagem.py — trilha, efeitos e narração de cada episódio da série "IA sem hype".

Lê remotion/src/series/timelines.json (o mesmo arquivo que o Remotion usa):
  • music  → clima do episódio (andamento, tom, humor)
  • events → cada animação com o seu som (mensagem enviada, carimbo, check, transição…)
  • voice  → as falas do narrador (Fish Audio), já cortadas e no tempo certo

A música é toda sintetizada (instrumentos de audio/instrumentos.py, só numpy):
gancho com pad e pulso → groove a partir da 2ª cena → só pad e piano no fechamento.
Ela abaixa (sidechain) enquanto o narrador fala e volta nas pausas.

Uso: python3 mixagem.py [slug ...]   → audio/<slug>/mix.wav
"""
from __future__ import annotations

import json
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "audio"))
import instrumentos as I  # noqa: E402

SR = I.SR
DATA = json.loads((HERE.parent / "remotion/src/series/timelines.json").read_text())
FPS = DATA["fps"]

KEYS = {"C": 36, "D": 38, "F": 41, "A": 45, "Bb": 46}
# I – vi – IV – V with colour tones (semitones from the key root)
PROG = [(0, [16, 19, 23, 26]), (9, [16, 19, 21, 24]), (5, [17, 21, 24, 28]), (7, [19, 23, 26, 29])]
MOODS = {
    #            drums  hats  arp   pad   keys  bright
    "curious":   (0.8,  0.6,  0.5,  0.5,  1.0,  0.7),
    "focused":   (0.6,  0.5,  1.0,  0.8,  0.7,  0.6),
    "confident": (1.0,  0.8,  0.6,  0.5,  0.9,  0.8),
    "festive":   (1.0,  1.0,  0.8,  0.6,  1.0,  1.0),
    "reflective": (0.45, 0.3, 0.6,  1.0,  1.0,  0.5),
}


class Mix:
    def __init__(self, dur: float):
        self.n = int((dur + 2.5) * SR)
        self.bus = {k: np.zeros((self.n, 2)) for k in ("music", "drums", "sfx", "voice", "rev")}

    def put(self, bus: str, t: float, sig: np.ndarray, gain=1.0, pan=0.0, rev=0.0):
        i = int(round(t * SR))
        if i >= self.n or len(sig) == 0:
            return
        if i < 0:
            sig, i = sig[-i:], 0
        sig = sig[: self.n - i]
        if sig.ndim == 1:
            th = (pan + 1) * np.pi / 4
            sig = np.stack([sig * np.cos(th), sig * np.sin(th)], 1) * np.sqrt(2)
        self.bus[bus][i : i + len(sig)] += sig * gain
        if rev:
            self.bus["rev"][i : i + len(sig)] += sig * gain * rev


# ------------------------------------------------------------------ sound effects, one per animation kind
def sfx(m: Mix, e: dict, root: int, counters: dict):
    t, k = e["t"], e["kind"]
    penta = [root + 24 + x for x in (0, 2, 4, 7, 9, 12, 14, 16, 19, 21)]
    if k == "hit":
        m.put("sfx", t, I.thump(0.8), 0.32)
        m.put("sfx", t, I.fft_filter(I.crash(0.6), lo=4000)[: I.secs(0.9)], 0.05, rev=0.2)
    elif k == "pop":
        m.put("sfx", t, I.bloop(420, 820, 0.14), 0.2, pan=-0.2, rev=0.1)
    elif k == "flip":
        m.put("sfx", t - 0.05, I.whoosh(0.3, 600, 6000, True), 0.12, pan=0.3)
        m.put("sfx", t, I.soft_click(0.8), 0.25)
    elif k == "typing":
        for c in range(3):
            for i in range(3):
                m.put("sfx", t + c * 0.18 + i * 0.05, I.bloop(760 + i * 90, 900 + i * 90, 0.05, 0.5), 0.05, pan=-0.3)
    elif k == "receive":
        m.put("sfx", t, I.fm_bell(I.midi(penta[5]), 0.8, 3.0, 2.0), 0.13, pan=-0.3, rev=0.2)
        m.put("sfx", t + 0.08, I.fm_bell(I.midi(penta[7]), 0.6, 3.0, 1.6), 0.08, pan=-0.3, rev=0.2)
    elif k == "send":
        m.put("sfx", t - 0.06, I.whoosh(0.18, 1200, 8000, True), 0.1, pan=0.3)
        m.put("sfx", t, I.bloop(520, 1000, 0.12), 0.2, pan=0.3)
    elif k == "stamp_bad":
        m.put("sfx", t, I.thump(1.0), 0.4)
        m.put("sfx", t, I.fm_bell(I.midi(root + 19), 0.5, 1.5, 2.5), 0.12)
        m.put("sfx", t + 0.12, I.fm_bell(I.midi(root + 13), 0.6, 1.5, 2.5), 0.12)
    elif k == "stamp_ok":
        m.put("sfx", t, I.thump(0.7), 0.3)
        m.put("sfx", t, I.shimmer(I.midi(penta[6]), 1.0), 0.12, rev=0.35)
    elif k == "toggle":
        m.put("sfx", t, I.soft_click(1.0), 0.32)
        m.put("sfx", t + 0.03, I.fm_bell(I.midi(penta[6]), 0.5, 2.0, 1.2), 0.1, rev=0.25)
        m.put("sfx", t + 0.12, I.fm_bell(I.midi(penta[4]), 0.5, 2.0, 1.2), 0.1, rev=0.25)
    elif k == "soft":
        m.put("sfx", t, I.swell(0.6, I.midi(root + 12), 1.0), 0.08)
    elif k == "check":
        n = counters.setdefault("check", 0)
        counters["check"] = n + 1
        m.put("sfx", t, I.pluck(I.midi(penta[2 + n % 7]), 0.6, 0.75, 0.9), 0.16, pan=-0.3 + 0.2 * (n % 4), rev=0.25)
        m.put("sfx", t, I.soft_click(0.6), 0.12)
    elif k == "scratch":
        n = I.secs(0.22)
        m.put("sfx", t, I.fft_filter(I.noise(n), lo=1500, hi=5000) * np.linspace(1, 0, n) ** 2, 0.12)
    elif k == "type":
        for i in range(8):
            m.put("sfx", t + i * 0.055, I.key_tap(0.7, 0.9 + 0.1 * (i % 3)), 0.16)
    elif k == "typing_long":
        for i in range(26):
            m.put("sfx", t + i * 0.075, I.key_tap(0.6, 0.85 + 0.12 * ((i * 7) % 5) / 5), 0.13, pan=-0.1)
    elif k == "count":
        m.put("sfx", t, I.key_tap(0.6, 1.4), 0.18)
        m.put("sfx", t, I.pluck(I.midi(penta[counters.setdefault("count", 0) * 2 + 3]), 0.5, 0.7, 0.9), 0.14, rev=0.2)
        counters["count"] += 1
    elif k == "lock":
        for j in range(3):
            m.put("sfx", t + j * 0.1, I.soft_click(0.9), 0.24, pan=-0.4 + 0.4 * j)
    elif k == "flip_big":
        m.put("sfx", t - 0.9, I.riser(0.95, 1.0), 0.16)
        m.put("sfx", t + 0.05, I.crash(0.8), 0.1, rev=0.3)
        m.put("sfx", t + 0.05, I.thump(1.0), 0.35)
        m.put("sfx", t + 0.2, I.shimmer(I.midi(penta[7]), 1.0), 0.1, rev=0.4)
    elif k == "flow":
        for i in range(9):
            m.put("sfx", t + i * 7 / FPS, I.bloop(600 + (i % 3) * 140, 700 + (i % 3) * 140, 0.05, 0.7), 0.06, pan=-0.5 + i / 8)
    elif k == "squash":
        m.put("sfx", t, I.whoosh(0.5, 200, 4000, False), 0.16)
        m.put("sfx", t + 0.4, I.soft_click(0.8), 0.2)
    elif k == "zap":
        m.put("sfx", t, I.bloop(900, 2200, 0.1), 0.18)
        m.put("sfx", t, I.shimmer(I.midi(penta[8]), 1.0), 0.12, rev=0.3)
    elif k.startswith("tr_"):
        d = e.get("dur", 0.47)
        kind = k[3:]
        if kind == "slide":
            w = I.whoosh(d + 0.2, 300, 6000, True)
            pan = np.linspace(-1, 1, len(w))
            st = np.stack([w * np.cos((pan + 1) * np.pi / 4), w * np.sin((pan + 1) * np.pi / 4)], 1) * np.sqrt(2)
            m.put("sfx", t - 0.05, st, 0.16)
        elif kind == "push":
            m.put("sfx", t - 0.1, I.reverse_crash(d, 1.0), 0.08)
            m.put("sfx", t + d * 0.6, I.thump(0.6), 0.2)
        elif kind == "cover":
            m.put("sfx", t - 0.05, I.whoosh(d + 0.2, 150, 3000, True), 0.16)
            m.put("sfx", t + d * 0.9, I.thump(0.5), 0.16)
        elif kind == "circle":
            m.put("sfx", t, I.swell(d, 55, 1.0), 0.18)
            m.put("sfx", t + d * 0.8, I.thump(0.8), 0.24)
        else:  # curtain
            m.put("sfx", t - 0.05, I.whoosh(d + 0.25, 300, 9000, True), 0.16)


# ------------------------------------------------------------------ music
def music(m: Mix, v: dict):
    mu = v["music"]
    drums_amt, hats_amt, arp_amt, pad_amt, keys_amt, bright = MOODS[mu["mood"]]
    root = KEYS[mu["key"]]
    beat = 60 / mu["bpm"]
    bar = 4 * beat
    starts = [s / FPS for s in v["sceneStarts"]]
    groove_in, outro_in, end = starts[1], starts[-1], v["total"] / FPS
    nbars = int(np.ceil(end / bar)) + 1
    for b in range(nbars):
        t0 = b * bar
        if t0 > end + 0.5:
            break
        deg, tones = PROG[b % 4]
        r = root + deg
        intro, outro = t0 < groove_in - 0.05, t0 >= outro_in - 0.1
        # pad (always, warmer in intro/outro)
        env = I.adsr(bar, 0.4, 0.4, 0.8, 0.5)
        pad = I.fft_filter(sum(I.supersaw(I.midi(r + 12 + x), len(env) / SR + 0.01) for x in tones[:3]), hi=1200 + 1600 * bright)[: len(env)] * env
        m.put("music", t0, pad, 0.035 * pad_amt * (1.5 if intro or outro else 1.0), rev=0.3)
        # electric piano comping
        hits = [(0, 3.5, 0.75)] if (intro or outro) else [(0, 1.4, 0.8), (1.5, 0.9, 0.55), (3.0, 0.8, 0.5)]
        for off, ln, vel in hits:
            for j, x in enumerate(tones):
                m.put("music", t0 + off * beat + j * 0.007, I.epiano(I.midi(r + 12 + x), ln * beat, vel), 0.055 * keys_amt, pan=-0.25 + 0.16 * j, rev=0.2)
        if intro:
            m.put("drums", t0, I.kick(0.4, 0.3), 0.25)
            m.put("drums", t0 + 2 * beat, I.kick(0.4, 0.3), 0.2)
            continue
        # bass
        if not outro:
            m.put("music", t0, I.sub(I.midi(r), beat * 1.4), 0.16)
            m.put("music", t0 + 1.75 * beat, I.sub(I.midi(r), beat * 0.5), 0.13)
            m.put("music", t0 + 3 * beat, I.sub(I.midi(r + 7 if r + 7 < root + 12 else r), beat * 0.9), 0.14)
        else:
            m.put("music", t0, I.sub(I.midi(r), bar * 1.1), 0.12)
            continue
        # drums
        for q in range(4):
            tq = t0 + q * beat
            if q in (0, 2):
                m.put("drums", tq, I.kick(0.9), 0.36 * drums_amt)
            if q in (1, 3):
                m.put("drums", tq, I.clap(0.8), 0.17 * drums_amt, rev=0.12)
            for s16 in range(4):
                ts = tq + s16 * beat / 4
                if s16 == 2:
                    m.put("drums", ts, I.hat(open_=(q == 3), vel=0.9), 0.08 * hats_amt, pan=0.25)
                m.put("drums", ts, I.shaker(0.9 if s16 % 2 else 0.5), 0.05 * hats_amt, pan=-0.3)
        # arpeggio
        arp = [tones[0], tones[2], tones[1], tones[3]]
        for s16 in range(16):
            m.put("music", t0 + s16 * beat / 4, I.pluck(I.midi(r + 24 + arp[s16 % 4]), 0.3, 0.5, 0.8 if s16 % 4 == 0 else 0.5), 0.03 * arp_amt, pan=0.35 if s16 % 2 else -0.35)
    # final chord under the CTA hold
    deg, tones = PROG[0]
    fin = sum(I.epiano(I.midi(root + 12 + x), 3.0, 0.7) for x in tones) + I.epiano(I.midi(root + 24), 3.0, 0.6)
    m.put("music", end - 3.2, fin, 0.06, rev=0.5)
    return root


# ------------------------------------------------------------------ voice processing
def read_wav(p: Path) -> np.ndarray:
    with wave.open(str(p)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16) / 32768
    return x.astype(np.float64)


def moving(x: np.ndarray, n: int) -> np.ndarray:
    c = np.cumsum(np.concatenate([[0.0], x]))
    out = (c[n:] - c[:-n]) / n
    return np.concatenate([np.full(n - 1, out[0]), out])


def voice_chain(x: np.ndarray) -> np.ndarray:
    n = len(x)
    nfft = 1 << (n - 1).bit_length()
    X = np.fft.rfft(x, nfft)
    f = np.fft.rfftfreq(nfft, 1 / SR)
    g = 1 / np.sqrt(1 + (85 / np.maximum(f, 1)) ** 8)
    bell = lambda fc, db, q: 10 ** (db / 20 * np.exp(-0.5 * (np.log2(np.maximum(f, 1) / fc) * q) ** 2))
    g *= bell(300, -2.5, 1.6) * bell(4000, 2.5, 1.0) * bell(11000, 1.5, 0.8)
    x = np.fft.irfft(X * g, nfft)[:n]
    rms = np.sqrt(moving(x**2, int(0.02 * SR)) + 1e-12)
    db = 20 * np.log10(rms)
    gr = np.where(db > -22, (-22 - db) * (1 - 1 / 3), 0.0)
    x = x * 10 ** (moving(gr, int(0.05 * SR)) / 20)
    return x * 0.25 / (np.sqrt(np.mean(x[np.abs(x) > 0.01] ** 2)) + 1e-9)


def reverb(x: np.ndarray, seconds=1.8) -> np.ndarray:
    rng = np.random.default_rng(3)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1) * np.exp(-t * 3.4)[:, None]
    ir = I.fft_filter(ir, lo=180, hi=5500)
    ir /= np.sqrt(np.sum(ir**2, 0))
    L = len(x) + n
    nfft = 1 << (L - 1).bit_length()
    return np.stack([np.fft.irfft(np.fft.rfft(x[:, c], nfft) * np.fft.rfft(ir[:, c], nfft), nfft)[: len(x)] for c in range(2)], 1)


def render(slug: str):
    v = DATA["videos"][slug]
    dur = v["total"] / FPS
    m = Mix(dur)
    root = music(m, v)
    counters: dict = {}
    for e in v["events"]:
        sfx(m, e, root, counters)
    for ln in v["voice"]:
        x = voice_chain(read_wav(HERE / "audio" / ln["file"]))
        m.put("voice", ln["at"], x, 1.0, rev=0.04)

    # sidechain: music & drums dip under the narrator, sfx a little
    env = moving(np.abs(m.bus["voice"].mean(1)), int(0.03 * SR))
    env = np.clip(env / (np.percentile(env[env > 1e-4], 95) + 1e-9), 0, 1)
    blk = int(0.01 * SR)
    nb = len(env) // blk + 1
    eb = np.array([env[k * blk : (k + 1) * blk].max(initial=0) for k in range(nb)])
    sm = np.zeros(nb)
    for k in range(1, nb):
        sm[k] = eb[k] if eb[k] > sm[k - 1] else sm[k - 1] + (eb[k] - sm[k - 1]) * 0.07
    duck = np.repeat(sm, blk)[: m.n]
    music_gain = (1 - 0.6 * duck)[:, None]
    sfx_gain = (1 - 0.25 * duck)[:, None]

    wet = reverb(m.bus["rev"])
    mix = (m.bus["music"] + m.bus["drums"]) * music_gain + m.bus["sfx"] * sfx_gain + m.bus["voice"] + wet * 0.3
    end = int(dur * SR)
    mix = mix[:end]
    fade = int(1.2 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.5
    mix = np.where(np.abs(mix) > 0.85, np.sign(mix) * (0.85 + 0.15 * np.tanh((np.abs(mix) - 0.85) / 0.15)), mix)
    mix /= np.max(np.abs(mix)) / 0.89

    out = HERE / "audio" / slug / "mix.wav"
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"{slug}: {dur:.1f}s · {len(v['events'])} efeitos · {len(v['voice'])} falas → {out.relative_to(HERE)}")


if __name__ == "__main__":
    for slug in sys.argv[1:] or list(DATA["videos"]):
        render(slug)
