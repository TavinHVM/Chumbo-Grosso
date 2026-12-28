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

# a chuva saiu daqui: agora e ferramentas/gerar_chuva.py. A trilha antiga da fase tambem: o jogo usa a musica do menu (gerar_musica.py)
