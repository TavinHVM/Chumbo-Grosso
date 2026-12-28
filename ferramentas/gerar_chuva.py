"""Chuva da rua: chiado de agua caindo mais uma gravacao CC0 sem o ronco grave. Uso: python gerar_chuva.py <gravacao.ogg>
Sem pingo sintetico nenhum: era ele que parecia peca de montar."""
import sys, os, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
AQUI = os.path.dirname(os.path.abspath(__file__)); SR = 44100; r = np.random.default_rng(8)
def filtro(x, f, tipo): return sosfilt(butter(2, f, tipo, fs=SR, output="sos"), x)
D = 30; N = SR * (D + 2)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", sys.argv[1], "-ar", str(SR), "-ac", "2", "/tmp/g.wav"], check=True)
g = wavfile.read("/tmp/g.wav")[1].astype(np.float64) / 32768; g = np.tile(g, (N // len(g) + 1, 1))[:N]
can = []
for c in range(2):
    b = r.normal(size=N); chiado = filtro(filtro(b, 900, "high"), 9000, "low"); corpo = filtro(filtro(r.normal(size=N), 180, "high"), 900, "low")
    onda = np.interp(np.arange(N), np.linspace(0, N, 14), 1 + .16 * r.normal(size=14).clip(-1.5, 1.5))   # a chuva aperta e afrouxa
    gr = filtro(g[:, c], 700, "high"); gr /= gr.std()
    can.append((chiado / chiado.std() * .62 + corpo / corpo.std() * .34 + gr * .60) * onda)
x = np.stack(can, 1); n = SR * 2; e = np.linspace(0, 1, n)[:, None]; y = x[:-n].copy(); y[:n] = x[:n] * np.sqrt(e) + x[-n:] * np.sqrt(1 - e)
y = np.tanh(y / y.std() * .15 * 1.1) ; wavfile.write("/tmp/chuva.wav", SR, (y * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/chuva.wav", "-q:a", "5", f"{AQUI}/../assets/sons/chuva.ogg"], check=True)
