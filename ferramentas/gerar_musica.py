"""Musica de tensao do menu: composta e tocada por conta, sem amostra de ninguem. Re menor, 58 por minuto, 24 compassos, emenda sozinha.
Uso: python3 gerar_musica.py <saida.wav>"""
import numpy as np, sys, wave
from scipy.signal import fftconvolve, butter, sosfilt
R = 44100; BPM = 58.; B = 60 / BPM; COMP = 24; N = int(COMP * 4 * B * R); r = np.random.default_rng(1994); L = np.zeros(N * 2); D = np.zeros(N * 2); ECO = np.zeros((2, N * 2))
nota = lambda m: 440. * 2 ** ((m - 69) / 12); lp = lambda x, f, o=2: sosfilt(butter(o, f, "low", fs=R, output="sos"), x); hp = lambda x, f, o=2: sosfilt(butter(o, f, "high", fs=R, output="sos"), x)
def poe(x, t, g=1., pan=0., eco=.3):
    i = max(0, int(t * R)); x = x[:2 * N - i]; a = (pan + 1) * np.pi / 4; L[i:i + len(x)] += x * g * np.cos(a); D[i:i + len(x)] += x * g * np.sin(a); ECO[0, i:i + len(x)] += x * g * eco * np.cos(a * .8 + .16); ECO[1, i:i + len(x)] += x * g * eco * np.sin(a * .8 + .16)
def piano(m, dur=5., f=.7):
    """corda batida: parciais um tico desafinados, agudo morre antes, martelo de feltro"""
    t = np.arange(int(dur * R)) / R; f0 = nota(m); x = np.zeros_like(t); ih = 3.2e-4 * 2 ** ((m - 48) / 14)
    for k in range(1, 18):
        fk = f0 * k * np.sqrt(1 + ih * k * k)
        if fk > 9000: break
        a = np.exp(-k * (.62 - .34 * f)) * abs(np.sin(np.pi * k * .121)) ; dec = (.55 + .16 * k) * (f0 / 220) ** .45
        for d in (-.28, .31): x += a * np.sin(2 * np.pi * (fk + d * (1 + k * .06)) * t + r.random() * 6) * (.7 * np.exp(-t * dec) + .3 * np.exp(-t * dec * .28))
    x += lp(r.normal(0, 1, len(t)), 900) * np.exp(-t * 90) * .35 * f; return x * np.minimum(1, t / .003) * f * .25
def corda(m, dur, f=.5, ataque=.9, vib=.0045):
    """naipe de cordas baixas: seis arcos que nunca concordam"""
    n = int((dur + 1.6) * R); t = np.arange(n) / R; x = np.zeros(n); env = np.interp(t, [0, ataque, dur * .7, dur, dur + 1.5], [0, 1, .85, .6, 0])
    for q in range(6):
        f0 = nota(m) * 2 ** (r.normal(0, .055) / 12); v = 1 + vib * np.sin(2 * np.pi * (5.1 + r.normal(0, .25)) * t + r.random() * 6) * np.minimum(1, t / 1.6) + .0016 * lp(r.normal(0, 1, n), 3) * 40; ph = np.cumsum(f0 * v) / R + r.random(); s = 2 * (ph % 1) - 1; x += s
    x += lp(hp(r.normal(0, 1, n), 1800), 5200) * .22; c = 420 + 1500 * f; y = lp(x, c, 2); y = y + .5 * lp(hp(x, 260), 700); return y * env * f * .05
def baixo(m, dur=1.6, f=.8):
    t = np.arange(int(dur * R)) / R; f0 = nota(m); x = sum(a * np.sin(2 * np.pi * f0 * k * t * (1 + .0002 * k)) * np.exp(-t * (1.5 + k * 1.3)) for k, a in ((1, 1), (2, .55), (3, .3), (4, .14), (5, .1))); x += lp(r.normal(0, 1, len(t)), 1600) * np.exp(-t * 70) * .16; return x * np.minimum(1, t / .006) * np.interp(t, [0, dur - .1, dur], [1, 1, 0]) * f * .34
def tique(f=1.):
    t = np.arange(int(.09 * R)) / R; return (np.sin(2 * np.pi * 2350 * t) * np.exp(-t * 130) + .6 * np.sin(2 * np.pi * 3710 * t) * np.exp(-t * 190) + hp(r.normal(0, 1, len(t)), 3000) * np.exp(-t * 300) * .5) * .06 * f
def vassoura(f=1.):
    t = np.arange(int(.5 * R)) / R; return lp(hp(r.normal(0, 1, len(t)), 1900), 7000) * np.sin(np.pi * np.minimum(1, t / .5)) ** 2 * .022 * f
