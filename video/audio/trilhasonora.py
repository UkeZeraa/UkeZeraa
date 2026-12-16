#!/usr/bin/env python3
"""trilhasonora.py — trilha sonora da versão pro, 100% código (só numpy).

Todo som é sintetizado aqui e posicionado a partir de `remotion/src/pro/cues.json`,
o mesmo arquivo de onde as cenas do Remotion leem os seus quadros. Assim, cada
animação do vídeo tem o seu som no quadro certo: tecla digitada, mensagem
enviada, bolha recebida, chip tocado, check desenhado, transição etc.

Saída: audio/trilhasonora.wav (48 kHz, estéreo, 24-bit)

Cadeia: síntese (FM e-piano, Karplus-Strong, supersaw, bateria 808) → barramentos
(drums, bass, keys, pad, pluck, sfx, ui) → automação por seção → sidechain do bumbo
→ reverb/delay em envio → compressor de barramento → limitador.
"""
from __future__ import annotations

import json
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CUES = json.loads((HERE.parent / "remotion/src/pro/cues.json").read_text())

SR = 48_000
FPS = CUES["fps"]
HOOK = CUES["hookDur"]
T = CUES["T"]
SCENES = CUES["scenes"]
MAIN_FRAMES = sum(SCENES) - T * (len(SCENES) - 1)
DUR = HOOK + MAIN_FRAMES / FPS
N = int(DUR * SR) + SR
RNG = np.random.default_rng(20261216)

# scene start (main frames) and absolute-time helpers
STARTS = [sum(SCENES[:i]) - T * i for i in range(len(SCENES))]


def at(scene: int, frame: float) -> float:
    """Absolute seconds of a local frame inside scene (0-based, pro cut)."""
    return HOOK + (STARTS[scene] + frame) / FPS


# ============================================================ DSP basics
def secs(x: float) -> int:
    return max(1, int(x * SR))


def tvec(n: int) -> np.ndarray:
    return np.arange(n) / SR


def adsr(dur: float, a=0.005, d=0.1, s=0.7, r=0.2) -> np.ndarray:
    na, nd, nr = secs(a), secs(d), secs(r)
    ns = max(0, secs(dur) - na - nd)
    return np.concatenate([
        np.linspace(0, 1, na, endpoint=False),
        np.linspace(1, s, nd, endpoint=False),
        np.full(ns, s),
        np.linspace(s, 0, nr),
    ])


def expdec(n: int, tau: float) -> np.ndarray:
    return np.exp(-tvec(n) / tau)


def fft_filter(x: np.ndarray, lo: float | None = None, hi: float | None = None, order=4) -> np.ndarray:
    """Zero-phase band filter with Butterworth-like magnitude (no scipy needed)."""
    if x.ndim == 2:
        return np.stack([fft_filter(x[:, c], lo, hi, order) for c in range(x.shape[1])], 1)
    n = len(x)
    nfft = 1 << (n - 1).bit_length()
    X = np.fft.rfft(x, nfft)
    f = np.fft.rfftfreq(nfft, 1 / SR)
    g = np.ones_like(f)
    if hi:
        g *= 1 / np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(X * g, nfft)[:n]


