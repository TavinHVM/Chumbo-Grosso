"""Sintetiza todos os sons do jogo. Uso: python gerar_sons.py (precisa de numpy, scipy e ffmpeg)"""
import os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 44100
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sons")
rng = np.random.default_rng(11)

t = lambda d: np.arange(int(SR * d)) / SR
branco = lambda d: rng.standard_normal(int(SR * d))
dec = lambda d, k: np.exp(-t(d) * k)
def filtro(x, f, tipo="low", ordem=2):
    return sosfilt(butter(ordem, f, tipo, fs=SR, output="sos"), x)
def norm(x, p=.9): return x / (np.abs(x).max() + 1e-9) * p
def sat(x, g): return np.tanh(x * g)
def por(base, x, em, g=1.0):
    i = int(em * SR); n = min(len(x), len(base) - i); base[i:i + n] += x[:n] * g
def sala(x, dur=.6, k=9, mix=.25):
    ir = filtro(branco(dur) * dec(dur, k), 3500)
    y = np.concatenate([x, np.zeros(len(ir))]); m = np.append(fftconvolve(x, ir), 0)[:len(y)]
    return y + norm(m, np.abs(x).max()) * mix
def salvar(nome, x, p=.9):
    x = norm(x, p); f = min(200, len(x)); x[-f:] *= np.linspace(1, 0, f)
    wavfile.write(f"{SAIDA}/{nome}.wav", SR, (x * 32767).astype(np.int16))

def tiro(corpo, brilho, dur=.5):
    x = np.zeros(int(SR * dur))
    por(x, branco(.012) * dec(.012, 250), 0, 1.6)
    por(x, filtro(branco(dur) * dec(dur, 22), brilho), 0, 2.2)
    por(x, filtro(branco(dur) * dec(dur, 9), 700), 0, 1.6)
    f = corpo * (1 + 2.4 * np.exp(-t(dur) * 45))
    por(x, np.sin(2 * np.pi * np.cumsum(f) / SR) * dec(dur, 14), 0, 1.5)
    return sala(sat(norm(x), 3.2), .9, 6, .35)
for i in range(3):
    salvar(f"tiro_{i+1}", tiro(62 + 5 * i, 5200 + 500 * i))
    salvar(f"tiro_inimigo_{i+1}", filtro(tiro(84 + 7 * i, 3300 + 300 * i, .4), 5200), .75)

def metal(fs, dur, k):
    return sum(np.sin(2 * np.pi * f * t(dur) + rng.random() * 6) * dec(dur, k * (1 + j * .35)) / (1 + j * .4) for j, f in enumerate(fs))
for i in range(2):
    x = np.zeros(int(SR * .55))
    for em, g in ((0, 1), (.13, .55), (.22, .32), (.28, .18)): por(x, metal([4100 + 300 * i, 6230, 8900, 11050], .18, 32), em, g)
    salvar(f"capsula_{i+1}", x, .4)
def clique(f, dur=.06): return filtro(branco(dur) * dec(dur, 90), [f * .6, f * 1.7], "band") + .3 * metal([f, f * 1.71], dur, 70)
x = np.zeros(int(SR * .95)); por(x, clique(1500), .02, .9); por(x, clique(900, .08), .42, 1.2); por(x, clique(2100), .70, 1); por(x, clique(2700), .80, 1.3)
salvar("recarga", x, .7); salvar("vazio", clique(2300, .05), .5)

for i in range(3):
    x = filtro(branco(.3) * dec(.3, 26), 2600 - 400 * i) * 1.4 + filtro(branco(.3) * dec(.3, 70), 5000, "high") * .5
    for _ in range(6): por(x, clique(1500 + 2500 * rng.random(), .03), .04 + .2 * rng.random(), .25)
    salvar(f"parede_{i+1}", x, .6)
    x = filtro(branco(.28) * dec(.28, 30), 900) * 2 + np.sin(2 * np.pi * 85 * t(.28)) * dec(.28, 28) + filtro(branco(.28) * dec(.28, 45), [1200, 3200], "band") * .5
    salvar(f"carne_{i+1}", x, .75)
    x = np.zeros(int(SR * .9)); por(x, filtro(branco(.1) * dec(.1, 60), 3000, "high"), 0, 1.2)
    for _ in range(26): por(x, metal([2500 + 6500 * rng.random(), 5000 + 6000 * rng.random()], .16, 45), .5 * rng.random() ** 2, .15 + .35 * rng.random())
    salvar(f"vidro_{i+1}", sala(x, .4, 10, .2), .6)
