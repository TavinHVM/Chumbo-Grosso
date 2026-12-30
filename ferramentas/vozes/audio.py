"""Medir, cortar, tratar e comparar audio de voz. Usado por gera_vozes.py."""
import os, re, subprocess, unicodedata
import numpy as np, soundfile as sf

ALVO = -18.0        # volume de todas as falas, em LUFS
SR = 44100
EFEITOS = {         # onde a cena pede; tudo em filtro do ffmpeg
    "telefone": "highpass=f=320,highpass=f=320,lowpass=f=3300,lowpass=f=3300,acompressor=threshold=-24dB:ratio=5:attack=4:release=60,asoftclip=type=tanh",
    "radio": "highpass=f=450,highpass=f=450,lowpass=f=2900,lowpass=f=2900,acompressor=threshold=-28dB:ratio=9:attack=2:release=50,volume=9dB,asoftclip=type=atan",
    "radio_am": "highpass=f=180,lowpass=f=4300,lowpass=f=4300,acompressor=threshold=-22dB:ratio=4:attack=5:release=80,asoftclip=type=tanh",
    "longe": "highpass=f=160,lowpass=f=4200,aecho=0.9:0.5:70|130:0.16|0.09",
    "porta": "lowpass=f=1500,lowpass=f=2600,aecho=0.9:0.6:24|41:0.18|0.10",
    "lona": "lowpass=f=1900,lowpass=f=3000",
    "abafado": "lowpass=f=2700,aecho=0.9:0.6:18|33|52:0.20|0.14|0.08"}
CHIADO = {"radio": -36.0, "radio_am": -44.0, "telefone": -50.0}

def le(c):
    a, sr = sf.read(c, dtype="float32"); return (a.mean(axis=1) if a.ndim == 2 else a), sr
def db(x): return 20 * np.log10(np.maximum(x, 1e-6))
def envelope(a, sr, passo=.01):
    n = max(1, int(sr * passo)); m = len(a) // n
    return db(np.sqrt((a[:m * n].reshape(m, n) ** 2).mean(axis=1))) if m else np.full(1, -120.0)
def limites(a, sr, abaixo=36.0):
    e = envelope(a, sr); v = e > np.percentile(e, 97) - abaixo
    return (int(np.argmax(v)), len(v) - int(np.argmax(v[::-1])), e, v) if v.any() else (0, len(e), e, v)
def maior_pausa(a, sr):
    i, f, _, v = limites(a, sr, 30.0); m = c = 0
    for x in v[i:f]:
        c = 0 if x else c + 1; m = max(m, c)
    return m * .01
def silabas(t): return max(1, len(re.findall(r"[aeiouáéíóúâêôãõàü]+", unicodedata.normalize("NFC", t.lower()))))
def corta(a, sr, antes=.03, depois=.12):
    i, f, _, _ = limites(a, sr); a = a[max(0, int((i * .01 - antes) * sr)):int((f * .01 + depois) * sr)].copy()
    n, m = min(len(a), int(.008 * sr)), min(len(a), int(.06 * sr)); a[:n] *= np.linspace(0, 1, n); a[-m:] *= np.linspace(1, 0, m)
    return a
def altura(a, sr):
    """Altura media da voz em Hz (autocorrelacao). Zero se nao achou voz"""
    n, p, fs = int(.04 * sr), int(.02 * sr), []; topo = np.percentile(envelope(a, sr), 95)
    for i in range(0, len(a) - n, p):
        q = a[i:i + n] - a[i:i + n].mean()
        if db(np.sqrt((q ** 2).mean())) < topo - 20: continue
        s = np.fft.rfft(q * np.hanning(n), 2 * n); r = np.fft.irfft(np.abs(s) ** 2); lo, hi = int(sr / 500), int(sr / 60); k = lo + int(np.argmax(r[lo:hi]))
        if r[k] > .45 * r[0]: fs.append(sr / k)
    return float(np.median(fs)) if len(fs) > 3 else 0.0
