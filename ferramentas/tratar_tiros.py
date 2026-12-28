"""Corta e trata gravacoes de arma de verdade (The Free Firearm Sound Library, CC0).
Uso: python tratar_tiros.py <copia do repositorio FreeFirearmsSFXLibrary> [so listar]"""
import sys, os, subprocess, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt
from scipy.io import wavfile
R = sys.argv[1]; SR = 44100; S = os.path.dirname(os.path.abspath(__file__)) + "/../assets/sons/"
def le(p):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{R}/{p}", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()
def ataques(x, min_s=.35, lim=.25):
    m = np.abs(x).max(1); w = SR // 500; e = m[:len(m) // w * w].reshape(-1, w).max(1); pico = e.max(); out = []
    for i in range(1, len(e)):
        if e[i] > lim * pico and e[max(0, i - 25):i].max(initial=0) < .35 * e[i] and (not out or i * w - out[-1] > min_s * SR): out.append(i * w)
    return out, pico
if len(sys.argv) > 2:
    for d in ("Prepared SFX", "Master Tracks"):
        for b, _, fs in os.walk(f"{R}/{d}"):
            for f in sorted(fs):
                p = os.path.relpath(f"{b}/{f}", R); x = le(p); a, pk = ataques(x); print(p, round(len(x) / SR, 2), "pico %.2f" % pk, [round(i / SR, 2) for i in a])
    sys.exit()
f_ = lambda x, f, t, o=2: sosfilt(butter(o, f, t, fs=SR, output="sos"), x, axis=0)
def pega(p, n, dur, antes=.004):
    x = le(p); a, _ = ataques(x); i = a[min(n, len(a) - 1)]; w = SR // 500; j = i + int(np.argmax(np.abs(x[i:i + w * 3]).max(1) > .12 * np.abs(x[i:i + w * 6]).max())) - int(antes * SR); y = x[max(j, 0):j + int(dur * SR)]; return np.vstack([y, np.zeros((max(0, int(dur * SR) - len(y)), 2), np.float32)])
def salva(n, x, pico=.92, mono=True, fim=.25):
    x = x.mean(1) if mono else x; k = int(fim * SR); e = np.ones(len(x)); e[-k:] = np.linspace(1, 0, k) ** 1.6; x = x * (e if x.ndim == 1 else e[:, None]); wavfile.write(f"{S}{n}.wav", SR, (x / np.abs(x).max() * pico * 32767).astype(np.int16))
def soco(x, ganho, corpo=.5, corta=11000):
    """aproxima do que se ouve em filme: segura o estalo, levanta o corpo e a cauda"""
    x = f_(x, 42, "high"); x = x / np.abs(x).max(); e = np.abs(x).max(1); a = np.exp(-1 / (.045 * SR)); env = np.empty_like(e); v = 0.
    for i, q in enumerate(e): v = q if q > v else v * a + q * (1 - a); env[i] = v
    g = (env + .02) ** -.45; x = x * (g / g.max())[:, None] * 1.0; x = x / np.abs(x).max(); x = np.tanh(x * ganho); x += corpo * f_(x, 170, "low"); return f_(x, corta, "low", 1)
T = [("Prepared SFX/1911/A_42P.wav", 0), ("Prepared SFX/1911/A_42P.wav", 1), ("Master Tracks/1911/A_41.wav", 0), ("Prepared SFX/1911/A_34P.wav", 0)]
for i, (p, n) in enumerate(T): salva(f"tiro_{i + 1}", soco(pega(p, n, 1.7), 3.2, .7), .95, fim=.6)
E_ = [("Prepared SFX/Bersa/F_47P.wav", 0), ("Prepared SFX/Bersa/F_41P.wav", 0), ("Prepared SFX/Smith & Wesson 642/V_27P.wav", 0), ("Prepared SFX/Walther PPQ/X_39P.wav", 0)]
for i, (p, n) in enumerate(E_): salva(f"tiro_inimigo_{i + 1}", soco(pega(p, n, 1.4), 2.4, .4, 8000), .8, fim=.5)
M = "Master Tracks/1911/A_%d.wav"
x = np.zeros((int(1.15 * SR), 2))
for n, k, em, g, d in ((5, 0, .0, .8, .3), (4, 0, .40, 1., .4), (9, 0, .76, 1.1, .38)):
    y = f_(pega(M % n, k, d, .02), 120, "high"); y = y / np.abs(y).max() * g; y[-2000:] *= np.linspace(1, 0, 2000)[:, None]; i = int(em * SR); y = y[:len(x) - i]; x[i:i + len(y)] += y
salva("recarga", np.tanh(x * 1.6), .8, fim=.05); salva("vazio", pega(M % 19, 0, .25, .01), .6, fim=.1)