for i in range(4):
    x = filtro(branco(.14) * dec(.14, 55), 700 + 90 * i) * 1.5 + filtro(branco(.14) * dec(.14, 95), [1500, 4200], "band") * .35
    salvar(f"passo_{i+1}", x, .4)
x = filtro(branco(.5) * dec(.5, 11), 320) * 2.4 + filtro(branco(.5) * dec(.5, 20), 1500) * .5
salvar("queda", x, .8)
d = .4; env = np.sin(np.pi * np.clip(t(d) / d, 0, 1)) ** 2
salvar("mergulho", filtro(branco(d), [300, 1500], "band") * env, .55)

d = 1.1; f = 210 * np.exp(-t(d) * 2.6) + 38
x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t(d) * 2) + .35 * filtro(branco(d), 1100) * np.exp(-t(d) * 5)
salvar("lento_entra", sala(x, .8, 5, .3), .75)
d = .6; f = 45 + 190 * (t(d) / d) ** 2
salvar("lento_sai", np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t(d) / d) + .3 * filtro(branco(d), 1500) * (t(d) / d) ** 2 * np.linspace(1, 0, int(SR * d)), .5)
x = np.zeros(int(SR * 1.0))
for em, g in ((0, 1), (.21, .7)): por(x, np.sin(2 * np.pi * np.cumsum(48 + 40 * dec(.22, 40)) / SR) * dec(.22, 19), em, g)
salvar("coracao", x, .8)
salvar("acerto", clique(3400, .05), .45)
x = np.zeros(int(SR * .5)); por(x, metal([1870, 2790, 4420], .5, 12), 0, 1); por(x, clique(4200, .05), 0, .8); salvar("cabeca", x, .55)
def voz(f0, d, queda):
    f = f0 * (1 - queda * t(d) / d) * (1 + .02 * np.sin(2 * np.pi * 31 * t(d)))
    g = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + branco(d) * .16
    y = sum(filtro(g, [c * .88, c * 1.12], "band") * a for c, a in ((620, 1), (1080, .7), (2500, .25)))
    return y * np.minimum(t(d) / .015, 1) * np.exp(-t(d) * 7)
for i in range(3): salvar(f"dor_{i+1}", voz(118 + 16 * i, .32 + .05 * i, .35), .5)
x = np.zeros(int(SR * 1.1))
for em in (0, .3, .6): por(x, filtro(branco(.16) * np.sin(np.pi * t(.16) / .16) ** 2, [250, 800], "band") + .5 * np.sin(2 * np.pi * np.cumsum(170 + 130 * t(.16) / .16) / SR) * np.sin(np.pi * t(.16) / .16), em)
por(x, filtro(branco(.4) * np.sin(np.pi * t(.4) / .4), 1800, "high"), .72, .12)
salvar("cafe", x, .5)