def golpe(f=1.):
    t = np.arange(int(2.6 * R)) / R; return (np.sin(2 * np.pi * (34 * t + 9 * (1 - np.exp(-t * 20)) / 5)) * np.exp(-t * 2.1) + lp(r.normal(0, 1, len(t)), 160) * np.exp(-t * 7) * 1.4) * f * .42
c = lambda k, b=0.: (k * 4 + b) * B
# baixo caminha em quatro compassos: re, do, si bemol, la com a sexta
RAIZ = [38, 38, 36, 36, 34, 34, 33, 33] * 3
for k in range(COMP):
    m = RAIZ[k]
    if k >= 4 or k % 2 == 0: poe(baixo(m), c(k), 1., -.05, .12)
    if k >= 6: poe(baixo(m + (7 if k % 2 else 12), 1.2, .5), c(k, 2.5), 1., -.05, .12); (poe(baixo(m + (1 if RAIZ[(k + 1) % COMP] < m else -1), .8, .45), c(k, 3.5), 1., -.05, .12) if k % 2 else None)
    for b in range(4): poe(tique(1. if b % 2 else .55), c(k, b), 1., .42, .5)
    if k >= 8: [poe(vassoura(1. if b in (1, 3) else .5), c(k, b) + r.normal(0, .008), 1., -.3, .3) for b in (0, 1, 2, 3)]
# acorde de cordas: menor com nona, sempre entrando atrasado
AC = {38: (50, 57, 64, 65), 36: (48, 55, 63, 67), 34: (46, 53, 60, 65), 33: (45, 52, 61, 67)}
for k in range(0, COMP, 2):
    if k == 0: poe(corda(38, 8 * B, .45, 2.4), c(k), 1., 0, .5); continue
    for i, m in enumerate(AC[RAIZ[k]]): poe(corda(m, 7.6 * B, (.34 if k < 8 else .5) - .05 * i, 1.3 + .4 * i), c(k) + .1 * i, 1., -.6 + .4 * i, .55)
# piano: uma pergunta que ele nao termina
FR = [(0, [(0, 74, .6), (1.5, 73, .45), (2, 69, .5)]), (2, [(0.5, 72, .5), (2, 70, .45), (3, 67, .4)]), (4, [(0, 69, .55), (.75, 70, .4), (1.5, 74, .5), (3, 77, .5)]), (6, [(0, 76, .6), (2, 73, .5), (2.5, 69, .35), (3.5, 64, .4)])]
for v in range(3):
    for k, ns in FR:
        for b, m, f in ns:
            if v == 1 and k == 6: m += 0
            kk = v * 8 + k; poe(piano(m - (12 if v == 2 and k < 4 else 0), 6, f * (.85 + .15 * v)), c(kk, b) + r.normal(0, .012), 1., .22, .6)
            if v == 2: poe(piano(m - 12 if k >= 4 else m, 5, f * .4), c(kk, b) + .02, 1., .1, .6)
for k in (3, 7, 11, 15, 19, 23): poe(piano(26 if k % 8 == 3 else 33, 8, .75), c(k, 2), 1., -.35, .7)
for k in (8, 16, 20): poe(golpe(), c(k), 1., 0, .5)
# violino sozinho, longe, no terceiro giro; e um agudo parado que incomoda
for k, b, m, d in ((16, 0, 81, 6), (17, 3, 80, 1), (18, 0, 79, 5), (19, 2, 77, 2), (20, 0, 76, 3), (20, 3.5, 77, 1), (21, 1, 74, 5), (22, 2, 73, 6)): poe(corda(m, d * B, .22, .5, .007), c(k, b), 1.1, .5, 1.1)
for k in (4, 12): poe(corda(88, 14 * B, .1, 5, .002), c(k), .8, -.5, 1.2)
t = np.arange(int(3.4 * R)) / R; ir = [hp(lp(r.normal(0, 1, len(t)), 5200), 180) * np.exp(-t * 1.9) * np.minimum(1, t / .012) for _ in (0, 1)]
W = [fftconvolve(ECO[i], ir[i] / np.sqrt((ir[i] ** 2).sum()))[:2 * N] for i in (0, 1)]
M = np.stack([L + W[0] * .85, D + W[1] * .85]); M = M[:, :N] + M[:, N:]   # a cauda volta pro comeco: emenda sem buraco
M = np.stack([hp(x, 28) for x in M]); M /= np.abs(M).max() / 1.5; M = np.tanh(M) * .82
w = wave.open(sys.argv[1], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((M.T * 32767).astype("<i2").tobytes()); w.close(); print("segundos", N / R, "rms", (M ** 2).mean() ** .5)
