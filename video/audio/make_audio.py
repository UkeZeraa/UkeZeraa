"""Synthesizes the soundtrack (synthwave bed + SFX) in sync with the video events.

Timeline: HyperFrames hook 0-6.5 s, Remotion main from 6.5 s (835 frames @ 30 fps).
Only numpy is needed. Output: audio/trilha.wav (48 kHz stereo).
"""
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


# ---------------------------------------------------------------- MUSIC
BPM = 120
BEAT = 60 / BPM
# Hook (tension): ticking clock + dark pad on A minor, filter opening into the riser
for i in range(int(HOOK / BEAT)):
    place(music, i * BEAT, hat(), 0.35, pan=0.3)
    if i % 2 == 1:
        place(music, i * BEAT + BEAT / 2, hat(), 0.18, pan=-0.3)

pad_n = int(HOOK * SR)
pad = sum(saw(midi(m), pad_n, 16, 0.8) for m in (45, 52, 57, 60))
tt = np.arange(pad_n) / SR
pad = lowpass(pad, 900) * np.clip(tt / 0.4, 0, 1) * (0.5 + 0.5 * np.clip((tt - 2.6) / 2.5, 0, 1))
pad *= np.clip((HOOK - 0.05 - tt) / 0.4, 0, 1)
place(music, 0, pad, 0.10)

# Main: synthwave groove (Am - F - C - G), 2 bars each... one bar per chord
CHORDS = [(45, [57, 60, 64]), (41, [53, 57, 60]), (48, [55, 60, 64]), (43, [55, 59, 62])]
main_len = MAIN_FRAMES / FPS
bars = int(np.ceil(main_len / (4 * BEAT)))
for b in range(bars):
    root, tri = CHORDS[b % 4]
    t0 = HOOK + b * 4 * BEAT
    # kick four on the floor, snare 2 & 4, hats offbeat
    for q in range(4):
        tq = t0 + q * BEAT
        if tq > DUR - 0.8:
            break
        place(music, tq, kick(), 0.55)
        a = int(tq * SR)
        k_n = int(0.32 * SR)
        duck[a : a + k_n] = np.minimum(duck[a : a + k_n], 0.45 + 0.55 * (np.arange(min(k_n, N - a)) / k_n) ** 0.6)
        if q in (1, 3):
            place(music, tq, snare(), 0.28)
        place(music, tq + BEAT / 2, hat(open_=(q == 3)), 0.22, pan=0.25)
    # bass: driving 8ths
    for e in range(8):
        te = t0 + e * BEAT / 2
        n = int(BEAT / 2 * SR * 0.92)
        s = lowpass(saw(midi(root - 12 + (12 if e % 4 == 3 else 0)), n, 20, 1.2), 700) * env(n, 0.003, 0.22, 3)
        place(music, te, s, 0.30)
    # arpeggio pluck 16ths
    arp = [tri[0], tri[1], tri[2], tri[1] + 12, tri[2], tri[1], tri[0] + 12, tri[2]]
    for s16 in range(16):
        ts = t0 + s16 * BEAT / 4
        n = int(BEAT / 4 * SR)
        note = arp[s16 % 8] + 12
        s = saw(midi(note), n, 12, 0.7) * env(n, 0.002, 0.09, 4)
        place(music, ts, s, 0.08, pan=0.4 if s16 % 2 else -0.4)
    # pad chord
    n = int(4 * BEAT * SR)
    pd = lowpass(sum(saw(midi(m), n, 10, 0.6) for m in tri), 1400) * env(n, 0.3, 4 * BEAT, 1.2)
    place(music, t0, pd, 0.05)

music[:, 0] = reverb(music[:, 0], 1.4, 0.18)
music[:, 1] = reverb(music[:, 1], 1.5, 0.18)

# ---------------------------------------------------------------- SFX (hook)
pops = [0.35, 0.95, 1.45, 1.85, 2.2, 2.6]
for k, t in enumerate(pops):
    place(sfx, t, ding(1180 + k * 60), 0.32, pan=-0.2 + 0.08 * k)
place(sfx, 2.6, impact(), 0.55)
place(sfx, 3.3, whoosh(0.35, True), 0.35)
place(sfx, 3.95, whoosh(0.4, True, 4000), 0.22)
place(sfx, 4.0, riser(1.55), 0.45)
place(sfx, 5.0, whoosh(0.65, False), 0.5)
place(sfx, 5.6, sparkle(), 0.35)

