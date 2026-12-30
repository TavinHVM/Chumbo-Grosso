"""Molde de cabeca com muitas formas, montado com a malha e os alvos do MakeHuman (CC0). Gera molde.npz: pontos, faces, folha (UV) propria, formas de identidade e de expressao.
Uso: python molde.py <pasta makehuman/data> <saida.npz>"""
import sys, os, glob, numpy as np
D = sys.argv[1] + "/"
def base():
    V, VT, F, FT, G, g = [], [], [], [], [], ""
    for l in open(D + "3dobjs/base.obj"):
        s = l.split()
        if not s: continue
        if s[0] == "v": V.append([float(x) for x in s[1:4]])
        elif s[0] == "vt": VT.append([float(x) for x in s[1:3]])
        elif s[0] == "g": g = s[1]
        elif s[0] == "f": q = [p.split("/") for p in s[1:]]; F.append([int(p[0]) - 1 for p in q]); FT.append([int(p[1]) - 1 for p in q]); G.append(g)
    return map(np.array, (V, VT, F, FT, G))
def alvo(f, n):
    d = np.zeros((n, 3), np.float32)
    for l in open(f):
        if l[0] == "#" or not l.strip(): continue
        s = l.split(); d[int(s[0])] = [float(x) for x in s[1:4]]
    return d
V, VT, F, FT, G = base(); n = len(V); T_ = D + "targets/"
b = G == "body"; y = V[:, 1]; ok = (y > 5.30) & (np.abs(V[:, 0]) < 1.45); fb = b & ok[F].all(1)
partes = [("pele", fb)] + [(p, G == "helper-" + p) for p in ("l-eye", "r-eye", "tongue", "upper-teeth", "lower-teeth", "l-eyelashes-1", "l-eyelashes-2", "r-eyelashes-1", "r-eyelashes-2")]
us = np.unique(np.concatenate([F[m].ravel() for _, m in partes])); novo = np.full(n, -1); novo[us] = np.arange(len(us))
nomes, B = [], []
def poe(nome, d):
    d = d[us]
    if np.abs(d).max() > .004: nomes.append(nome); B.append(d)
al = lambda f: alvo(T_ + f + ".target", n)
# gente media: homem e mulher jovens das tres etnias, em volta da media; velhice e peso como formas
R = {(e, s, i): al(f"macrodetails/{e}-{s}-{i}") for e in ("african", "asian", "caucasian") for s in ("male", "female") for i in ("young", "old")}
med = {s: np.mean([R[e, s, "young"] for e in ("african", "asian", "caucasian")], 0) + al(f"macrodetails/universal-{s}-young-averagemuscle-averageweight") for s in ("male", "female")}
for e in ("african", "asian", "caucasian"): m_ = np.mean([R[q, s, "young"] for q in ("african", "asian", "caucasian") for s in ("male", "female")], 0); poe("etnia-" + e, np.mean([R[e, s, "young"] for s in ("male", "female")], 0) - m_)
poe("homem-mulher", med["male"] - med["female"])
for s in ("male", "female"): poe("velho-" + s, np.mean([R[e, s, "old"] - R[e, s, "young"] for e in ("african", "asian", "caucasian")], 0)); [poe(f"peso-{s}-{w}", al(f"macrodetails/universal-{s}-young-averagemuscle-{w}weight") - al(f"macrodetails/universal-{s}-young-averagemuscle-averageweight")) for w in ("min", "max")]
for p in ("head", "forehead", "eyebrows", "eyes", "nose", "mouth", "chin", "cheek", "ears", "neck", "asym"):
    for f in sorted(glob.glob(T_ + p + "/*.target")):
        q = os.path.basename(f)[:-7]
        if "breast" in q or "trunk" in q: continue
        poe(q, alvo(f, n))
E_n, E_ = [], []
for f in sorted(glob.glob(T_ + "expression/units/caucasian/*.target")): E_n.append(os.path.basename(f)[:-7]); E_.append(alvo(f, n)[us])

# ---------------------------------------------------------------- folha (UV) propria: rosto grande no meio, olho ampliado, resto espremido
def ilhas(Ft):
    pai = np.arange(len(VT))
    def acha(i):
        while pai[i] != i: pai[i] = pai[pai[i]]; i = pai[i]
        return i
    for f in Ft:
        a = acha(f[0])
        for q in f[1:]: pai[acha(q)] = a
    return np.array([acha(f[0]) for f in Ft])
