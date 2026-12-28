"""Trovao longe: uma pancada surda e a rolagem que vai e volta entre os predios. Uso: python gerar_trovao.py"""
import os, wave, numpy as np
from scipy.signal import butter, sosfilt
SR = 44100; S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sons"); r = np.random.default_rng(88); n = int(7.5 * SR); t = np.arange(n) / SR
pb = lambda x, f, o=2: sosfilt(butter(o, f, fs=SR, output="sos"), x)
for k in (1, 2):
    y = np.zeros(n)
    for _ in range(22 + 8 * k):      # cada pedaco do raio chega numa hora
        a = r.exponential(1.15); i = int(a * SR); m = n - i
        if m < SR: continue
        x = pb(r.normal(size=m), 60 + 240 * np.exp(-a * 1.1) * r.uniform(.5, 1.4)); y[i:] += x / np.abs(x).max() * np.exp(-np.arange(m) / SR / r.uniform(.25, .9)) * np.exp(-a * .55) * r.uniform(.3, 1)
    y += .35 * pb(r.normal(size=n), 45) / .02 * .02 * np.exp(-t / 2.4); y = y - pb(y, 24); y *= np.minimum(1, t / .03) * np.clip((7.5 - t) / 1.8, 0, 1); y = np.tanh(y / np.abs(y).max() * 1.7)
    w = wave.open(f"{S}/trovao_{k}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y / np.abs(y).max() * .8 * 32767).astype(np.int16).tobytes()); w.close()
