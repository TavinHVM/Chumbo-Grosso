"""Sons do hotel, feitos por conta: campainha de telefone, motor e parada do elevador, grade pantografica, radio AM, goteira e neon.
Uso: python3 hot_sons.py"""
import os, wave, numpy as np
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sons"); R = 44100; rng = np.random.default_rng(5)
def t(s): return np.arange(int(s * R)) / R
def passa(x, a, b):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / R); F *= 1 / (1 + (a / np.maximum(f, 1)) ** 4) * 1 / (1 + (f / b) ** 4); return np.fft.irfft(F, len(x))
def grava(n, x, pico=.8): x = x / np.abs(x).max() * pico; w = wave.open(f"{S}/{n}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close(); print(n, round(len(x) / R, 2))
# telefone de disco: duas campainhas batidas por um martelinho a 22 vezes por segundo
T = t(1.9); x = np.zeros_like(T)
for k in range(int(1.15 * 22)):
    i = int(k / 22 * R); d = T[:len(T) - i]; f0 = (1240, 1475)[k % 2]; x[i:] += sum(a * np.sin(2 * np.pi * f0 * m * d + k) * np.exp(-d * c) for m, a, c in ((1, 1, 5), (2.71, .5, 9), (4.9, .25, 16), (7.3, .12, 30))) + .3 * np.exp(-d * 900) * rng.normal(size=len(d))
grava("hot_telefone", passa(x, 500, 9000), .6)
T = t(4.0); w = 2 * np.pi * T; x = .6 * np.sin(w * 50) + .5 * np.sin(w * 100 + .3) + .3 * np.sin(w * 150) + .16 * np.sin(w * 300) + .1 * np.sin(w * 612.5); x *= 1 + .12 * np.sin(w * 6) + .08 * np.sin(w * 2.5); r = passa(rng.normal(size=len(T)), 200, 1800); x += r * .5 * (1 + .6 * np.sin(w * 3))
for k in range(10): i = int((k + .3) * .4 * R); d = T[:min(3000, len(T) - i)]; x[i:i + len(d)] += .8 * np.exp(-d * 90) * np.sin(2 * np.pi * 180 * d)
x[:2000] = x[:2000] * np.linspace(0, 1, 2000) + x[-2000:] * np.linspace(1, 0, 2000); grava("hot_elevador", x[:-2000], .5)
T = t(1.8); d = T; x = np.exp(-d * 14) * np.sin(2 * np.pi * 62 * d) * 1.6 + passa(rng.normal(size=len(T)), 150, 2500) * np.exp(-d * 22) * 1.2; i = int(.42 * R); d = T[:-i]; x[i:] += sum(a * np.sin(2 * np.pi * f * d) * np.exp(-d * c) for f, a, c in ((1568, .55, 3.2), (3150, .2, 6), (4720, .1, 9))); grava("hot_parada", x, .7)
T = t(1.1); x = np.zeros_like(T)
for k in range(26): i = int((.03 + .92 * (k / 26) ** .8) * R + rng.integers(0, 700)); d = T[:len(T) - i]; x[i:] += rng.uniform(.4, 1) * np.exp(-d * rng.uniform(60, 160)) * (np.sin(2 * np.pi * rng.uniform(900, 3800) * d) + .7 * rng.normal(size=len(d)))
grava("hot_grade", passa(x, 300, 8000), .6)
# radio AM: um bolero que nao existe, chiado e estacao fugindo
T = t(19.2); x = np.zeros_like(T); no = lambda n: 440 * 2 ** ((n - 69) / 12)
def toca(n, i0, dur, amp, sax=False):
    global x
    i = int(i0 * R); d = T[:min(int(dur * 1.5 * R), len(T) - i)]; e = np.minimum(d / (.05 if sax else .006), 1) * np.exp(-d * (1.1 if sax else 4.5)) * (d < dur * 1.4); v = 1 + .006 * np.sin(2 * np.pi * 5.4 * d) * (d > .15); f = no(n); x[i:i + len(d)] += amp * e * (sum(np.sin(2 * np.pi * f * m * np.cumsum(v) / R) / m ** 1.1 for m in range(1, 8 if sax else 5)))
AC = [(57, 60, 64), (57, 60, 64), (50, 53, 57), (50, 53, 57), (52, 56, 59), (52, 56, 59), (57, 60, 64), (52, 56, 62)]; bt = .6
for c, ac in enumerate(AC):
    for b, q in enumerate((0, 1.5, 2, 3)): toca(ac[0] - 12, (c * 4 + q) * bt, .7, .5); [toca(n + 12, (c * 4 + q + .02 * k) * bt, .4, .16) for k, n in enumerate(ac)]
for q, n, du in ((0, 76, 1.5), (1.5, 74, .5), (2, 72, 1), (3, 71, 1), (4, 69, 3), (7.5, 71, .5), (8, 72, 1.5), (9.5, 74, .5), (10, 77, 2), (12, 76, 1), (13, 74, 1), (14, 72, 2), (16, 71, 1.5), (17.5, 72, .5), (18, 74, 1), (19, 76, 1), (20, 80, 2.5), (23, 76, 1), (24, 72, 1), (25, 71, 1), (26, 69, 3), (29.5, 68, 2)): toca(n, q * bt, du * bt, .42, True)
x = np.tanh(passa(x, 350, 2600) * 1.6); ch = passa(rng.normal(size=len(T)), 600, 4200); x += ch * (.10 + .10 * np.maximum(0, np.sin(2 * np.pi * T / 9.6)) ** 6) + .02 * np.sin(2 * np.pi * 1000 * T); grava("hot_radio", x[:int(32 * bt * R)], .55)
T = t(.35); x = np.exp(-T * 28) * np.sin(2 * np.pi * (900 + 1700 * T) * T) + .4 * np.exp(-T * 200) * rng.normal(size=len(T)); grava("hot_gota", x, .5)
T = t(3.0); w = 2 * np.pi * T; x = np.sign(np.sin(w * 120)) * .3 + np.sin(w * 120) * .5 + passa(rng.normal(size=len(T)), 2000, 7000) * .5 * (np.sin(w * 60) > .3); grava("hot_neon", passa(x, 90, 6000), .35)