Fp, FTp = F[fb], FT[fb]; il = ilhas(FTp)
oco = np.array([(np.abs(V[f][:, 0]).min() > .1) & (V[f][:, 1].min() > 7.05) & (V[f][:, 1].max() < 7.5) & (np.unique(il, return_counts=True)[1][np.unique(il).searchsorted(i)] < 350) for f, i in zip(Fp, il)]); Fp, FTp, il = Fp[~oco], FTp[~oco], il[~oco]      # o fundo da orbita nao aparece
ids, ct = np.unique(il, return_counts=True); print("ilhas da pele", dict(zip(ids.tolist(), ct.tolist())))
uv = np.zeros((len(VT), 2)); cen = {}
for i in ids:
    print('  ilha', i, V[Fp[il == i]].reshape(-1, 3).min(0).round(2), V[Fp[il == i]].reshape(-1, 3).max(0).round(2))
    k = np.unique(FTp[il == i]); q = VT[k]; ymed = V[Fp[il == i]][..., 1].mean()
    if ct[ids == i][0] > 2000: grande = i; ku = k; g = np.stack([1 - (q[:, 1] - q[:, 1].min()) / np.ptp(q[:, 1]), (q[:, 0] - q[:, 0].min()) / np.ptp(q[:, 0])], 1)      # deitada na folha original: gira
    else: cen[i] = (k, q, ymed)
def dens(x, c, s, k):
    """aumenta k vezes perto de c"""
    t = np.linspace(0, 1, 4001); d = 1 + (k - 1) * np.exp(-((t - c) / s) ** 2); a = np.cumsum(d); a = (a - a[0]) / (a[-1] - a[0]); return np.interp(x, t, a)
pos_uv = {}
for f, ft in zip(Fp[il == grande], FTp[il == grande]):
    for a, b_ in zip(f, ft): pos_uv[b_] = a
P_uv = V[[pos_uv[i] for i in ku]]
if np.corrcoef(P_uv[:, 0], g[:, 0])[0, 1] < 0: g[:, 0] = 1 - g[:, 0]      # u cresce com x: lado esquerdo da pessoa fica a direita da folha
frente = (P_uv[:, 2] > 1.0) & (np.abs(P_uv[:, 0]) < .6); vc = float(np.median(g[frente, 1])); g[:, 0] = dens(g[:, 0], .5, .17, 3.4); g[:, 1] = dens(g[:, 1], vc, .24, 2.0)
def incha(g, c, R, p):
    """lente de aumento sem dobrar: r vira R (r/R)^p dentro do raio"""
    d = (g - c) / R; r = np.linalg.norm(d, axis=1); k = np.where(r < 1, np.maximum(r, 1e-6) ** (p - 1), 1.); q = np.clip((r - .0) / 1., 0, 1); return c + (g - c) * k[:, None]
perto = lambda p, n: g[np.argsort(np.linalg.norm(P_uv - p, axis=1))[:n]].mean(0)
for s_ in ("l", "r"): e = V[np.unique(F[G == f"helper-{s_}-eye"])].mean(0); k = np.argsort(np.linalg.norm(P_uv - (e + [0, 0, .12]), axis=1))[:60]; g = incha(g, g[k].mean(0), np.array([.068, .105]), .60)
bo = V[np.unique(F[G == "helper-upper-teeth"])]; g = incha(g, perto(np.array([0, bo[:, 1].min(), 1.62]), 24), np.array([.080, .115]), .78)
uv[ku] = np.stack([.008 + .984 * (g[:, 0] - g[:, 0].min()) / np.ptp(g[:, 0]), .006 + .764 * (g[:, 1] - g[:, 1].min()) / np.ptp(g[:, 1])], 1)
x = .36
print({i: round(float(c[2]), 2) for i, c in cen.items()})
for i, (k, q, ym) in sorted(cen.items(), key=lambda c: -c[1][2]):      # primeiro a boca por dentro, depois a faixa do pescoco

    w = (q - q.min(0)) / np.ptp(q, axis=0); w[:, 1] = 1 - w[:, 1]; cab = (.36, .13) if ym < 6.3 else (.15, .13); uv[k] = [x, .86] + w * cab; x += cab[0] + .01
T1 = uv[FTp]; e1, e2 = T1[:, 1] - T1[:, 0], T1[:, 2] - T1[:, 0]; ar = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; print("faces viradas na folha", int((np.sign(ar) != np.sign(np.median(ar))).sum()), "de", len(ar)); UVq = uv[FTp]
print(len(us), "pontos", len(nomes), "formas", len(E_n), "expressoes")
sai = dict(ilha=np.where(il == grande, 0, np.where(np.array([V[f][:, 2].max() for f in Fp]) * 0 + np.isin(il, [i for i, (k, q, ym) in cen.items() if ym < 6.3]), 1, 2)).astype(np.int32), UV_pele=UVq.astype(np.float32), V=V[us] * .1, med_h=med["male"][us] * .1, med_m=med["female"][us] * .1, B=np.array(B, np.float32) * .1, nomes=np.array(nomes), E=np.array(E_, np.float32) * .1, E_nomes=np.array(E_n), VT=VT)
sai["F_pele"] = novo[Fp]
for p, m in partes[1:]: sai["F_" + p] = novo[F[m]]
np.savez(sys.argv[2], **sai)
