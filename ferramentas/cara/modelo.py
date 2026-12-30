"""Cabeca = media + formas. Olho redondo de verdade, dente em arco, e a conversa entre os 478 pontos do MediaPipe e a malha."""
import os, numpy as np, cv2
from tela import *
LAB = os.environ.get("LAB_ROSTO", "/home/claude/privado/lab/")
tri = lambda F: np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
class Molde:
    def __init__(s, sexo="h", arq=None):
        M = np.load(arq or LAB + "molde.npz"); s.V0 = (M["V"] + M["med_" + sexo]).astype(np.float64); s.B = M["B"].astype(np.float64); s.nomes = [str(q) for q in M["nomes"]]; s.E = M["E"].astype(np.float64); s.enomes = [str(q) for q in M["E_nomes"]]
        s.F = M["F_pele"]; s.T = tri(s.F); s.UV = np.concatenate([M["UV_pele"][:, [0, 1, 2]], M["UV_pele"][:, [0, 2, 3]]]); s.olho = {k: np.unique(M[f"F_{k}-eye"]) for k in "lr"}; s.dente = {k: M[f"F_{k}-teeth"] for k in ("upper", "lower")}; s.usados = np.unique(s.F); s.cilio = {k: M[f"F_{k}"] for k in ("l-eyelashes-1", "l-eyelashes-2", "r-eyelashes-1", "r-eyelashes-2")}
        o = (s.V0[s.olho["l"]].mean(0) + s.V0[s.olho["r"]].mean(0)) / 2; s.V0 -= o      # origem entre os olhos
        s.ilha = np.tile(M['ilha'], 2); s.boca_dentro = np.zeros(len(s.V0), bool); s.boca_dentro[s.T[s.ilha == 2].ravel()] = True; s.fora_boca = np.zeros(len(s.V0), bool); s.fora_boca[s.T[s.ilha != 2].ravel()] = True
        s.nome = {}; ore = {}
        for k, sg in (("oe", 1), ("od", -1)):      # orelha esquerda e direita da pessoa
            q = s.usados[(s.V0[s.usados, 0] * sg > .079) & (s.V0[s.usados, 2] < -.045) & (s.V0[s.usados, 1] > -.09) & (s.V0[s.usados, 1] < .05)]; ore[k] = q; P = s.V0[q]; s.nome |= {k + "_topo": q[P[:, 1].argmax()], k + "_fora": q[(P[:, 0] * sg).argmax()], k + "_lobo": q[P[:, 1].argmin()], k + "_tras": q[P[:, 2].argmin()]}
        s.orelha = np.zeros(len(s.V0), bool)
        for q in ore.values(): s.orelha[q] = True
        s.perto_orelha = (np.abs(s.V0[:, 0]) > .066) & (s.V0[:, 2] < -.048) & (s.V0[:, 1] > -.085) & (s.V0[:, 1] < .045)
        s.olho_f = {k: M[f"F_{k}-eye"] for k in "lr"}
    def globo(s, V, k):
        """centro e raio da esfera que melhor passa pela frente do globo"""
        q = V[s.olho[k]]; q = q[q[:, 2] > np.median(q[:, 2])]; A = np.column_stack([2 * q, np.ones(len(q))]); x = np.linalg.lstsq(A, (q ** 2).sum(1), rcond=None)[0]; c = x[:3]; return c, float(np.sqrt(x[3] + c @ c))
def esfera(c, r, olhar=(0, 0, 1.), n=20, m=9, bojo=.06, abre=1.45):
    """calota da frente do olho, com a cornea de leve pra fora. UV: iris no centro, raio .5 = beirada da calota"""
    z = nrm(np.array(olhar, float)); x = nrm(np.cross([0, 1., 0], z)); y = np.cross(z, x); V, U = [c + z * r * (1 + bojo)], [(.5, .5)]
    for j in range(1, m + 1):
        a = abre * (j / m) ** 1.15; k = 1 + bojo * np.clip(1 - (a / .55) ** 2, 0, 1)
        for i in range(n): t = 2 * np.pi * i / n; V.append(c + r * k * (np.cos(a) * z + np.sin(a) * (np.cos(t) * x + np.sin(t) * y))); U.append((.5 + .5 * a / abre * np.cos(t), .5 - .5 * a / abre * np.sin(t)))
    T = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(m - 1):
        for i in range(n): a, b = 1 + j * n + i, 1 + j * n + (i + 1) % n; T += [(a, a + n, b + n), (a, b + n, b)]
    return np.array(V), np.array(T), np.array(U)
