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
rng = np.random.default_rng(8)
def filme(x, dur, tau, corpo_f, corpo_g, chiado, corta=11000, cauda=.05):
    """A gravacao no campo tem o estalo, um buraco de silencio e so depois o eco no morro. No jogo isso parecia tiro atrasado.
    Aqui a energia so desce: estalo no zero, corpo grave colado nele e cauda curta, usando a propria gravacao como textura."""
    n = int(dur * SR); t = np.arange(n) / SR; x = f_(x[:n], 45, "high").mean(1); k = int(np.argmax(np.abs(x[:int(.03 * SR)]) > .2 * np.abs(x[:int(.03 * SR)]).max())); x = np.concatenate([x[max(k - 20, 0):], np.zeros(max(k - 20, 0))])
    alvo = .75 * np.exp(-t / .012) + .55 * np.exp(-t / tau) + cauda * np.exp(-t / (tau * 4.5)); w = int(.006 * SR); env = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same")) + 1e-5; g = np.minimum(alvo / env, 26 * (np.abs(x[:w * 4]).max())); rec = x * g
    ph = 2 * np.pi * np.cumsum(corpo_f * (1 + 2.4 * np.exp(-t / .018))) / SR; soco_ = np.sin(ph) * np.exp(-t / (tau * 1.25)) * corpo_g
    r = rng.normal(size=n); ch = (f_(r, [260, 2600], "band") * np.exp(-t / tau) * .9 + f_(r, 3200, "high") * np.exp(-t / (tau * .35)) * .5) * chiado
    y = np.tanh((rec * 1.0 + soco_ + ch) * 1.9); y[:24] *= np.linspace(0, 1, 24); y = f_(y, corta, "low", 1); e = np.ones(n); m_ = int(.12 * SR); e[-m_:] = np.linspace(1, 0, m_) ** 1.5; return (y * e)[:, None]
def lado(p, n=0, d=1.5): return pega(p, n, d)
A = "Prepared SFX/"
for i, (p, n) in enumerate([(A + "1911/A_42P.wav", 0), (A + "1911/A_42P.wav", 1), ("Master Tracks/1911/A_41.wav", 0), (A + "1911/A_34P.wav", 0)]): salva(f"tiro_{i + 1}", filme(lado(p, n), .85, .075 + .005 * i, 62 + 3 * i, .95, .5), .95, fim=.1)
for i, (p, n) in enumerate([(A + "Bersa/F_47P.wav", 0), (A + "Bersa/F_41P.wav", 0), (A + "Walther PPQ/X_39P.wav", 0), (A + "Walther PPQ/X_31P.wav", 0)]): salva(f"tiro_inimigo_{i + 1}", filme(lado(p, n), .7, .055 + .004 * i, 78 + 4 * i, .6, .45, 8500), .8, fim=.1)
for i, (p, n) in enumerate([(A + "Smith & Wesson 642/V_27P.wav", 0), (A + "Smith & Wesson 642/V_22P.wav", 0), (A + "Smith & Wesson 642/V_27P.wav", 1)]): salva(f"tiro_revolver_{i + 1}", filme(lado(p, n), .95, .095, 56 + 3 * i, 1.0, .6, 9500, .07), .95, fim=.1)
for i, (p, n) in enumerate([(A + "Mossberg/N_30P.wav", 0), (A + "Mossberg/N_26P.wav", 0), (A + "Mossberg/N_30P.wav", 1)]): salva(f"tiro_12_{i + 1}", filme(lado(p, n), 1.3, .15, 44 + 2 * i, 1.35, .85, 8000, .1), .97, fim=.2)
for i, (p, n) in enumerate([(A + "Walther PPQ/X_39P.wav", 0), (A + "Bersa/F_47P.wav", 0), (A + "Walther PPQ/X_31P.wav", 0), (A + "Bersa/F_41P.wav", 0)]): salva(f"tiro_metralha_{i + 1}", filme(lado(p, n), .42, .042, 92 + 5 * i, .55, .55, 10000, .03), .85, fim=.08)
M = "Master Tracks/1911/A_%d.wav"
x = np.zeros((int(1.15 * SR), 2))
for n, k, em, g, d in ((5, 0, .0, .8, .3), (4, 0, .40, 1., .4), (9, 0, .76, 1.1, .38)):
    y = f_(pega(M % n, k, d, .02), 120, "high"); y = y / np.abs(y).max() * g; y[-2000:] *= np.linspace(1, 0, 2000)[:, None]; i = int(em * SR); y = y[:len(x) - i]; x[i:i + len(y)] += y
