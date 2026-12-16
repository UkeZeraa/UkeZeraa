#!/usr/bin/env python3
"""narracao.py — mixa o narrador (Fish Audio) sobre a trilha, sem cortar a trilha.

Entrada:
  audio/trilhasonora.wav              (gerada por trilhasonora.py, duração inteira do vídeo)
  audio/narracao/fala*.mp3            (falas do narrador, baixadas do Fish Audio)
  remotion/src/pro/cues.json → voice  (quando cada fala entra e a velocidade)
Saída:
  audio/trilha_narrada.wav            (48 kHz, estéreo, 24-bit)

A trilha não é cortada nem encurtada: ela só abaixa (sidechain) enquanto a voz fala,
e volta suavemente nas pausas. A voz recebe EQ (corta grave e embolo, realça presença),
compressão e um toque de ambiência para sentar na mix.
"""
from __future__ import annotations

import json
import subprocess
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CUES = json.loads((HERE.parent / "remotion/src/pro/cues.json").read_text())
SR = 48_000


def read_wav24(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        n, ch, sw = w.getnframes(), w.getnchannels(), w.getsampwidth()
        raw = np.frombuffer(w.readframes(n), dtype=np.uint8)
    if sw == 3:
        b = raw.reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        v = np.where(v >= 2**23, v - 2**24, v) / 2**23
    else:
        v = np.frombuffer(raw.tobytes(), dtype=np.int16) / 32768
    return v.reshape(-1, ch).astype(np.float64)


def write_wav24(path: Path, x: np.ndarray) -> None:
    pcm = (np.clip(x, -1, 1) * (2**23 - 1)).astype(np.int32)
    raw = np.stack([(pcm >> s) & 0xFF for s in (0, 8, 16)], -1).astype(np.uint8).reshape(-1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(SR)
        w.writeframes(raw.tobytes())


def decode(mp3: Path, speed: float) -> np.ndarray:
    """mp3 → mono float @48k; pitch-preserving tempo; trailing silence trimmed."""
    af = f"atempo={speed}," if abs(speed - 1) > 1e-3 else ""
    af += "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse"
    out = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(mp3), "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        check=True, capture_output=True,
    ).stdout
    return np.frombuffer(out, dtype=np.float32).astype(np.float64)


def eq(x: np.ndarray) -> np.ndarray:
    """Voice EQ in the frequency domain: HPF 85 Hz, −2.5 dB at 300 Hz, +2.5 dB presence at 4 kHz, gentle air."""
    n = len(x)
    nfft = 1 << (n - 1).bit_length()
    X = np.fft.rfft(x, nfft)
    f = np.fft.rfftfreq(nfft, 1 / SR)
    g = 1 / np.sqrt(1 + (85 / np.maximum(f, 1)) ** 8)
    bell = lambda fc, db, q: 10 ** (db / 20 * np.exp(-0.5 * (np.log2(np.maximum(f, 1) / fc) * q) ** 2))
    g *= bell(300, -2.5, 1.6) * bell(4000, 2.5, 1.0) * bell(11000, 1.5, 0.8)
    return np.fft.irfft(X * g, nfft)[:n]


def moving(x: np.ndarray, n: int) -> np.ndarray:
    c = np.cumsum(np.concatenate([[0.0], x]))
    out = (c[n:] - c[:-n]) / n
    return np.concatenate([np.full(n - 1, out[0]), out])


def compress(x: np.ndarray, thr_db=-22.0, ratio=3.0) -> np.ndarray:
    rms = np.sqrt(moving(x**2, int(0.02 * SR)) + 1e-12)
    db = 20 * np.log10(rms)
    gr = np.where(db > thr_db, (thr_db - db) * (1 - 1 / ratio), 0.0)
    return x * 10 ** (moving(gr, int(0.05 * SR)) / 20)


def room(x: np.ndarray, amount=0.06) -> np.ndarray:
    """A small, dark room so the voice sits in the mix instead of on top of it."""
    rng = np.random.default_rng(7)
    n = int(0.45 * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 11)
    ir = np.convolve(ir, np.ones(24) / 24, mode="same")
    ir /= np.sqrt(np.sum(ir**2))
    L = len(x) + n
    nfft = 1 << (L - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[: len(x)]
    return x + wet * amount


# ------------------------------------------------------------------ build the voice track
music = read_wav24(HERE / "trilhasonora.wav")
N = len(music)
voice = np.zeros(N)
placed = []
for line in CUES["voice"]["lines"]:
    v = decode(HERE / "narracao" / line["file"], line.get("speed", 1.0))
    v = compress(eq(v))
    v *= 0.25 / (np.sqrt(np.mean(v[np.abs(v) > 0.01] ** 2)) + 1e-9)  # same spoken level for every line
    i = int(line["at"] * SR)
    end = i + len(v)
    if end > N:
        raise SystemExit(f"{line['file']} would run past the end of the soundtrack ({end / SR:.2f}s > {N / SR:.2f}s); move it earlier or lengthen the scenes in cues.json")
    voice[i:end] += v
    placed.append((line["file"], line["at"], end / SR))

voice = room(voice)

# ------------------------------------------------------------------ sidechain: the soundtrack dips under the voice
env = moving(np.abs(voice), int(0.03 * SR))
env = env / (np.percentile(env[env > 1e-4], 95) + 1e-9)
env = np.clip(env, 0, 1)
# fast attack, slow release (one-pole, vectorised in blocks of 10 ms)
blk = int(0.01 * SR)
nb = N // blk + 1
e_blk = np.array([env[k * blk : (k + 1) * blk].max(initial=0) for k in range(nb)])
sm = np.zeros(nb)
for k in range(nb):
    prev = sm[k - 1] if k else 0.0
    sm[k] = e_blk[k] if e_blk[k] > prev else prev + (e_blk[k] - prev) * 0.06  # ~170 ms release
gain = 1 - 0.58 * np.repeat(sm, blk)[:N]  # up to about −7.5 dB under speech
mix = music * gain[:, None] + voice[:, None] * np.array([1.0, 1.0])

# gentle peak control, −1 dBFS ceiling
peak = np.max(np.abs(mix))
mix = np.where(np.abs(mix) > 0.85, np.sign(mix) * (0.85 + 0.15 * np.tanh((np.abs(mix) - 0.85) / 0.15)), mix)
mix /= np.max(np.abs(mix)) / 0.89

out = HERE / "trilha_narrada.wav"
write_wav24(out, mix)
for f, a, b in placed:
    print(f"  {f}: {a:6.2f}s → {b:6.2f}s")
print(f"narracao: {out} · {N / SR:.2f} s (trilha inteira preservada)")