def volume(a, sr):
    import pyloudnorm as pyln
    n = int(.5 * sr); b = a if len(a) >= n else np.tile(a, n // max(1, len(a)) + 1)
    return pyln.Meter(sr).integrated_loudness(b)
def iguala(a, sr):
    v = volume(a, sr); a = a * 10 ** ((ALVO - v) / 20) if np.isfinite(v) else a; pico = np.abs(a).max()
    # grito curto passa do teto: aperta so a ponta, em vez de abaixar a fala inteira
    return np.where(np.abs(a) > .6, np.sign(a) * (.6 + .3 * np.tanh((np.abs(a) - .6) / .3)), a).astype(np.float32) if pico > .9 else a.astype(np.float32)
def ffmpeg(a, sr, filtro, tmp):
    e, s = os.path.join(tmp, "_e.wav"), os.path.join(tmp, "_s.wav"); sf.write(e, a, sr, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", e, "-af", filtro + f",aresample={SR}", "-c:a", "pcm_f32le", s], check=True); return le(s)[0]
def trata(a, sr, efeito, tmp):
    a = ffmpeg(corta(a, sr), sr, "highpass=f=65" + ("," + EFEITOS[efeito] if efeito else ""), tmp)
    if efeito in CHIADO:
        r = np.random.default_rng(3).normal(0, 1, len(a) + int(.16 * SR)).astype(np.float32); b = np.zeros_like(r); b[int(.08 * SR):int(.08 * SR) + len(a)] = a
        r = ffmpeg(r, SR, "highpass=f=500,lowpass=f=3200", tmp)[:len(b)]; b[:len(r)] += r * (np.abs(a).max() * 10 ** (CHIADO[efeito] / 20) / max(1e-6, r.std())); a = b
    return iguala(a, SR)
def grava(a, destino, tmp):
    e = os.path.join(tmp, "_f.wav"); sf.write(e, a, SR); os.makedirs(os.path.dirname(destino), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", e, "-ac", "1", "-c:a", "libvorbis", "-q:a", "3", "-map_metadata", "-1", destino], check=True)

# ------------------------------------------------ o que foi dito bate com o texto?
IGUAL = {"voce": "ce", "voces": "ces", "esta": "ta", "estou": "to", "estava": "tava", "estavam": "tavam", "para": "pra", "senhor": "sr", "ne": "", "oh": "o", "ou": "o", "ei": "", "ai": "", "ah": "", "doutor": "dr"}
def letras(t):
    t = "".join(c for c in unicodedata.normalize("NFKD", t.lower()) if not unicodedata.combining(c))
    t = re.sub(r"\d+", lambda m: numero(m[0]), t); return "".join(IGUAL.get(p, p) for p in re.sub(r"[^a-z ]+", " ", t).split())
def numero(n):
    try:
        from num2words import num2words
        s = num2words(int(n), lang="pt_BR"); return " " + "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)) + " "
    except Exception: return n
def erro(certos, ouvido):
    b = letras(ouvido); m = 9.0
    for c in certos:
        a = letras(c); d = list(range(len(b) + 1))
        for i, x in enumerate(a, 1):
            ant, d[0] = d[0], i
            for j, y in enumerate(b, 1): ant, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, ant + (x != y))
        m = min(m, d[-1] / max(1, len(a)))
    return m

# ------------------------------------------------ a amostra de gente real presta?
def exame(a, sr):
    e = envelope(a, sr); topo = np.percentile(e, 95); chao = np.percentile(e, 8); v = e > topo - 25
    ponta = np.abs(a) >= .985 * max(.5, np.abs(a).max()); clipe = int((ponta[:-2] & ponta[1:-1] & ponta[2:]).sum())
    # eco: depois que a voz para, quanto tempo o som leva pra morrer (inclinacao da queda, levada a 60 dB)
    q = []
    for i in np.flatnonzero(v[:-1] & ~v[1:]):
        t = e[i:i + 25]
        if len(t) == 25 and not v[i + 1:i + 25].any():
            u = t[:max(4, int(np.argmax(t < max(chao + 5, topo - 45))) or 25)]; s = np.polyfit(np.arange(len(u)) * .01, u, 1)[0]
            if s < -20: q.append(-60 / s)
    S = np.abs(np.fft.rfft(a[:sr * 60])).astype(np.float64) ** 2; fr = np.fft.rfftfreq(len(a[:sr * 60]), 1 / sr); banda = float(fr[min(len(fr) - 1, np.searchsorted(np.cumsum(S), .999 * S.sum()))])
    x = {"duracao": len(a) / sr, "fala": float(v.sum() * .01), "ruido": float(chao - topo), "clipe": clipe, "eco": float(np.median(q)) if len(q) > 2 else 0.0, "banda": banda, "volume": float(topo)}
    av = []
    if x["fala"] < 20: av.append(("RUIM", "pouca fala: %.0f s. Precisa de pelo menos 20, o bom e 45 ou mais" % x["fala"]))
    elif x["fala"] < 40: av.append(("aviso", "da pra usar, mas com 45 s ou mais fica melhor"))
    if x["ruido"] > -22: av.append(("RUIM", "muito barulho de fundo"))
    elif x["ruido"] > -34: av.append(("aviso", "tem barulho de fundo; vou limpar"))
    if clipe > sr * .002: av.append(("RUIM", "som estourado: gravar mais longe do microfone"))
    elif clipe > 20: av.append(("aviso", "alguns estouros"))
    if x["eco"] > .75: av.append(("RUIM", "muito eco: gravar em quarto com cama e cortina"))
    elif x["eco"] > .45: av.append(("aviso", "um pouco de eco"))
    if banda < 3500: av.append(("aviso", "som abafado, parece telefone"))
    return x, av