salva("recarga", np.tanh(x * 1.6), .8, fim=.05); salva("vazio", pega(M % 19, 0, .25, .01), .6, fim=.1)
# bomba da 12 (ferrolho da 1911 mais grave), tambor do revolver, cartucho entrando, soco e coronhada
def grave(x, k): n = int(len(x) * k); return np.stack([np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
def monta(nome, dur, partes, pico=.8):
    x = np.zeros((int(dur * SR), 2))
    for n, k, em, g, d, lento in partes: y = grave(f_(pega(M % n, k, d, .02), 90, "high"), lento); y = y / np.abs(y).max() * g; y[-1500:] *= np.linspace(1, 0, 1500)[:, None]; i = int(em * SR); y = y[:len(x) - i]; x[i:i + len(y)] += y
    salva(nome, np.tanh(x * 1.6), pico, fim=.05)
monta("bomba", .62, ((5, 0, .0, 1., .22, 1.45), (9, 0, .22, 1.1, .3, 1.3)))
monta("cartucho", .3, ((4, 0, .0, 1., .2, 1.2),), .6)
monta("tambor", 1.5, ((5, 0, .0, .7, .2, .9), (4, 0, .35, .5, .12, .75), (4, 0, .5, .5, .12, .8), (4, 0, .64, .5, .12, .72), (4, 0, .8, .5, .12, .78), (9, 0, 1.15, 1., .3, .85)))
monta("pegar_arma", .5, ((4, 0, .0, .7, .25, 1.0), (9, 0, .12, .8, .3, 1.05)), .7)
def pancada(nome, f0, seco, osso):
    n = int(.4 * SR); t = np.arange(n) / SR; y = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.6 * np.exp(-t / .012))) / SR) * np.exp(-t / .05) + f_(rng.normal(size=n), [180, 1500], "band") * np.exp(-t / .022) * seco + f_(rng.normal(size=n), [1800, 5200], "band") * np.exp(-t / .006) * osso; y = np.tanh(y * 1.8); y[:16] *= np.linspace(0, 1, 16); salva(nome, y[:, None], .9, fim=.1)
for i in range(3): pancada(f"soco_{i + 1}", 70 + 9 * i, 1.1, .5 + .3 * i)
for i in range(2):
    n = int(.3 * SR); t = np.arange(n) / SR; c = np.exp(-((t - .1) / .045) ** 2); y = f_(rng.normal(size=n), [380 + 90 * i, 1500 + 300 * i], "band") * c; salva(f"vento_{i + 1}", y[:, None], .5, fim=.05)

# ---- segunda leva: Deserto .50, SPAS, AK, Thompson, M4 e fuzil de precisao, todas a partir das mesmas gravacoes
def leva(nome, fontes, dur, tau, fc, cg, ch, corta=11000, cauda=.05, passo=3, pico=.95):
    for i, (p, n) in enumerate(fontes): salva(f"{nome}_{i + 1}", filme(lado(A + p, n, max(1.5, dur + .1)), dur, tau * (1 + .05 * i), fc + passo * i, cg, ch, corta, cauda), pico, fim=.1)
leva("tiro_aguia", [("Smith & Wesson 642/V_22P.wav", 0), ("1911/A_34P.wav", 0), ("Smith & Wesson 642/V_27P.wav", 1)], 1.1, .12, 47, 1.35, .75, 9500, .09, 2)
leva("tiro_spas", [("Mossberg/N_26P.wav", 0), ("Mossberg/N_30P.wav", 1), ("Mossberg/N_26P.wav", 1)], 1.0, .12, 50, 1.25, .95, 9500, .08, 3)
leva("tiro_ak", [("Smith & Wesson 642/V_27P.wav", 0), ("Mossberg/N_30P.wav", 0), ("Smith & Wesson 642/V_22P.wav", 0), ("Mossberg/N_26P.wav", 0)], .55, .062, 72, .95, .85, 10500, .05, 4, .93)
leva("tiro_m4", [("Walther PPQ/X_39P.wav", 0), ("1911/A_42P.wav", 0), ("Walther PPQ/X_31P.wav", 0), ("1911/A_34P.wav", 0)], .48, .050, 98, .7, .95, 13000, .045, 5, .9)
leva("tiro_thompson", [("1911/A_42P.wav", 0), ("1911/A_42P.wav", 1), ("1911/A_34P.wav", 0), ("Bersa/F_47P.wav", 0)], .46, .055, 74, .8, .5, 8500, .04, 4, .9)
leva("tiro_awm", [("Mossberg/N_30P.wav", 0), ("Mossberg/N_26P.wav", 1)], 1.9, .20, 38, 1.5, 1.1, 10000, .16, 2, .98)
monta("pente_sai", .34, ((4, 0, .0, .7, .2, 1.0), (4, 0, .07, .45, .2, 1.3)), .6); monta("pente_entra", .36, ((4, 0, .0, .55, .1, 1.15), (9, 0, .05, 1.1, .28, 1.2)), .8); monta("ferrolho", .42, ((5, 0, .0, .9, .18, 1.0), (9, 0, .13, 1.1, .28, .95)), .8); monta("pente_cai", .4, ((4, 0, .0, .8, .2, .8), (4, 0, .11, .4, .15, .75), (4, 0, .18, .25, .12, .7)), .5)
