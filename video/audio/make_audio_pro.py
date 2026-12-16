"""Soundtrack for the "pro" cut: warm, restrained, modern.

Same timeline and scene seams as the synthwave cut (hook 0-6.5 s, Remotion from 6.5 s),
but a soft electric-piano groove and discreet UI sounds instead of synthwave and impacts.
Output: audio/trilha-pro.wav
"""
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from synth import (  # noqa: E402
    DUR, HOOK, MAIN_FRAMES, FPS, N, SR, env, highpass, lowpass, midi, noise, place, reverb, t_main, whoosh,
)
import numpy as np  # noqa: E402

music = np.zeros((N, 2))
sfx = np.zeros((N, 2))
duck = np.ones(N)


def epiano(freq, n, bright=1.0):
    t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 6) * bright
    tone += 0.12 * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-t * 10)
    trem = 1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)
    return tone * trem * env(n, 0.004, 1.4, 2.2)


def soft_kick():
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    f = 48 + 70 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.3, 5)


def rim():
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * 820 * t) * env(n, 0.0005, 0.03, 5)
    return body * 0.6 + highpass(noise(n), 3000) * env(n, 0.0005, 0.04, 5) * 0.35


def shaker():
    n = int(0.07 * SR)
    return highpass(noise(n), 6000) * env(n, 0.01, 0.05, 4) * 0.4


def marimba(f0):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * t) + 0.25 * np.sin(2 * np.pi * f0 * 4 * t) * np.exp(-t * 30)) * env(n, 0.001, 0.25, 5)


def tick():
    n = int(0.03 * SR)
    return highpass(noise(n), 3500) * env(n, 0.0003, 0.008, 6)


def thump():
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * (42 + 40 * np.exp(-t * 10)) * t) * env(n, 0.004, 0.55, 4)


def chime():
    n = int(1.0 * SR)
    out = np.zeros(n)
    for k, f0 in enumerate([1046.5, 1318.5, 1568.0]):
        i = int(k * 0.07 * SR)
        m = n - i
        tt = np.arange(m) / SR
        out[i:] += np.sin(2 * np.pi * f0 * tt) * env(m, 0.002, 0.6, 4) * 0.3
    return out


# ---------------------------------------------------------------- MUSIC
BPM = 110
BEAT = 60 / BPM

# Hook: clock tick + low pulse, a held chord that slowly opens
for i in range(int(HOOK / BEAT)):
    place(music, i * BEAT, tick(), 0.25, pan=0.25)
    if i % 2 == 0:
        place(music, i * BEAT, soft_kick(), 0.25)
hn = int(HOOK * SR)
tt = np.arange(hn) / SR
hold = sum(np.sin(2 * np.pi * midi(m) * tt) for m in (41, 53, 57, 60, 64))
hold = lowpass(hold, 700) * np.clip(tt / 1.0, 0, 1) * (0.4 + 0.6 * np.clip((tt - 3.3) / 2.0, 0, 1))
hold *= np.clip((HOOK - 0.05 - tt) / 0.3, 0, 1)
place(music, 0, hold, 0.035)

# Main: Fmaj7 - Am7 - Dm9 - Cmaj7, electric piano + sub + light drums
CH = [(41, [57, 60, 64, 67]), (45, [55, 60, 64, 67]), (38, [57, 60, 64, 65]), (36, [55, 59, 64, 67])]
bars = int(np.ceil((MAIN_FRAMES / FPS) / (4 * BEAT)))
for b in range(bars):
    root, notes = CH[b % 4]
    t0 = HOOK + b * 4 * BEAT
    n_bar = int(4 * BEAT * SR)
    # chord stabs on 1 and the "and" of 2
    for off in (0, 1.5):
        nn = int(2.2 * BEAT * SR)
        stab = sum(epiano(midi(m), nn) for m in notes) * 0.25
        place(music, t0 + off * BEAT, stab, 0.16, pan=-0.15)
    # sub bass
    sub = np.sin(2 * np.pi * midi(root) * np.arange(n_bar) / SR) * env(n_bar, 0.02, 4 * BEAT, 1.0)
    place(music, t0, sub, 0.28)
    # light top melody every other bar
    if b % 2 == 1:
        for k, m in enumerate([notes[-1] + 12, notes[-2] + 12, notes[1] + 12]):
            nn = int(BEAT * SR)
            place(music, t0 + (2 + k * 0.5) * BEAT, epiano(midi(m), nn, 1.2), 0.06, pan=0.3)
    for q in range(4):
        tq = t0 + q * BEAT
        if tq > DUR - 0.8:
            break
        if q in (0, 2):
            place(music, tq, soft_kick(), 0.42)
            a = int(tq * SR)
            k_n = int(0.25 * SR)
            duck[a : a + k_n] = np.minimum(duck[a : a + k_n], 0.7 + 0.3 * (np.arange(min(k_n, N - a)) / k_n))
        if q in (1, 3):
            place(music, tq, rim(), 0.22, pan=0.1)
        for s16 in range(4):
            place(music, tq + s16 * BEAT / 4, shaker(), 0.07 if s16 % 2 else 0.04, pan=0.35)

