"""Instrumentos e DSP compartilhados (extraídos de trilhasonora.py). Só numpy."""
from __future__ import annotations

import numpy as np

SR = 48_000
RNG = np.random.default_rng(20261228)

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