def ogg(nome, st, p=.8, q=4):
    st = st / np.abs(st).max() * p; w = f"/tmp/{nome}.wav"
    wavfile.write(w, SR, (st * 32767).astype(np.int16)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-q:a", str(q), f"{SAIDA}/{nome}.ogg"], check=True)
def emenda(x, d=1.0):
    n = int(SR * d); r = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = x[:n] * np.sqrt(r) + x[-n:] * np.sqrt(1 - r); return y

can = []
for _ in range(2):
    x = filtro(branco(13), [500, 6500], "band") * .5 + filtro(branco(13), 380) * .7
    for _ in range(420):
        f = 900 + 2600 * rng.random(); por(x, np.sin(2 * np.pi * f * t(.03)) * dec(.03, 160), 12.9 * rng.random(), .5 + rng.random())
    can.append(emenda(x))
ogg("chuva", np.stack(can, 1), .5)

# trilha: baixo, violao de nylon, vassourinha e um piano eletrico cansado, em la menor
BPM = 78; B = 60 / BPM; COMP = 16; TOT = COMP * 4 * B
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def corda(m, d, brilho=.5, g=1.0):
    n = int(SR / hz(m)); buf = filtro(rng.standard_normal(n), 800 + 5000 * brilho, ordem=1); out = np.empty(int(SR * d))
    a = .996 if m < 50 else .994
    for i in range(0, len(out), n):
        k = min(n, len(out) - i); out[i:i + k] = buf[:k]; buf = a * (.5 * buf + .5 * np.roll(buf, 1))
    return norm(out) * g * np.minimum(1, np.linspace(d * 12, 0, len(out)))
def rhodes(m, d, g):
    f = hz(m); e = np.exp(-t(d) * 1.4)
    return np.sin(2 * np.pi * f * t(d) + 1.3 * np.exp(-t(d) * 5) * np.sin(2 * np.pi * 2 * f * t(d))) * e * np.minimum(1, t(d) / .006) * (1 + .18 * np.sin(2 * np.pi * 4.6 * t(d))) * g * np.minimum(1, np.linspace(d * 8, 0, len(e)))
acordes = [(45, [60, 64, 67, 71]), (45, [60, 64, 67, 71]), (50, [60, 65, 69, 76]), (50, [60, 65, 69, 76]), (47, [57, 62, 65, 69]), (52, [56, 62, 65, 71]), (45, [60, 64, 67, 71]), (52, [56, 62, 65, 71])]
E, D = np.zeros(int(SR * (TOT + 4))), np.zeros(int(SR * (TOT + 4)))
def toca(x, em, pan, g):
    por(E, x, em, g * (1 - pan)); por(D, x, em, g * pan)
for c in range(COMP):
    raiz, notas = acordes[c % 8]; ini = c * 4 * B
    for bt, m, g in ((0, raiz - 12, 1), (1.5, raiz - 5, .7), (2, raiz - 5, .85), (3.5, acordes[(c + 1) % 8][0] - 13, .7)): toca(corda(m, 1.5 * B, .12), ini + bt * B, .5, g * .8)
    for bt, g in ((0, .8), (1, .6), (1.75, .7), (2.5, .75), (3.25, .6)):
        for j, m in enumerate(notas): toca(corda(m, .9 * B, .45), ini + bt * B + j * .011, .32, g * .17)
    for bt in np.arange(0, 4, .5):
        d = .3; toca(filtro(branco(d), 3800, "high") * np.sin(np.pi * t(d) / d) ** 1.5, ini + bt * B + (.03 if bt % 1 else 0), .68, .035 if bt % 1 else .02)
    for bt in (1, 3): toca(filtro(branco(.12) * dec(.12, 40), [1800, 7000], "band"), ini + bt * B, .6, .07)
    toca(np.sin(2 * np.pi * 52 * t(.25)) * dec(.25, 16), ini, .5, .45)
    if c >= 8:
        frase = [[(0, 76, 1.5), (2, 74, .5), (2.5, 72, 1.5)], [(1, 71, .5), (1.5, 72, 2)], [(0, 77, 1), (1.5, 76, .5), (2, 74, 2)], [(1, 69, 3)], [(0, 74, 1.5), (2, 72, .5), (2.5, 71, 1.5)], [(.5, 68, .5), (1, 71, .5), (1.5, 74, 2.5)], [(0, 72, 1), (1.5, 71, .5), (2, 69, 2)], [(1, 68, 1), (2, 71, 2)]][c - 8]
        for bt, m, dd in frase: toca(rhodes(m, dd * B + .5, 1), ini + bt * B, .66, .2)
    elif c % 2 == 0:
        for m in notas[1:]: toca(rhodes(m, 6 * B, 1), ini, .64, .055)
n = int(SR * TOT)
for ch in (E, D): ch[:len(ch) - n] += ch[n:]
ir = [filtro(branco(1.6) * dec(1.6, 4.5), 2600) for _ in range(2)]
mix = []
for ch, i in zip((E, D), ir):
    ch = ch[:n]; cauda = fftconvolve(np.concatenate([ch, ch]), i)[n:2 * n]; mix.append(ch + norm(cauda, np.abs(ch).max()) * .22)
ogg("trilha", np.stack(mix, 1), .8, 4)