def sweep_lowpass(x: np.ndarray, c0: float, c1: float, block=2048) -> np.ndarray:
    """Time-varying low-pass (log sweep c0→c1) via windowed overlap-add."""
    hop = block // 2
    win = np.hanning(block)
    out = np.zeros(len(x) + block)
    pad = np.concatenate([x, np.zeros(block)])
    nblocks = max(1, len(x) // hop)
    f = np.fft.rfftfreq(block, 1 / SR)
    for b in range(nblocks):
        k = b / max(1, nblocks - 1)
        c = c0 * (c1 / c0) ** k
        seg = pad[b * hop : b * hop + block] * win
        g = 1 / np.sqrt(1 + (f / c) ** 8)
        out[b * hop : b * hop + block] += np.fft.irfft(np.fft.rfft(seg) * g, block)
    return out[: len(x)]


def sat(x: np.ndarray, drive=1.5) -> np.ndarray:
    return np.tanh(x * drive) / np.tanh(drive)


def midi(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def noise(n: int) -> np.ndarray:
    return RNG.standard_normal(n)


# ============================================================ instruments
def epiano(freq: float, dur: float, vel=0.8) -> np.ndarray:
    """DX-style electric piano: FM body (1:1) with a decaying index plus a tine (14:1)."""
    n = secs(dur + 1.4)
    t = tvec(n)
    index = 1.6 * vel * np.exp(-t * 2.8) + 0.25
    body = np.sin(2 * np.pi * freq * t + index * np.sin(2 * np.pi * freq * t))
    tine = np.zeros(n)
    if freq * 14 < SR / 2.5:
        tine = 0.22 * vel * np.sin(2 * np.pi * freq * 14 * t) * np.exp(-t * 22)
    amp = np.concatenate([adsr(dur, 0.003, 0.4, 0.55, 1.2)])[:n]
    amp = np.pad(amp, (0, n - len(amp)))
    return (body + tine) * amp * np.exp(-t * 0.6) * vel


def fm_bell(freq: float, dur=1.2, ratio=3.5, index=3.0, vel=1.0) -> np.ndarray:
    n = secs(dur)
    t = tvec(n)
    i = index * np.exp(-t * 6)
    return np.sin(2 * np.pi * freq * t + i * np.sin(2 * np.pi * freq * ratio * t)) * np.exp(-t * 4.5) * vel


def pluck(freq: float, dur=0.6, bright=0.55, vel=1.0) -> np.ndarray:
    """Karplus-Strong string."""
    n = secs(dur)
    period = max(2, int(SR / freq))
    buf = fft_filter(noise(period), hi=2000 + 8000 * bright)
    out = np.empty(n)
    decay = 0.996
    for i in range(n):
        j = i % period
        out[i] = buf[j]
        buf[j] = decay * 0.5 * (buf[j] + buf[(j + 1) % period])
    out *= np.linspace(1, 0, n) ** 0.5
    return out / (np.max(np.abs(out)) + 1e-9) * vel


def supersaw(freq: float, dur: float, voices=5, detune=0.12) -> np.ndarray:
    n = secs(dur)
    t = tvec(n)
    out = np.zeros(n)
    for v in range(voices):
        d = (v - (voices - 1) / 2) / ((voices - 1) / 2) * detune  # semitones
        f = freq * 2 ** (d / 12)
        ph = RNG.random() * 2 * np.pi
        k = 1
        while k * f < 9000 and k <= 30:
            out += np.sin(2 * np.pi * k * f * t + ph * k) / k
            k += 1
    return out / voices


def kick(vel=1.0, punch=1.0) -> np.ndarray:
    n = secs(0.5)
    t = tvec(n)
    f = 46 + 110 * punch * np.exp(-t * 35)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5)
    click = fft_filter(noise(n), lo=1500) * np.exp(-t * 400) * 0.25
    return sat(body + click, 1.6) * vel


def clap(vel=1.0) -> np.ndarray:
    n = secs(0.4)
    t = tvec(n)
    nz = fft_filter(noise(n), lo=900, hi=4000)
    env = np.zeros(n)
    for k, off in enumerate((0, 0.009, 0.018)):
        i = secs(off)
        env[i:] += np.exp(-(t[: n - i]) * 180) * (0.8 if k < 2 else 1)
    env += np.exp(-t * 14) * 0.35
    return nz * env * 0.6 * vel


def hat(open_=False, vel=1.0) -> np.ndarray:
    """808 hat: six detuned square partials, high-passed."""
    n = secs(0.35 if open_ else 0.07)
    t = tvec(n)
    x = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (205.3, 304.4, 369.6, 522.7, 540.0, 800.0)) / 6
    x = fft_filter(x + 0.4 * noise(n), lo=7000)
    return x * np.exp(-t * (9 if open_ else 70)) * vel


def shaker(vel=1.0) -> np.ndarray:
    n = secs(0.09)
    t = tvec(n)
    return fft_filter(noise(n), lo=5000, hi=12000) * np.sin(np.pi * t / t[-1]) ** 2 * 0.5 * vel


def sub(freq: float, dur: float, vel=1.0) -> np.ndarray:
    n = secs(dur)
    t = tvec(n)
    x = np.sin(2 * np.pi * freq * t) + 0.18 * np.sin(4 * np.pi * freq * t)
    return sat(x * adsr(dur - 0.04, 0.008, 0.1, 0.85, 0.04)[:n], 1.3) * vel


# ---------------------------------------------------------------- UI / foley sounds
def key_tap(vel=1.0, tone=1.0) -> np.ndarray:
    n = secs(0.045)
    t = tvec(n)
    click = fft_filter(noise(n), lo=1800 * tone, hi=6500) * np.exp(-t * 260)
    thock = np.sin(2 * np.pi * 220 * tone * t) * np.exp(-t * 120) * 0.4
    return (click + thock) * vel


def bloop(f0=500, f1=900, dur=0.14, vel=1.0) -> np.ndarray:
    n = secs(dur)
    t = tvec(n)
    f = f0 + (f1 - f0) * (1 - np.exp(-t * 40))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.minimum(t / dur, 1)) ** 0.6 * np.exp(-t * 14) * vel


def soft_click(vel=1.0) -> np.ndarray:
    n = secs(0.03)
    t = tvec(n)
    return (fft_filter(noise(n), lo=2500) * np.exp(-t * 500) + np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 300) * 0.5) * vel


def whoosh(dur=0.5, lo=300, hi=6000, up=True, vel=1.0) -> np.ndarray:
    n = secs(dur)
    x = noise(n)
    k = np.linspace(0, 1, n)
    y = sweep_lowpass(fft_filter(x, lo=lo), hi * 0.08 if up else hi, hi if up else hi * 0.08)
    shape = np.sin(np.pi * k) ** 1.6
    return y * shape * vel


