"""Sons do Frigorifico: corrente do trilho, sirene, vapor do degelo e gelo rachando. Uso: python fri_sons.py"""
import os, wave
import numpy as np
S = os.path.dirname(os.path.abspath(__file__)) + "/../assets/sons/"; R = 44100; r = np.random.default_rng(8)
def salva(n, a, pico=.8): a = a / np.abs(a).max() * pico; w = wave.open(S + n + ".wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((a * 32767).astype(np.int16).tobytes()); w.close()
def banda(a, lo, hi): F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / R); F *= np.exp(-np.maximum(0, lo - f) / (lo * .15 + 1)) * np.exp(-np.maximum(0, f - hi) / (hi * .2)); return np.fft.irfft(F, len(a))
def ruido(s): return r.normal(size=int(s * R))
# motor com corrente: zumbido de rede, engrenagem e elo batendo. fecha em laco de 4 s
T = 4.; t = np.arange(int(T * R)) / R; a = .5 * np.sin(2 * np.pi * 60 * t) + .35 * np.sin(2 * np.pi * 120 * t + .4) + .16 * np.sin(2 * np.pi * 180 * t) + .25 * banda(ruido(T), 80, 420) / 1.2 * (1 + .5 * np.sin(2 * np.pi * 2 * t))
for i in range(16):
    k = int((i * .25 + .01 * (i % 3)) * R); n = int(.16 * R); q = np.arange(n) / R; e = sum(np.sin(2 * np.pi * f * q + f) * np.exp(-q * d) for f, d in ((1830 + 40 * (i % 4), 42), (2950, 60), (4710, 90))) * (.22 + .16 * (i % 4 == 0)); a[k:k + n] += e[:len(a) - k]
salva("fri_motor", a, .7)
# sirene de fabrica: sobe e desce, com corneta suja. laco de 3 s
T = 3.; t = np.arange(int(T * R)) / R; f = 430 + 170 * (.5 - .5 * np.cos(2 * np.pi * t / T)); fa = 2 * np.pi * np.cumsum(f) / R; fa *= round(fa[-1] / (2 * np.pi)) * 2 * np.pi / fa[-1]; salva("fri_sirene", np.tanh(1.8 * (np.sin(fa) + .5 * np.sin(2 * fa) + .3 * np.sin(3 * fa))) + .05 * ruido(T), .6)
# gas quente entrando no cano: chiado que cresce e assenta
T = 5.; t = np.arange(int(T * R)) / R; salva("fri_vapor", banda(ruido(T), 1500, 7000) * np.minimum(t / .5, 1) * np.exp(-np.maximum(t - 1.5, 0) * .9) + .4 * banda(ruido(T), 90, 300) * np.minimum(t / .2, 1) * np.exp(-t * .8), .7)
# gelo rachando e caindo
T = 1.8; a = np.zeros(int(T * R))
for i in range(26): k = int(min(T - .3, r.exponential(.32)) * R); n = int((.03 + .09 * r.random()) * R); a[k:k + n] += banda(ruido(n / R + 1e-6)[:n], 900 + 2500 * r.random(), 9000) * np.exp(-np.arange(n) / R * (40 + 60 * r.random())) * (.3 + r.random())
n = int(.5 * R); a[:n] += 1.4 * banda(ruido(.5)[:n], 60, 500) * np.exp(-np.arange(n) / R * 12); salva("fri_gelo", a, .85)
