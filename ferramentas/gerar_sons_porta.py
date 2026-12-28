"""Porta de madeira velha e portao de correr, feitos por sintese. Uso: python gerar_sons_porta.py"""
import os, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR = 44100; S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sons"); rng = np.random.default_rng(5)
def faixa(x, a, b, o=2): return sosfilt(butter(o, [a, b], "band", fs=SR, output="sos"), x)
def modos(n, fs, ds, gs): t = np.arange(n) / SR; return sum(g * np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t / d) for f, d, g in zip(fs, ds, gs))
def bota(y, x, t, g=1.): i = int(t * SR); k = min(len(x), len(y) - i); y[i:i + k] += x[:k] * g
def pancada(g=1.): n = int(.35 * SR); t = np.arange(n) / SR; return g * (modos(n, (74, 118, 176, 263, 410, 590), (.09, .07, .05, .035, .025, .015), (1, .8, .55, .4, .22, .14)) + .5 * faixa(rng.normal(size=n), 200, 2600) * np.exp(-t / .012))
def clique(g=1.): n = int(.08 * SR); t = np.arange(n) / SR; return g * (modos(n, (1850, 2960, 4210, 5730), (.012, .009, .007, .005), (.6, .5, .35, .2)) + faixa(rng.normal(size=n), 1500, 7000) * np.exp(-t / .003))
def rangido(dur, f0, f1):
    """gruda e solta: pulsos irregulares batendo na madeira"""
    n = int(dur * SR); y = np.zeros(n); t = 0.
    while t < dur - .01: u = t / dur; f = f0 + (f1 - f0) * u + 14 * np.sin(u * 21); y[int(t * SR)] += .6 + .6 * rng.random(); t += (1 + rng.normal(0, .10)) / f
    r = sum(g * faixa(y, f * .93, f * 1.07, 1) for f, g in ((430, 1), (870, .9), (1340, .6), (2150, .35), (3300, .16))); return r * np.sin(np.linspace(0, np.pi, n)) ** .7
def salva(nome, y):
    e = np.zeros(len(y) + SR // 3); e[:len(y)] = y
    for d, g in ((.013, .28), (.029, .2), (.047, .14), (.083, .09)): bota(e, sosfilt(butter(1, 2400, fs=SR, output="sos"), y), d, g)
    e = np.tanh(e / np.abs(e).max() * 1.4); e[-2000:] *= np.linspace(1, 0, 2000); w = wave.open(f"{S}/{nome}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((e / np.abs(e).max() * .86 * 32767).astype(np.int16).tobytes()); w.close()
y = np.zeros(int(.9 * SR)); bota(y, clique(.5), 0); bota(y, pancada(.9), .02); r = rangido(.42, 58, 96); bota(y, r / np.abs(r).max() * .34, .09); bota(y, pancada(.55), .44); bota(y, clique(.18), .47); salva("porta", y)
n = int(1.9 * SR); y = np.zeros(n); t = np.arange(n) / SR; env = np.clip(t / .25, 0, 1) * np.clip((1.36 - t) / .12, 0, 1); rola = faixa(rng.normal(size=n), 60, 420) * 1.4 + faixa(rng.normal(size=n), 700, 2600) * .3; y += rola * env * (.75 + .25 * np.sin(2 * np.pi * 9.5 * t))
for k in np.arange(.1, 1.3, .118): bota(y, modos(5000, (310, 742, 1180, 1930), (.05, .035, .02, .012), (.5, .4, .3, .2)), k + rng.random() * .02, .5 + .4 * rng.random())
bota(y, modos(26000, (92, 187, 331, 618, 1042, 1690), (.32, .26, .2, .13, .08, .05), (1.2, 1, .8, .5, .35, .2)), 1.34, 1.5); bota(y, pancada(1.2), 1.34); bota(y, clique(.5), 0); salva("portao", y)
# folha de papel virando
n = int(.42 * SR); t = np.arange(n) / SR; y = np.zeros(n)
for k in np.concatenate([rng.normal(.10, .035, 40), rng.normal(.24, .05, 60)]).clip(.005, .38): bota(y, faixa(rng.normal(size=400), 1800, 9000) * np.exp(-np.arange(400) / 60), k, .2 + .8 * rng.random())
y += faixa(rng.normal(size=n), 900, 6000) * np.exp(-((t - .2) / .09) ** 2) * .35; salva("papel", y)