# ---------------------------------------------------------------- SFX (main)
place(sfx, t_main(0), impact(), 0.7)  # shockwave
place(sfx, t_main(0), kick(0.6, big=True), 0.5)
for f in (14, 24, 34):  # ATENDE / AGENDA / VENDE slams
    place(sfx, t_main(f), kick(0.35, big=True), 0.45)
    place(sfx, t_main(f), highpass(noise(int(0.12 * SR)), 3000) * env(int(0.12 * SR), 0.001, 0.08, 5), 0.25)

S2, S3, S4, S5, S6 = 89, 298, 462, 611, 700
for f in (8, 92):  # client messages
    place(sfx, t_main(S2 + f), ding(1250), 0.28, pan=-0.3)
for f in (52, 128):  # AI sends
    place(sfx, t_main(S2 + f), pop_sfx(700), 0.4, pan=0.3)
    place(sfx, t_main(S2 + f) - 0.08, whoosh(0.18, True, 8000), 0.18, pan=0.3)
for a, b in ((24, 52), (104, 128)):  # typing ticks
    for k in range(int((b - a) / 5)):
        place(sfx, t_main(S2 + a + k * 5), highpass(noise(int(0.02 * SR)), 4000) * env(int(0.02 * SR), 0.0005, 0.01, 5), 0.12, pan=0.3)
place(sfx, t_main(S2 + 168), sparkle(), 0.4)
place(sfx, t_main(S2 + 168), ding(1568), 0.25)

for i in range(4):  # flow nodes light up, rising pitch
    place(sfx, t_main(S3 + 14 + i * 22 - 4), pop_sfx(520 * 2 ** (i * 3 / 12)), 0.4, pan=-0.2)
place(sfx, t_main(S3 + 14), riser(66 / 30), 0.15)
place(sfx, t_main(S3 + 118), ding(880), 0.28)

for i in range(4):  # cards flip
    place(sfx, t_main(S4 + 16 + i * 6), whoosh(0.22, True, 7000), 0.22, pan=-0.4 if i % 2 == 0 else 0.4)
place(sfx, t_main(S4 + 70), whoosh(1.2, True, 9000), 0.12)

for k in range(13):  # counter ticks
    place(sfx, t_main(S5 + 4 + k * 2), pop_sfx(1500 + k * 40), 0.12)
place(sfx, t_main(S5 + 30), kick(0.4, big=True), 0.45)
place(sfx, t_main(S5 + 30), sparkle(), 0.25)
for i in range(7):
    place(sfx, t_main(S5 + 46 + i * 3), pop_sfx(900 + i * 80), 0.18, pan=-0.6 + i * 0.2)

place(sfx, t_main(S6 + 46), kick(0.4, big=True), 0.4)
place(sfx, t_main(S6 + 46), pop_sfx(600), 0.4)
place(sfx, t_main(S6 + 62), sparkle(), 0.35)

# transitions: whoosh + hit at each seam (glitch gets its own texture)
CUTS = [97, 306, 470, 619, 708]
for k, c in enumerate(CUTS):
    tc = t_main(c)
    place(sfx, tc - 0.28, whoosh(0.5, True, 9000), 0.55)
    place(sfx, tc, kick(0.3), 0.25)
    if k == 3:
        place(sfx, tc - 0.15, glitch_sfx(), 0.5)

# ---------------------------------------------------------------- MIX
# duck music a bit more under the hook's impact + main shockwave
for t, d in ((2.6, 0.6), (t_main(0), 0.5)):
    a = int(t * SR)
    n = int(d * SR)
    duck[a : a + n] = np.minimum(duck[a : a + n], 0.4 + 0.6 * np.linspace(0, 1, n))
music *= duck[:, None]

fade = int(1.8 * SR)
end = int(DUR * SR)
out = music * 0.9 + sfx
out[end - fade : end] *= np.linspace(1, 0, fade)[:, None] ** 1.5
out = out[:end]
out = np.tanh(out * 1.1) * 0.9  # soft clip glue
out /= np.max(np.abs(out)) / 0.95

dest = Path(__file__).with_name("trilha.wav")
with wave.open(str(dest), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print(f"wrote {dest} ({DUR:.2f}s)")