def swell(dur=1.0, f0=110, vel=1.0) -> np.ndarray:
    n = secs(dur)
    t = tvec(n)
    x = np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * f0 * 1.5 * t)
    return x * (t / dur) ** 2 * np.exp(-np.maximum(0, t - dur * 0.9) * 30) * vel


def riser(dur=1.0, vel=1.0) -> np.ndarray:
    n = secs(dur)
    k = np.linspace(0, 1, n)
    nz = sweep_lowpass(fft_filter(noise(n), lo=400), 400, 12000) * k**2
    f = 180 * 2 ** (k * 2.5)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 * k**1.5
    return (nz * 0.7 + tone) * vel


def reverse_crash(dur=0.9, vel=1.0) -> np.ndarray:
    n = secs(dur)
    x = fft_filter(noise(n), lo=3000) * np.exp(-tvec(n) * 3.2)
    return x[::-1] * vel


def crash(vel=1.0) -> np.ndarray:
    n = secs(2.2)
    return fft_filter(noise(n), lo=2500, hi=14000) * np.exp(-tvec(n) * 2.2) * vel


def thump(vel=1.0) -> np.ndarray:
    n = secs(0.6)
    t = tvec(n)
    return np.sin(2 * np.pi * (40 + 60 * np.exp(-t * 18)) * t) * np.exp(-t * 7) * vel


def haptic(vel=1.0) -> np.ndarray:
    """Phone vibration: a 160 Hz buzz with an amplitude flutter."""
    n = secs(0.18)
    t = tvec(n)
    buzz = np.sign(np.sin(2 * np.pi * 160 * t)) * 0.5 + np.sin(2 * np.pi * 160 * t) * 0.5
    return fft_filter(buzz, hi=900) * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * t)) * np.sin(np.pi * t / t[-1]) * vel


def shimmer(freq=1568, vel=1.0) -> np.ndarray:
    out = np.zeros(secs(0.9))
    for k, m in enumerate((0, 7, 12, 16)):
        b = fm_bell(freq * 2 ** (m / 12), 0.7, ratio=2.0, index=1.2, vel=0.35)
        i = secs(k * 0.035)
        out[i : i + len(b)] += b[: len(out) - i]
    return out * vel


# ============================================================ buses
BUSES = {k: np.zeros((N, 2)) for k in ("drums", "drums_lp_src", "bass", "keys", "pad", "pluck", "arp", "sfx", "ui")}
REV_SEND = np.zeros((N, 2))
DLY_SEND = np.zeros((N, 2))


def put(bus: str, t: float, sig: np.ndarray, gain=1.0, pan=0.0, rev=0.0, dly=0.0) -> None:
    """Place a mono (or stereo) signal on a bus at time t (equal-power pan)."""
    i = int(round(t * SR))
    if i >= N or i + len(sig) <= 0:
        return
    if i < 0:
        sig, i = sig[-i:], 0
    sig = sig[: N - i]
    if sig.ndim == 1:
        th = (pan + 1) * np.pi / 4
        st = np.stack([sig * np.cos(th), sig * np.sin(th)], 1) * np.sqrt(2)
    else:
        st = sig
    st = st * gain
    BUSES[bus][i : i + len(st)] += st
    if rev:
        REV_SEND[i : i + len(st)] += st * rev
    if dly:
        DLY_SEND[i : i + len(st)] += st * dly


# ============================================================ harmony & grid
BPM = 110
BEAT = 60 / BPM
BAR = 4 * BEAT
# F major colour: Fmaj9 – Am7 – Dm9 – Bbmaj9
CHORDS = [
    (41, [57, 60, 64, 67]),  # F  : A C E G
    (45, [55, 60, 64, 67]),  # Am : G C E G
    (38, [57, 60, 62, 65]),  # Dm : A C D F
    (46, [57, 60, 62, 65]),  # Bb : A C D F
]
PENTA = [65, 67, 69, 72, 74, 77, 79, 81, 84, 86]  # F major pentatonic, for UI notes