music[:, 0] = reverb(music[:, 0], 2.0, 0.22)
music[:, 1] = reverb(music[:, 1], 2.1, 0.22)

# ---------------------------------------------------------------- SFX: hook
for k, t in enumerate([0.45, 0.95, 1.4, 1.8, 2.15]):
    place(sfx, t, marimba(880 if k % 2 == 0 else 1046.5), 0.3, pan=-0.1)
    place(sfx, t + 0.09, marimba(1318.5), 0.18, pan=-0.1)
place(sfx, 2.4, thump(), 0.35)  # push-in on the lost customer
place(sfx, 3.25, whoosh(0.4, True, 3500), 0.14)
place(sfx, 3.7, whoosh(0.5, True, 3000), 0.1)
place(sfx, 5.0, whoosh(0.6, False, 3000), 0.18)
place(sfx, 5.3, whoosh(0.9, True, 2500), 0.22)  # green disc
place(sfx, 6.2, thump(), 0.3)

# ---------------------------------------------------------------- SFX: main
for f in (6, 14, 22):  # title lines
    place(sfx, t_main(f), tick(), 0.35)
S2, S3, S4, S5, S6 = 89, 298, 462, 611, 700
for f in (8, 92):
    place(sfx, t_main(S2 + f), marimba(1046.5), 0.24, pan=-0.2)
for f in (52, 128):
    place(sfx, t_main(S2 + f), marimba(784), 0.22, pan=0.2)
    place(sfx, t_main(S2 + f) - 0.06, whoosh(0.15, True, 5000), 0.06, pan=0.2)
for a, b in ((24, 52), (104, 128)):
    for k in range(int((b - a) / 6)):
        place(sfx, t_main(S2 + a + k * 6), tick(), 0.08, pan=0.25)
place(sfx, t_main(S2 + 168), chime(), 0.3)
for i in range(4):
    place(sfx, t_main(S3 + 18 + i * 18), tick(), 0.3)
place(sfx, t_main(S3 + 112), marimba(659.3), 0.22)
for i in range(4):
    place(sfx, t_main(S4 + 16 + i * 5), tick(), 0.22, pan=-0.3 if i % 2 == 0 else 0.3)
for k in range(12):
    place(sfx, t_main(S5 + 4 + k * 2), tick(), 0.1)
place(sfx, t_main(S5 + 28), marimba(1568), 0.22)
place(sfx, t_main(S6 + 44), chime(), 0.28)

for c in (97, 306, 470, 619, 708):  # seams: soft air, no hits
    tc = t_main(c)
    place(sfx, tc - 0.3, whoosh(0.55, True, 4000), 0.22)
place(sfx, t_main(708), thump(), 0.25)

# ---------------------------------------------------------------- MIX
music *= duck[:, None]
end = int(DUR * SR)
fade = int(2.0 * SR)
out = music * 0.9 + sfx
out[end - fade : end] *= np.linspace(1, 0, fade)[:, None] ** 1.5
out = out[:end]
out = np.tanh(out * 1.05) * 0.9
out /= np.max(np.abs(out)) / 0.95

dest = Path(__file__).with_name("trilha-pro.wav")
with wave.open(str(dest), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print(f"wrote {dest} ({DUR:.2f}s)")