def olho_tex(px=256, iris=(.16, .10, .07), abre=1.45, raio_iris=.50, semente=1, veia=.35):
    """globo pintado: branco sujo, anel escuro, fibra da iris, pupila"""
    r = np.random.default_rng(semente); v, u = np.mgrid[0:px, 0:px].astype(np.float32) / px + .5 / px - .5; ang = np.hypot(u, v) * 2 * abre; t = np.arctan2(v, u); q = ang / raio_iris; br = np.array([.70, .655, .63], np.float32) * np.ones((px, px, 1), np.float32); br *= (1 - .30 * np.clip((ang - raio_iris) / .7, 0, 1) ** 1.5)[..., None] * np.array([1, .96, .94], np.float32) ** (np.clip((ang - raio_iris) / .5, 0, 2))[..., None]
    ve = np.zeros((px, px), np.float32)
    for _ in range(26):
        a = r.uniform(0, 6.28); ra = np.linspace(.49, r.uniform(.30, .40), 14); w = a + np.cumsum(r.normal(0, .035, 14)); P = np.stack([.5 + ra * np.cos(w), .5 + ra * np.sin(w)], 1) * px; cv2.polylines(ve, [np.int32(P * 8)], False, float(r.uniform(.2, .8)), 1, cv2.LINE_AA, 3)
    br *= 1 - (cv2.GaussianBlur(ve, (0, 0), .7) * veia)[..., None] * np.array([.12, .5, .5], np.float32)
    f = np.interp((t + np.pi) / (2 * np.pi) * 180, np.arange(181), np.append(q_ := r.random(180), q_[0])).astype(np.float32); ir = np.array(iris, np.float32) * (.70 + .65 * f * np.clip(q * 1.4, 0, 1) + .25 * np.exp(-((q - .52) / .16) ** 2))[..., None]; ir *= (1 - .72 * np.clip((q - .80) / .2, 0, 1) ** 1.6)[..., None]; pu = np.clip((.36 - q) * 16, 0, 1)[..., None]; ir = ir * (1 - pu) + .012 * pu
    m = np.clip((1.02 - q) * 11, 0, 1)[..., None]; return np.clip(br * (1 - m) + ir * m, 0, 1)
def mais_perto(V, T, P):
    """triangulo mais perto de cada ponto e o peso dos cantos"""
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; ab, ac = B - A, C - A; d00, d01, d11 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1); de = np.maximum(d00 * d11 - d01 * d01, 1e-18); ti, bi = [], []
    for p in P:
        ap = p - A; d20, d21 = (ap * ab).sum(1), (ap * ac).sum(1); v = (d11 * d20 - d01 * d21) / de; w = (d00 * d21 - d01 * d20) / de; b = np.clip(np.stack([1 - v - w, v, w], 1), 0, None); b /= b.sum(1, keepdims=True); q = A * b[:, :1] + B * b[:, 1:2] + C * b[:, 2:]; i = int(np.argmin(((q - p) ** 2).sum(1))); ti.append(i); bi.append(b[i])
    return np.array(ti), np.array(bi)
class Marcos3D:
    """cada um dos 478 pontos preso num triangulo da malha"""
    def __init__(s, M):
        a = LAB + "liga.npz"
        if not os.path.exists(a): _liga(a)
        q = np.load(a); s.t, s.b, s.inc = q["t"], q["b"], q["inc"]; s.idx = M.T[s.t]
    def __call__(s, V): return (V[s.idx] * s.b[:, :, None]).sum(1)
def pecas_teste(M, V, cor=(.44, .30, .22)):
    P = [Peca(V, M.T, M.UV, cor=cor, tipo="pele", asp=.5)]
    for k in "lr": c, r = M.globo(V, k); a, t, u = esfera(c, r); P.append(Peca(a, t, u, cor=olho_tex(), asp=.15))
    return P
def _liga(arq):
    """fotografa cabecas inventadas em varias poses, acha os pontos e ve em que lugar da malha caem"""
    from marcos import marcos; rng = np.random.default_rng(5); soma = []
    Ms = {s: Molde(s) for s in "hm"}
    for i in range(26):
        M = Ms["hm"[i % 2]]; V = M.V0 + np.tensordot(rng.normal(0, .16, len(M.B)) * (rng.random(len(M.B)) < .4), M.B, 1); y, p = rng.uniform(-.45, .45), rng.uniform(-.2, .25)
        if i < 6: y, p = (i // 2 - 1) * .12, .0
        d = rng.uniform(.45, 1.4); al = np.array([0, -.035, .04]); de = al + d * np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)]); cam = olhando(de, al, 2600 * d, 720, 860); im = foto(pecas_teste(M, V, tuple(np.array((.44, .30, .22)) * rng.uniform(.6, 1.4))), cam); r = marcos(im)
        if r is None: print("sem rosto", i); continue
        # acha o triangulo: desenha a pele e le o id
        W, H = cam.W, cam.H; buf = limpo(W, H); S = cam.proj(V)[M.T]; desenha(buf, S, M.UV, W, H); id_ = buf[0].reshape(H, W); bc = buf[1].reshape(H, W, 3); ys, xs = np.nonzero(id_ >= 0); q = np.clip(r[0][:, :2], 0, [W - 1, H - 1]); 
        from scipy.spatial import cKDTree; dd, k = cKDTree(np.stack([xs + .5, ys + .5], 1)).query(q); t = id_[ys[k], xs[k]]; b = bc[ys[k], xs[k]]; pm = (M.V0[M.T[t]] * b[:, :, None]).sum(1) if i % 2 == 0 else (Ms["h"].V0[M.T[t]] * b[:, :, None]).sum(1); pm[dd > 3] = np.nan; soma.append(pm); print(i, "erro borda", dd.max().round(1), end=" ", flush=True)
    S = np.array(soma); med = np.nanmedian(S, 0); inc = np.nanmedian(np.linalg.norm(S - med, axis=2), 0); print("\nincerteza mm", (np.nanpercentile(inc, [10, 50, 90, 99]) * 1000).round(1))
    # ponto mais perto na malha media
    M = Ms['h']; t, b = mais_perto(M.V0, M.T, med); np.savez(arq, t=t, b=b, inc=inc)
