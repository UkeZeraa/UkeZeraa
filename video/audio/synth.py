"""Shared synth helpers and timeline for both soundtracks (numpy only)."""
import wave
from pathlib import Path

import numpy as np

SR = 48000
HOOK = 6.5
FPS = 30
MAIN_FRAMES = 835
DUR = HOOK + MAIN_FRAMES / FPS
N = int(DUR * SR) + SR // 2
rng = np.random.default_rng(7)

music = np.zeros((N, 2))
sfx = np.zeros((N, 2))
duck = np.ones(N)  # sidechain envelope applied to music


def t_main(frame):
    return HOOK + frame / FPS


def env(n, a=0.005, d=0.2, curve=4.0):
    t = np.arange(n) / SR
    att = np.clip(t / max(a, 1e-4), 0, 1)
    dec = np.exp(-curve * np.clip(t - a, 0, None) / max(d, 1e-4))
    return att * dec


def place(buf, t, sig, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    buf[i : i + len(sig), 0] += sig * gain * l * 1.414
    buf[i : i + len(sig), 1] += sig * gain * r * 1.414


def lowpass(x, cutoff):
    """FFT brick-ish lowpass with soft knee."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def highpass(x, cutoff):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 - 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def saw(freq, n, harmonics=24, bright=1.0):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for k in range(1, harmonics + 1):
        if k * freq > SR / 2.2:
            break
        out += np.sin(2 * np.pi * k * freq * t) / k * np.exp(-(k - 1) / (6 * bright))
    return out * 0.6


def noise(n):
    return rng.standard_normal(n)


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------------------------------------------------------------- SFX palette
def kick(n_sec=0.45, big=False):
    n = int(n_sec * SR)
    t = np.arange(n) / SR
    f = 45 + 120 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * env(n, 0.001, n_sec * (1.6 if big else 1), 5)
    click = noise(n) * env(n, 0.0005, 0.01, 6) * 0.3
    return np.tanh((s + click) * (2.2 if big else 1.6))


def snare():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * 190 * t) * env(n, 0.001, 0.08, 5)
    nz = highpass(noise(n), 1800) * env(n, 0.001, 0.22, 5)
    return body * 0.5 + nz * 0.5


def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR)
    return highpass(noise(n), 7000) * env(n, 0.0005, 0.15 if open_ else 0.03, 5) * 0.5


def ding(f0=1320):
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f0 * t) + 0.5 * np.sin(2 * np.pi * f0 * 1.5 * t)) * env(n, 0.002, 0.35, 5)
    s2 = np.sin(2 * np.pi * f0 * 2 * t) * env(n, 0.002, 0.12, 5) * 0.3
    return (s + s2) * 0.5


def pop_sfx(f0=900):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    f = f0 * (1 + 0.8 * np.exp(-t * 60))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.07, 5)


def whoosh(length=0.5, up=True, hi=6000):
    n = int(length * SR)
    t = np.linspace(0, 1, n)
    shape = np.sin(np.pi * t) ** 2 if up else np.sin(np.pi * t) ** 2
    x = noise(n)
    # sweep by blending a low and a high band
    lo = lowpass(x, 600)
    hib = highpass(lowpass(x, hi), 1500)
    mix = lo * (1 - t) + hib * t if up else lo * t + hib * (1 - t)
    return mix * shape * 0.8


def riser(length=1.6):
    n = int(length * SR)
    t = np.linspace(0, 1, n)
    f = 200 + 1800 * t**2
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    nz = highpass(noise(n), 2500) * t**2 * 0.5
    return (tone + nz) * t**1.5


def impact():
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (38 + 60 * np.exp(-t * 8)) * t) * env(n, 0.002, 1.4, 3.5)
    crack = lowpass(noise(n), 3000) * env(n, 0.001, 0.25, 6)
    return np.tanh((sub * 1.4 + crack * 0.6) * 1.5)


def sparkle():
    n = int(0.6 * SR)
    out = np.zeros(n)
    for k, f0 in enumerate([2093, 2637, 3136, 4186]):
        i = int(k * 0.045 * SR)
        m = n - i
        t = np.arange(m) / SR
        out[i:] += np.sin(2 * np.pi * f0 * t) * env(m, 0.001, 0.25, 5) * 0.25
    return out


def glitch_sfx():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    sq = np.sign(np.sin(2 * np.pi * 110 * t * (1 + 3 * (t * 20 % 1))))
    gate = (np.floor(t * 40) % 2)
    return sq * gate * env(n, 0.001, 0.3, 3) * 0.35


def reverb(x, seconds=1.6, wet=0.25):
    n = int(seconds * SR)
    ir = noise(n) * np.exp(-np.arange(n) / SR * 4.5)
    ir = lowpass(ir, 5000)
    ir /= np.sqrt(np.sum(ir**2))
    L = len(x) + n
    nfft = 1 << (L - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[: len(x)]
    return x + y * wet


