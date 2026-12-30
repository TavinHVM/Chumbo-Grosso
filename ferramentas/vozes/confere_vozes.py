"""Confere os audios que ja sairam, do jeito que o jogo toca: volume, ponta estourada, silencio, sujeira no fim, palavra comida.
Uso: confere_vozes.py [comeco do numero, ex. 8]   Precisa do reconhecedor na pasta de trabalho. Nao substitui ouvido de gente."""
import glob, json, os, re, sys
Q = sys.argv[1] if len(sys.argv) > 1 else ""; sys.argv = sys.argv[:1] + ["--nada"]
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np
from audio import *
import gera_vozes as g
ruins, V, MB = [], [], 0
for c in sorted(glob.glob(os.path.join(g.PASTA, Q + "*.ogg"))):
    n = os.path.basename(c)[:-4]; num = int(re.sub(r"^r_", "", n).split("_")[0]); x, sr = le(c); MB += os.path.getsize(c); d = g.direcao.get(str(num), {}); r = []
    v = volume(x, sr); V.append(v); e = envelope(x, sr); topo = np.percentile(e, 95); alto = e > topo - 30
    if abs(v - ALVO) > 2.5: r.append(f"volume {v:.0f}")
    if np.abs(x).max() > .985: r.append("ponta estourada")
    if d.get("efeito") not in CHIADO:
        # sujeira no fim: um estalo curto depois que a frase ja acabou
        i = len(alto) - int(np.argmax(alto[::-1])); j = i
        while j > 0 and alto[j - 1]: j -= 1
        k = j
        while k > 0 and not alto[k - 1]: k -= 1
        if i - j <= 7 and j - k >= 15 and k > 0: r.append("estalo no fim")
        if len(e) - i > 45: r.append("silencio no fim")
        if int(np.argmax(alto)) > 15: r.append("silencio no comeco")
    ps = g.partes(num); o = g.ouve(x, sr); q = erro([" ".join(ps), " ".join(g.pra_dizer(num, p) for p in ps)], o)
    # efeito de radio engana o reconhecedor; ali a folga e maior
    if q > (.2 if d.get("efeito") else .12): r.append(f"ouvi: {o}  |  era: {' / '.join(ps)}")
    if r: ruins.append(n); print(n, "; ".join(r), flush=True)
print(f"{len(V)} audios, {MB / 2**20:.1f} MB, volume de {min(V):.1f} a {max(V):.1f} LUFS, {len(ruins)} pra olhar"); print("REFAZER", " ".join(ruins))
