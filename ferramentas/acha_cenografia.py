"""Acha parede de cenario: fachada alta sem telhado nem corpo atras, vista de onde o jogador anda. Uso: python acha_cenografia.py <pasta pontos> [fase...]"""
import sys, json, collections
import numpy as np
from espalha_marcas import Olho, JEITO
def acha(f, pts):
    ol = Olho(f); r = np.random.default_rng(5); pts = np.array(pts, float); up = np.array([0, 1., 0]); p = pts[r.integers(len(pts), size=60000)] + up * r.uniform(1.4, 2.6, 60000)[:, None]; a = r.uniform(0, 2 * np.pi, 60000); e = r.uniform(-.02, .55, 60000); d = np.stack([np.cos(a), e, np.sin(a)], 1); D, F = ol.tiro(p, d); d /= np.linalg.norm(d, axis=1, keepdims=True); ok = np.isfinite(D); p, d, D, F = p[ok], d[ok], D[ok], F[ok]; q = p + d * D[:, None]; n = ol.nf[F]; n = np.where((n * d).sum(1)[:, None] > 0, -n, n); ve = np.abs(n[:, 1]) < .1; q, n, F, p = q[ve], n[ve], F[ve], p[ve]
    # topo da parede: sobe ate a parede acabar
    topo = np.full(len(q), 99.)
    for h in np.arange(12, -.1, -.25):
        o = q + n * .15; o[:, 1] = q[:, 1] + h; D2, _ = ol.tiro(o, -n, 5); topo = np.where((np.abs(D2 - .15) < .12) & (topo > 90), q[:, 1] + h, topo)
    chao, _ = ol.tiro(q + n * .5, np.repeat(-up[None], len(q), 0)); base = np.where(np.isfinite(chao), q[:, 1] - chao, 0); alt = topo - base
    # corpo atras: olhando de cima, um metro e meio pra dentro, tem telhado perto da altura do topo?
    tem = np.zeros(len(q), bool)
    for k in (.7, 1.5): o = q - n * k; o[:, 1] = topo + 14; D3, _ = ol.tiro(o, np.repeat(-up[None], len(q), 0), 60); tem |= np.isfinite(D3) & (o[:, 1] - D3 > topo - 2.2)
    ruim = (alt > 3.1) & (alt < 40) & ~tem; C = collections.Counter(); nomes = [ol.nomes[ol.mat[i]] for i in F]
    for i in np.where(ruim)[0]: C[(nomes[i], *(np.round(n[i, [0, 2]]).astype(int).tolist()), *(np.round(q[i, [0, 2]] / 3) * 3).astype(int).tolist(), round(float(topo[i]), 0))] += 1
    print(f, "vistas", len(q), "sem corpo", int(ruim.sum())); [print("   ", c, k) for k, c in C.most_common(28) if c > 12]
for f in sys.argv[2:] or JEITO: acha(f, json.load(open(f"{sys.argv[1]}/pontos_{f}.json")))