def chord_at(t: float):
    b = int(max(0, t - HOOK) // BAR)
    return CHORDS[b % 4]


# ============================================================ automation curves
def curve(points: list[tuple[float, float]]) -> np.ndarray:
    xs = np.array([p[0] for p in points]) * SR
    ys = np.array([p[1] for p in points])
    return np.interp(np.arange(N), xs, ys)


P2_IN, P3_IN, P6_IN = at(1, 0), at(2, 0), at(5, 0)
# drums: full in P1, filtered in the chat demo (room for the UI sounds), full again, out for the outro
DRUM_FULL = curve([(0, 0), (HOOK - 0.01, 0), (HOOK, 1), (P2_IN, 1), (P2_IN + 0.4, 0), (P3_IN - 0.3, 0), (P3_IN + 0.1, 1), (P6_IN, 1), (P6_IN + 0.3, 0), (DUR, 0)])
DRUM_LP = curve([(0, 0), (P2_IN, 0), (P2_IN + 0.4, 1), (P3_IN - 0.3, 1), (P3_IN + 0.1, 0), (DUR, 0)])
HATS_ON = curve([(0, 0), (HOOK, 1), (P2_IN, 1), (P2_IN + 0.2, 0), (P3_IN, 0), (P3_IN + 0.1, 1), (P6_IN, 1), (P6_IN + 0.2, 0), (DUR, 0)])
PLUCK_ON = curve([(0, 0), (P3_IN, 0), (P3_IN + 1.0, 1), (P6_IN, 1), (P6_IN + 0.5, 0), (DUR, 0)])

# ============================================================ MUSIC — hook (0 .. 6.5 s)
# clock tick on the beat, heartbeat sub on 1 and 3
for i in range(int(HOOK / BEAT)):
    put("sfx", i * BEAT, key_tap(0.5, 1.6), 0.45, pan=0.3)
    if i % 2 == 0:
        put("sfx", i * BEAT, kick(0.35, 0.3), 0.5)

# pad: tense Dm(add9) that darkens on the lost customer, blooms to Fmaj9 on "sozinho?"
hk = CUES["hook"]
pad_a = sum(supersaw(midi(m), hk["sozinho"] + 0.3) for m in (50, 57, 60, 64))
pad_a = sweep_lowpass(pad_a, 350, 1400) * np.linspace(0, 1, len(pad_a)) ** 0.6
pad_a[-secs(0.3):] *= np.linspace(1, 0, secs(0.3))
put("pad", 0.0, pad_a, 0.06, rev=0.4)
pad_b = sum(supersaw(midi(m), HOOK - hk["sozinho"] + 0.2) for m in (53, 57, 60, 64, 67))
pad_b = sweep_lowpass(pad_b, 900, 5000) * np.minimum(1, np.linspace(0, 4, len(pad_b)))
put("pad", hk["sozinho"], pad_b, 0.07, rev=0.5)

# ============================================================ MUSIC — main groove
bars = int(np.ceil((DUR - HOOK) / BAR))
for b in range(bars):
    t0 = HOOK + b * BAR
    root, notes = CHORDS[b % 4]
    outro = t0 >= P6_IN - 0.05
    # e-piano comping: on 1, the "and" of 2, and 4 (whole notes in the outro)
    hits = [(0, 1.4, 0.85)] if outro else [(0, 1.3, 0.8), (1.5, 0.9, 0.6), (3.0, 0.8, 0.5)]
    for off, length, vel in hits:
        for k, m in enumerate(notes):
            put("keys", t0 + off * BEAT + k * 0.006, epiano(midi(m), length * BEAT * (3 if outro else 1), vel), 0.11, pan=-0.25 + k * 0.16, rev=0.25, dly=0.06)
    # bass: root on 1, octave pickup, approach note
    if not outro:
        put("bass", t0, sub(midi(root - 12), BEAT * 1.4), 0.42)
        put("bass", t0 + 1.75 * BEAT, sub(midi(root - 12), BEAT * 0.5), 0.36)
        put("bass", t0 + 2.5 * BEAT, sub(midi(root), BEAT * 0.45), 0.28)
        put("bass", t0 + 3.0 * BEAT, sub(midi(root - 12), BEAT * 0.9), 0.38)
    else:
        put("bass", t0, sub(midi(root - 12), BAR * 1.2), 0.36)
    # drums (always written; section curves decide what is heard)
    for q in range(4):
        tq = t0 + q * BEAT
        if q in (0, 2):
            put("drums_lp_src", tq, kick(0.95), 0.6)
        if q == 1:
            put("drums_lp_src", tq + 0.75 * BEAT, kick(0.55, 0.7), 0.5)
        if q in (1, 3):
            put("drums_lp_src", tq, clap(0.9), 0.36, rev=0.12)
        for s16 in range(4):
            ts = tq + s16 * BEAT / 4
            if s16 == 2:
                put("drums", ts, hat(open_=(q == 3), vel=0.9), 0.17, pan=0.25)
            put("drums", ts, shaker(0.9 if s16 % 2 else 0.5), 0.10, pan=-0.3)
    # pluck arpeggio (heard in P3–P5)
    arp = [notes[0] + 12, notes[2] + 12, notes[1] + 12, notes[3] + 12]
    for s16 in range(16):
        put("arp", t0 + s16 * BEAT / 4, pluck(midi(arp[s16 % 4]), 0.35, 0.5, 0.8 if s16 % 4 == 0 else 0.55), 0.07, pan=0.35 if s16 % 2 else -0.35, dly=0.18)

# warm pad bed under the chat demo and the closing (space for the UI sounds / the CTA)
for b in range(bars):
    t0 = HOOK + b * BAR
    if (P2_IN - 0.2 <= t0 < P3_IN - 0.5) or t0 >= P6_IN - 0.5:
        _, notes = CHORDS[b % 4]
        env = adsr(BAR, 0.35, 0.3, 0.8, 0.4)
        pd = fft_filter(sum(supersaw(midi(m), len(env) / SR + 0.01) for m in notes), hi=1800)[: len(env)] * env
        put("pad", t0, pd, 0.05, rev=0.3)

# downbeat at 6.5 s: crash + sub drop
put("sfx", HOOK, crash(0.8), 0.14, rev=0.3)
put("sfx", HOOK, thump(1.0), 0.5)

# final resolve: long Fmaj9 under the CTA hold
end_chord = sum(epiano(midi(m), 3.0, 0.7) for m in (53, 57, 60, 64, 67, 72))
put("keys", DUR - 3.4, end_chord, 0.08, rev=0.5)

# ============================================================ SFX — hook (synced to the GSAP timeline)
for k, t in enumerate(hk["notifs"]):
    put("ui", t, fm_bell(midi(PENTA[k + 2]), 0.9, 3.5, 2.6, 0.9), 0.16, pan=-0.15, rev=0.2)
    put("ui", t + 0.08, fm_bell(midi(PENTA[k + 4]), 0.7, 3.5, 2.0, 0.7), 0.10, pan=-0.15, rev=0.2)
    put("ui", t + 0.12, haptic(1.0), 0.22)  # card buzz (the x-wiggle)
    put("ui", t + 0.12, key_tap(0.5, 2.2), 0.12, pan=0.55)  # counter roll
put("sfx", hk["push"], swell(1.0, 55, 1.0), 0.28)  # camera push on the lost customer
put("ui", hk["tag"], fm_bell(midi(76), 0.5, 2.0, 1.5) + np.pad(fm_bell(midi(72), 0.5, 2.0, 1.5), (secs(0.11), 0))[: secs(0.5)], 0.12, rev=0.3)
put("sfx", hk["swapOut"], whoosh(0.45, 400, 5000, True, 1.0), 0.16, pan=-0.2)
for t in hk["h2Words"]:
    put("ui", t, key_tap(0.55, 1.2), 0.18)
for i in range(8):  # "sozinho?" letters: a harp glissando, one note per letter
    put("pluck", hk["sozinho"] + i * 0.04, pluck(midi(PENTA[i + 1]), 0.9, 0.7, 0.8), 0.13, pan=-0.4 + i * 0.1, rev=0.35)
put("ui", hk["typing"], bloop(420, 760, 0.16), 0.22, rev=0.2)
for c in range(4):  # the typing bubble's dots, one blip per bounce
    for i in range(3):
        put("ui", 4.5 + c * 0.24 + i * 0.07, bloop(900 + i * 120, 1100 + i * 120, 0.06, 0.6), 0.06, pan=-0.3 + i * 0.1)
put("sfx", hk["exit"], whoosh(0.55, 200, 3500, False, 1.0), 0.18)
put("sfx", hk["disc"], riser(hk["discEnd"] - hk["disc"] + 0.15, 1.0), 0.24)
put("sfx", HOOK - 0.9, reverse_crash(0.9, 1.0), 0.12)

# ============================================================ SFX — main scenes
# P1 title
p1 = CUES["p1"]
for i, f in enumerate(p1["lines"]):
    root, notes = chord_at(at(0, f))
    stab = sum(epiano(midi(m + 12), 0.25, 0.9) for m in notes[:3])
    put("keys", at(0, f), stab, 0.09, pan=-0.2 + i * 0.2, rev=0.2)
    put("sfx", at(0, f), thump(0.5), 0.18)
for f in p1["icons"]:
    put("ui", at(0, f), whoosh(0.28, 1500, 7000, True, 0.8), 0.08, pan=0.5)  # pen stroke
put("sfx", at(0, p1["sweep"]), whoosh(0.5, 800, 9000, True, 1.0), 0.10, pan=0.0)
r0, r1 = p1["ring"]
for k in range(12):  # the 24 h ring draws: one rising note per "hour pair"
    put("pluck", at(0, r0 + (r1 - r0) * k / 12), pluck(midi(PENTA[k % 10] + (12 if k >= 10 else 0)), 0.4, 0.6, 0.7), 0.06, pan=-0.5 + k / 11, dly=0.15)
put("ui", at(0, r1), fm_bell(midi(84), 1.0, 2.0, 1.4), 0.12, rev=0.3)

# P2 chat demo
p2 = CUES["p2"]
msg1 = "Oi! Tem horário amanhã?"
a, b = p2["type1"]
for k in range(len(msg1)):
    if msg1[k] == " ":
        continue
    put("ui", at(1, a + (b - a) * k / len(msg1)), key_tap(0.8, 0.9 + 0.25 * ((k * 7) % 5) / 5), 0.22, pan=-0.1)
put("ui", at(1, p2["send1"]), whoosh(0.22, 1200, 8000, True, 1.0), 0.14, pan=0.3)
put("ui", at(1, p2["bubble1"]), bloop(500, 980, 0.12), 0.24, pan=0.3)


def typing_blips(a: int, b: int) -> None:
    # dots peak when ((f-a)/30)*4π - i*0.9 = π/2 + 2πk
    for i in range(3):
        k = 0
        while True:
            fr = a + 30 * (0.125 + i * 0.9 / (4 * np.pi) + 0.5 * k)
            if fr >= b:
                break
            put("ui", at(1, fr), bloop(760 + i * 90, 900 + i * 90, 0.05, 0.5), 0.05, pan=-0.35)
            k += 1


typing_blips(*p2["aiTyping1"])
put("ui", at(1, p2["ai1"]), fm_bell(midi(77), 0.8, 3.0, 2.2) * 0.9, 0.16, pan=-0.35, rev=0.2)
for i, f in enumerate(p2["chips"]):
    put("ui", at(1, f), pluck(midi(PENTA[3 + i]), 0.35, 0.8, 0.8), 0.12, pan=-0.3 + i * 0.15)
put("ui", at(1, p2["tapChip"]), soft_click(1.0), 0.30)
put("ui", at(1, p2["tapChip"]), shimmer(1396, 0.6), 0.08, rev=0.3)
put("ui", at(1, p2["bubble2"]), bloop(520, 1000, 0.12), 0.24, pan=0.3)
typing_blips(*p2["aiTyping2"])
put("ui", at(1, p2["ai2"]), fm_bell(midi(81), 0.8, 3.0, 2.2), 0.16, pan=-0.35, rev=0.2)
put("sfx", at(1, p2["punch"][0]), swell(0.45, 82, 1.0), 0.20)
put("sfx", at(1, p2["swap"]), whoosh(0.4, 400, 5000, True, 1.0), 0.13)
put("sfx", at(1, p2["card"]), whoosh(0.45, 300, 4500, False, 1.0), 0.16, pan=0.5)
n_fill = secs(0.3)
tf = tvec(n_fill)
gliss = np.sin(2 * np.pi * np.cumsum(midi(72) * 2 ** (tf / tf[-1])) / SR) * np.sin(np.pi * tf / tf[-1])
put("ui", at(1, p2["slotFill"]), gliss, 0.07, pan=0.5, rev=0.2)
put("ui", at(1, p2["check"]), shimmer(1568, 1.0), 0.13, pan=0.5, rev=0.3)
for k in range(8):
    put("ui", at(1, p2["bar"][0] + k * (p2["bar"][1] - p2["bar"][0]) / 8), key_tap(0.35, 2.4), 0.08, pan=0.5)
bell = fm_bell(midi(88), 1.2, 1.41, 3.0) * (1 + 0.5 * np.sin(2 * np.pi * 12 * tvec(secs(1.2))))
put("ui", at(1, p2["bell"]), bell, 0.08, pan=0.55, rev=0.3)

# P3 how it works
p3 = CUES["p3"]
for f in p3["title"]:
    put("ui", at(2, f), key_tap(0.5, 1.3), 0.14)
for i, f in enumerate(p3["rows"]):
    put("pluck", at(2, f), pluck(midi(PENTA[2 + i * 2]), 0.6, 0.7, 0.9), 0.14, pan=-0.3, rev=0.25)
    put("ui", at(2, f), whoosh(0.25, 1500, 7000, True, 0.7), 0.06, pan=-0.4)
for i, f in enumerate(p3["chips"] + [p3["chips"][1] + 4]):
    put("ui", at(2, f), bloop(700 + i * 120, 900 + i * 120, 0.08), 0.10, pan=0.2)
put("sfx", at(2, p3["handoff"]), whoosh(0.5, 150, 2500, True, 1.0), 0.18)
put("ui", at(2, p3["toggle"]), soft_click(1.0), 0.32)
put("ui", at(2, p3["toggle"]) + 0.03, fm_bell(midi(79), 0.5, 2.0, 1.2) + np.pad(fm_bell(midi(72), 0.5, 2.0, 1.2), (secs(0.09), 0))[: secs(0.5)], 0.10, rev=0.25)

# P4 services
p4 = CUES["p4"]
for f in p4["title"]:
    put("ui", at(3, f), key_tap(0.5, 1.3), 0.14)
root, notes = chord_at(at(3, p4["cards"][0]))
for i, f in enumerate(p4["cards"]):
    put("pluck", at(3, f), pluck(midi(notes[i] + 12), 0.7, 0.6, 0.9), 0.13, pan=-0.3 if i % 2 == 0 else 0.3, rev=0.25)
    put("sfx", at(3, f), thump(0.4), 0.12)
fr = p4["flowPulse"]
k = 0
while fr < SCENES[3]:
    put("ui", at(3, fr), bloop(600 + (k % 3) * 150, 700 + (k % 3) * 150, 0.05, 0.7), 0.05, pan=0.4)
    fr += 18
    k += 1
for i in range(5):
    put("ui", at(3, p4["bars"] + i * 3), key_tap(0.4, 1.6 + i * 0.25), 0.08, pan=-0.4)
put("ui", at(3, p4["siteClick"]), soft_click(0.9), 0.22, pan=0.4)
put("ui", at(3, p4["siteClick"]), shimmer(2093, 0.5), 0.05, pan=0.4, rev=0.3)


# P5 proof — the counter ticks once per integer, with the same easing the scene uses
def bezier_ease(x1, y1, x2, y2):
    ts = np.linspace(0, 1, 2001)
    bx = 3 * (1 - ts) ** 2 * ts * x1 + 3 * (1 - ts) * ts**2 * x2 + ts**3
    by = 3 * (1 - ts) ** 2 * ts * y1 + 3 * (1 - ts) * ts**2 * y2 + ts**3
    return lambda p: np.interp(p, bx, by)


ease_out = bezier_ease(0.16, 1, 0.3, 1)
p5 = CUES["p5"]
c0, c1 = p5["count"]
last = 0
for fr in np.arange(c0, c1 + 0.01, 0.25):
    v = int(round(ease_out((fr - c0) / (c1 - c0)) * 24))
    if v != last:
        put("ui", at(4, fr), key_tap(0.45, 1.2 + v * 0.05), 0.12, pan=-0.2)
        last = v
put("sfx", at(4, p5["slash"]), thump(0.8), 0.28)
put("ui", at(4, p5["slash"]), shimmer(1396, 0.9), 0.10, rev=0.35)
put("sfx", at(4, p5["line"][0]), whoosh(0.8, 600, 8000, True, 0.8), 0.07)
for f in p5["text"]:
    put("ui", at(4, f), key_tap(0.45, 1.3), 0.12)
for i, f in enumerate(p5["ticks"]):
    put("pluck", at(4, f), pluck(midi(PENTA[i + 2]), 0.45, 0.75, 0.85), 0.11, pan=-0.6 + i * 0.2, dly=0.15)

# P6 call to action
p6 = CUES["p6"]
for f in p6["title"]:
    put("ui", at(5, f), key_tap(0.5, 1.2), 0.14)
put("sfx", at(5, p6["line"][0]), whoosh(0.8, 600, 7000, True, 0.8), 0.07)
for i in range(len("Kaique Pires")):
    put("ui", at(5, p6["name"] + i * 0.8), key_tap(0.25, 1.8 + i * 0.05), 0.05, pan=-0.3 + i * 0.05)
put("ui", at(5, p6["button"]), bloop(400, 820, 0.18), 0.22, rev=0.2)
put("sfx", at(5, p6["cursor"][0]), whoosh(0.45, 800, 6000, False, 0.6), 0.06, pan=0.6)
put("ui", at(5, p6["click"]), soft_click(1.0), 0.32)
put("ui", at(5, p6["click"]), shimmer(1568, 0.8), 0.10, rev=0.35)
put("ui", at(5, p6["comment"]), bloop(500, 900, 0.14), 0.18)
for f in p6["typeIA"]:
    put("ui", at(5, f), key_tap(0.8, 1.0), 0.22)
put("ui", at(5, p6["sendComment"]), whoosh(0.22, 1200, 8000, True, 1.0), 0.12)
put("ui", at(5, p6["sendComment"]) + 0.05, shimmer(1760, 1.0), 0.13, rev=0.4)

# ============================================================ transitions (each style its own sound)
for i, kind in enumerate(["curtain", "pushIn", "slide", "cover", "circle"]):
    t0 = HOOK + STARTS[i + 1] / FPS
    dur = T / FPS
    if kind == "curtain":
        put("sfx", t0 - 0.05, whoosh(dur + 0.25, 300, 9000, True, 1.0), 0.20)
    elif kind == "pushIn":
        put("sfx", t0 - 0.1, reverse_crash(dur, 1.0), 0.10)
        put("sfx", t0 + dur * 0.6, thump(0.6), 0.22)
    elif kind == "slide":  # stereo pan left → right
        w = whoosh(dur + 0.2, 300, 6000, True, 1.0)
        pan = np.linspace(-1, 1, len(w))
        st = np.stack([w * np.cos((pan + 1) * np.pi / 4), w * np.sin((pan + 1) * np.pi / 4)], 1) * np.sqrt(2)
        put("sfx", t0 - 0.05, st, 0.20)
    elif kind == "cover":
        put("sfx", t0 - 0.05, whoosh(dur + 0.2, 150, 3000, True, 1.0), 0.20)
        put("sfx", t0 + dur * 0.9, thump(0.5), 0.18)
    elif kind == "circle":
        put("sfx", t0, swell(dur, 49, 1.0), 0.22)
        put("sfx", t0 + dur * 0.8, thump(0.9), 0.30)

# ============================================================ effects: reverb + ping-pong delay
def make_ir(seconds=2.4, damp=5000, predelay=0.022) -> np.ndarray:
    n = secs(seconds)
    t = tvec(n)
    ir = np.stack([noise(n), noise(n)], 1) * np.exp(-t * 3.1)[:, None]
    ir = fft_filter(ir, lo=180, hi=damp)
    ir = np.concatenate([np.zeros((secs(predelay), 2)), ir])
    return ir / np.sqrt(np.sum(ir**2, 0))


def convolve(x: np.ndarray, ir: np.ndarray) -> np.ndarray:
    n = len(x) + len(ir)
    nfft = 1 << (n - 1).bit_length()
    out = np.stack([np.fft.irfft(np.fft.rfft(x[:, c], nfft) * np.fft.rfft(ir[:, c], nfft), nfft)[: len(x)] for c in range(2)], 1)
    return out


def pingpong(x: np.ndarray, delay=BEAT * 0.75, fb=0.38, taps=5) -> np.ndarray:
    out = np.zeros_like(x)
    d = secs(delay)
    mono = x.mean(1)
    for k in range(1, taps + 1):
        g = fb ** (k - 1)
        ch = (k - 1) % 2
        seg = fft_filter(mono[: N - d * k], lo=300, hi=6000 - 700 * k)
        out[d * k :, ch] += seg * g
    return out


# drums: blend full vs low-passed (chat demo) according to the section curves
drums_src = BUSES["drums_lp_src"]
drums_lp = fft_filter(drums_src, hi=650)
BUSES["drums"] = BUSES["drums"] * HATS_ON[:, None] + drums_src * DRUM_FULL[:, None] + drums_lp * DRUM_LP[:, None] * 0.9
BUSES["arp"] *= PLUCK_ON[:, None]  # groove arpeggio only in P3–P5; event plucks stay ungated

# sidechain: every main-groove kick ducks the music beds
duck = np.ones(N)
for b in range(bars):
    for q in (0, 2):
        tq = HOOK + b * BAR + q * BEAT
        if tq >= P6_IN:
            continue
        i = int(tq * SR)
        n = min(secs(0.3), N - i)
        if n > 0:
            duck[i : i + n] = np.minimum(duck[i : i + n], 1 - 0.45 * np.exp(-tvec(n) / 0.09))

# music ducks a little under dense UI moments (chat demo) so the foley reads
ui_env = np.abs(BUSES["ui"]).mean(1)
k = secs(0.08)
ui_env = np.convolve(ui_env, np.ones(k) / k, mode="same")
ui_duck = 1 - 0.35 * np.clip(ui_env / (ui_env.max() + 1e-9) * 4, 0, 1)

# bus balance (measured: bass was 13 dB over the keys, UI foley buried)
GAIN = {"bass": 0.38, "drums": 0.72, "keys": 2.0, "arp": 2.6, "pad": 1.0, "pluck": 1.5, "ui": 1.8, "sfx": 1.0}
music = (BUSES["keys"] * GAIN["keys"] + BUSES["pad"] * GAIN["pad"] + BUSES["bass"] * GAIN["bass"] + BUSES["arp"] * GAIN["arp"]) * (duck * ui_duck)[:, None] + BUSES["drums"] * GAIN["drums"]
fx = BUSES["sfx"] * GAIN["sfx"] + BUSES["ui"] * GAIN["ui"]

rev = convolve(REV_SEND + BUSES["keys"] * 0.2 + BUSES["pad"] * 0.3, make_ir())
dly = pingpong(DLY_SEND)
mix = music + BUSES["pluck"] * GAIN["pluck"] + fx + rev * 0.32 + dly * 0.5

# ============================================================ master: glue compressor + limiter
def moving(x: np.ndarray, n: int) -> np.ndarray:
    c = np.cumsum(np.concatenate([np.zeros(1), x]))
    out = (c[n:] - c[:-n]) / n
    return np.concatenate([np.full(n - 1, out[0]), out])


rms = np.sqrt(moving((mix**2).mean(1), secs(0.03)) + 1e-12)
db = 20 * np.log10(rms)
thr, ratio = -20.0, 2.2
gr_db = np.where(db > thr, (thr - db) * (1 - 1 / ratio), 0.0)
gr = 10 ** (moving(gr_db, secs(0.06)) / 20)
mix = mix * gr[:, None]  # gentle glue, no make-up: loudness is set at assembly (-14 LUFS)

blk = 256
nb = len(mix) // blk
peak = np.abs(mix[: nb * blk]).reshape(nb, blk, 2).max(axis=(1, 2))
peak = np.maximum(peak, np.concatenate([peak[1:], peak[-1:]]))  # look-ahead by one block
g = np.minimum(1.0, 0.89 / (peak + 1e-9))
g = np.repeat(g, blk)
g = np.concatenate([g, np.full(len(mix) - len(g), g[-1])])
g = moving(g, 192)
mix = mix * g[:, None]
mix = np.where(np.abs(mix) > 0.8, np.sign(mix) * (0.8 + 0.2 * np.tanh((np.abs(mix) - 0.8) / 0.2)), mix)  # soft knee only on peaks

end = int(DUR * SR)
mix = mix[:end]
fade = secs(1.6)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.4
mix[: secs(0.01)] *= np.linspace(0, 1, secs(0.01))[:, None]
mix /= np.max(np.abs(mix)) / 0.89  # -1 dBFS

out = HERE / "trilhasonora.wav"
pcm = (np.clip(mix, -1, 1) * (2**23 - 1)).astype(np.int32)
raw = np.stack([(pcm >> s) & 0xFF for s in (0, 8, 16)], -1).astype(np.uint8).reshape(-1)
with wave.open(str(out), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(3)
    w.setframerate(SR)
    w.writeframes(raw.tobytes())
print(f"trilhasonora: {out} · {DUR:.2f} s")
