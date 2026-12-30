"""Acha a forma da cabeca a partir de varias fotos da mesma pessoa, com lente de perspectiva (selfie de perto engorda o nariz e some com a orelha).
Identidade comum a todas as fotos; pose, lente e expressao de cada uma. Gauss-Newton com freio (LM)."""
import numpy as np
from modelo import *
from marcos import OVAL, OLHO, BOCA_F, BOCA_D, SOBR
def rod(w):
    t = np.linalg.norm(w)
    if t < 1e-9: return np.eye(3)
    k = w / t; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def longe(P, n, ini=0):
    S = [ini]; d = np.linalg.norm(P - P[ini], axis=1)
    for _ in range(n - 1): j = int(np.argmax(d)); S.append(j); d = np.minimum(d, np.linalg.norm(P - P[j], axis=1))
    return np.array(S)
FIXO = np.diag([1., -1., -1.])      # eixo do jogo -> camera
class Foto:
    """nome, marcos (478,3) em pixel, W, H, f0 = foco provavel em pixel, sf = quanto duvidar dele; peso; contorno = [(pontos Nx2, peso)], pontos = {vertice ou nome: (x, y, peso)}"""
    def __init__(s, nome, L, W, H, f0, sf=.12, peso=1., contorno=(), pontos=(), sem=(), exp=1., fora_oval=.35):
        s.nome, s.L, s.W, s.H, s.f0, s.sf, s.peso, s.contorno, s.pontos, s.sem, s.exp, s.fora_oval = nome, L, W, H, f0, sf, peso, list(contorno), list(pontos), set(sem), exp, fora_oval
class Ajuste:
    def __init__(s, M, fotos, sa=.16, se=.30, sg=.0020, sr=.0010, prior=None, fora=("neck", "ear-shape", "asym-ear", "head-angle", "head-trans", "head-back", "asymm"), zmp=.006):
        s.M, s.fotos = M, fotos; V = M.V0; s.L3 = Marcos3D(M); s.zmp = zmp
        k = [i for i, n in enumerate(M.nomes) if not any(q in n for q in fora)]; s.kb = k; s.B = M.B[k]; s.sa = np.full(len(k), sa); s.a0 = np.zeros(len(k))
        for i, j in enumerate(k):
            n = M.nomes[j]
            if n.startswith("asym"): s.sa[i] = sa * .8
            if n.startswith(("velho", "peso")): s.sa[i] = sa * 1.2
            for q, (m, d) in (prior or {}).items():
                if n == q or n.startswith(q): s.a0[i], s.sa[i] = m, d
        # calombos: movimento livre e macio, de todos (largo) e de cada foto (fino, em volta de olho, sobrancelha e boca)
        pele = M.usados; P = V[pele]; fr = pele[(P[:, 2] > -.075) & (P[:, 1] < .10) & (P[:, 1] > -.115)]; c = fr[longe(V[fr], 170)]; s.G = s.bumpos(c, .017); L = s.L3(V)
        fin = np.array(sum((OLHO[q] + SOBR[q] for q in "de"), []) + BOCA_F + BOCA_D); cf = L[fin][longe(L[fin], 62)]; s.Gf = s.bumpos(None, .0075, cf)
        s.sg, s.sr, s.se = sg, sr, se; s.a = s.a0.copy(); s.g = np.zeros((len(s.G), 3)); s.p = []
        for f in fotos:
            q = f.L[:468, :2]; iod = np.linalg.norm(f.L[33, :2] - f.L[263, :2]); d3 = np.linalg.norm(L[33] - L[263]); z = f.f0 * d3 / max(iod, 1) * 1.0
            # pose inicial: alinha com a profundidade do mediapipe
            A = L[:468] * [1, -1, -1]; F = f.L[:468].copy(); F = F - F.mean(0); a = A - A.mean(0); U, S, Vt = np.linalg.svd(a.T @ F); D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]); R = (U @ D @ Vt).T; e = (S * np.diag(D)).sum() / (a ** 2).sum(); R0 = R @ FIXO; zc = f.f0 / e; m = f.L[:468, :2].mean(0); c3 = np.array([(m[0] - f.W / 2) / f.f0 * zc, (m[1] - f.H / 2) / f.f0 * zc, zc]); t = c3 - R0 @ L[:468].mean(0); s.p.append(dict(R=R0, t=t, lf=np.log(f.f0), e=np.zeros(len(M.E)), r=np.zeros((len(s.Gf), 3))))
    def bumpos(s, c, sig, P=None):
        V = s.M.V0; C = V[c] if P is None else P; K = np.exp(-((V[None] - C[:, None]) ** 2).sum(2) / (2 * sig ** 2)); return np.where(K > .01, K, 0)
    def forma(s): return s.M.V0 + np.tensordot(s.a, s.B, 1) + s.G.T @ s.g
    def malha(s, i, fe=1., fr=1.): p = s.p[i]; return s.forma() + fe * np.tensordot(p["e"], s.M.E, 1) + fr * s.Gf.T @ p["r"]
    def cam(s, i): p, f = s.p[i], s.fotos[i]; return Camera(p["R"], p["t"], np.exp(p["lf"]), (f.W / 2, f.H / 2), f.W, f.H)
    def silhueta(s, V, i, so=None):
        """pontos (vertices) no contorno do rosto visto desta camera"""
        T = s.M.T; o = s.cam(i).olho(); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); fr = ((o - V[T[:, 0]]) * n).sum(1) > 0; mfr = np.zeros(len(V), bool); mtr = np.zeros(len(V), bool); mfr[T[fr].ravel()] = True; mtr[T[~fr].ravel()] = True; m = mfr & mtr; y = V[:, 1]; dentro = np.zeros(len(V), bool); dentro[s.pele_ext()] = True; return np.nonzero(m & dentro)[0]
    def pele_ext(s):
        """so a pele de fora do rosto: sem orelha, boca por dentro, narina"""
        if not hasattr(s, "_pe"):
            V = s.M.V0; q = np.zeros(len(V), bool); uvc = s.M.UV.mean(1); k = uvc[:, 1] < .80; q[s.M.T[k].ravel()] = True; ore = (np.abs(V[:, 0]) > .069) & (V[:, 1] > -.075) & (V[:, 1] < .035) & (V[:, 2] < -.055); s._pe = np.nonzero(q & ~ore)[0]
        return s._pe
    def monta(s, usa_cont=True):
        """residuos e jacobiana"""
        M = s.M; na, ng = len(s.a), len(s.G) * 3; ne, nr = len(M.E), len(s.Gf) * 3; np_ = 7 + ne + nr; n = na + ng + np_ * len(s.fotos); J, r = [], []; base = s.forma(); idx, bb = s.L3.idx[:468], s.L3.b[:468]
        def base3(idv, w):      # derivada dos pontos 3D em relacao a cada grupo: idv (N,3), w (N,3)
            return (s.B[:, idv] * w[None, :, :, None]).sum(2), (s.G[:, idv] * w[None]).sum(2), (M.E[:, idv] * w[None, :, :, None]).sum(2), (s.Gf[:, idv] * w[None]).sum(2)
        if not hasattr(s, "_c"): s._c = base3(idx, bb)
        inc = s.L3.inc[:468]; oval = np.zeros(468, bool); oval[OVAL] = True
        for i, f in enumerate(s.fotos):
            p = s.p[i]; o = na + ng + np_ * i; V = base + np.tensordot(p["e"], M.E, 1) + s.Gf.T @ p["r"]; foco = np.exp(p["lf"])
            def bloco(X, D, alvo, w, normal=None):
                Q = X @ p["R"].T + p["t"]; z = Q[:, 2]; uv = foco * Q[:, :2] / z[:, None] + [f.W / 2, f.H / 2]; e = uv - alvo; N = len(X); Jq = np.zeros((N, 2, 3)); Jq[:, 0, 0] = Jq[:, 1, 1] = foco / z; Jq[:, 0, 2] = -foco * Q[:, 0] / z ** 2; Jq[:, 1, 2] = -foco * Q[:, 1] / z ** 2; JX = Jq @ p["R"]; Jm = np.zeros((N, 2, n)); Jm[:, :, :na] = np.einsum("nij,anj->nia", JX, D[0]); Jm[:, :, na:na + ng] = (JX[:, :, None, :] * D[1].T[:, None, :, None]).reshape(N, 2, -1)
                Y = X @ p["R"].T; S = np.zeros((N, 3, 3)); S[:, 0, 1], S[:, 0, 2], S[:, 1, 0], S[:, 1, 2], S[:, 2, 0], S[:, 2, 1] = Y[:, 2], -Y[:, 1], -Y[:, 2], Y[:, 0], Y[:, 1], -Y[:, 0]; Jm[:, :, o:o + 3] = Jq @ S; Jm[:, :, o + 3:o + 6] = Jq; Jm[:, :, o + 6] = uv - [f.W / 2, f.H / 2]; Jm[:, :, o + 7:o + 7 + ne] = np.einsum("nij,anj->nia", JX, D[2]); Jm[:, :, o + 7 + ne:o + np_] = (JX[:, :, None, :] * D[3].T[:, None, :, None]).reshape(N, 2, -1)
                if normal is not None: e = (e * normal).sum(1, keepdims=True); Jm = np.einsum("ni,nij->nj", normal, Jm)[:, None]
                h = np.linalg.norm(e, axis=1) * w; w = w * np.where(h > 2, np.sqrt(2 / np.maximum(h, 1e-9)), 1); r.append((e * w[:, None]).ravel()); J.append((Jm * w[:, None, None]).reshape(-1, n))
            X = (V[idx] * bb[:, :, None]).sum(1); z0 = (X @ p["R"].T + p["t"])[:, 2].mean(); pmm = foco / z0 * .001; sig = pmm * np.sqrt((np.where(np.isnan(inc), .01, inc) * 1000 * .6) ** 2 + 1.0 ** 2); w = f.peso / sig; w[oval] *= f.fora_oval
            for q in f.sem: w[q] = 0
            k = w > 0; bloco(X[k], [d[:, k] for d in s._c], f.L[:468, :2][k], w[k])
            if s.zmp:      # profundidade do mediapipe, de leve
                zc = (X @ p["R"].T)[:, 2]; zm = f.L[:468, 2] / foco * z0; zc, zm = zc - zc[k].mean(), zm - zm[k].mean(); q = k & ~oval; Jm = np.zeros((q.sum(), n)); R2 = p["R"][2]; Jm[:, :na] = (s._c[0][:, q] @ R2).T; Jm[:, na:na + ng] = (s._c[1][:, q].T[:, :, None] * R2).reshape(q.sum(), -1); Jm -= Jm.mean(0); wz = f.peso / s.zmp * .35; r.append((zc - zm)[q] * wz); J.append(Jm * wz)
            if usa_cont and f.contorno:
                sv = s.silhueta(V, i); pv = s.cam(i).proj(V[sv])[:, :2]
                for C, wc in f.contorno:
                    C = np.asarray(C, float); tg = np.gradient(C, axis=0); tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9); nn = np.stack([-tg[:, 1], tg[:, 0]], 1); d = np.linalg.norm(C[:, None] - pv[None], axis=2); j = d.argmin(1); q = d[np.arange(len(C)), j] < 22 * pmm
                    if q.sum() < 3: continue
                    v = sv[j[q]]; idv = np.repeat(v[:, None], 3, 1); wv = np.tile([1., 0, 0], (len(v), 1)); bloco(V[v], base3(idv, wv), C[q], np.full(len(v), wc / (1.2 * pmm)) * f.peso, nn[q])
            for v, x, y_, wp in f.pontos: v = np.array([M.nome.get(v, v)]); bloco(V[v], base3(np.repeat(v[:, None], 3, 1), np.array([[1., 0, 0]])), np.array([[x, y_]]), np.array([wp / (1.2 * pmm)]))
        d = np.zeros(n); alvo = np.zeros(n); d[:na] = 1 / s.sa; alvo[:na] = s.a0; d[na:na + ng] = 1 / s.sg; x = np.zeros(n); x[:na] = s.a; x[na:na + ng] = s.g.ravel()
        for i, f in enumerate(s.fotos): o = na + ng + np_ * i; p = s.p[i]; d[o + 6] = 1 / f.sf; alvo[o + 6] = np.log(f.f0); x[o + 6] = p["lf"]; d[o + 7:o + 7 + ne] = 1 / (s.se * max(f.exp, 1e-3)); x[o + 7:o + 7 + ne] = p["e"]; d[o + 7 + ne:o + np_] = 1 / (s.sr * max(f.exp, 1e-3)); x[o + 7 + ne:o + np_] = p["r"].ravel()
        s._np = np_; return np.concatenate(r), np.concatenate(J), d, (x - alvo) * d
    def resolve(s, voltas=14, conta=False):
        lam = 1e-3
        for v in range(voltas):
            r, J, d, pr = s.monta(v > 3); H = J.T @ J; H[np.diag_indices(len(H))] += d ** 2 + 1e-6; g = J.T @ r + d * pr
            for tent in range(4):
                H2 = H.copy(); H2[np.diag_indices(len(H))] *= 1 + lam; dx = -np.linalg.solve(H2, g); velho = s.guarda(); s.soma(dx); r2, _, _, pr2 = s.monta(v > 3); c0, c1 = (r @ r + pr @ pr), (r2 @ r2 + pr2 @ pr2)
                if c1 < c0 * 1.02: lam = max(lam * .4, 1e-5); break
                s.volta(velho); lam *= 6
            if conta: print(v, round(c0), round(c1), end=" | ")
        if conta: print()
        return s
    def guarda(s): return s.a.copy(), s.g.copy(), [{k: np.copy(v) for k, v in p.items()} for p in s.p]
    def volta(s, q): s.a, s.g, s.p = q
    def soma(s, dx):
        na, ng = len(s.a), len(s.G) * 3; s.a = s.a + dx[:na]; s.g = s.g + dx[na:na + ng].reshape(-1, 3); ne = len(s.M.E)
        for i, p in enumerate(s.p): o = na + ng + s._np * i; p["R"] = rod(dx[o:o + 3]) @ p["R"]; p["t"] = p["t"] + dx[o + 3:o + 6]; p["lf"] = p["lf"] + dx[o + 6]; p["e"] = p["e"] + dx[o + 7:o + 7 + ne]; p["r"] = p["r"] + dx[o + 7 + ne:o + s._np].reshape(-1, 3)
    def relato(s):
        for i, f in enumerate(s.fotos):
            V = s.malha(i); X = s.L3(V)[:468]; c = s.cam(i); q = c.proj(X); e = np.linalg.norm(q[:, :2] - f.L[:468, :2], axis=1); z = 1 / q[:, 2].mean(); mm = e / c.f * z * 1000; k = np.setdiff1d(np.arange(468), OVAL + list(f.sem)); D = c.olho(); print(f"{f.nome}: distancia {np.linalg.norm(D):.2f} m, foco {c.f:.0f} px, giro {np.degrees(np.arctan2(D[0], D[2])):.0f}, alto {np.degrees(np.arcsin(D[1] / np.linalg.norm(D))):.0f}, erro mediano {np.median(mm[k]):.1f} mm, 90% {np.percentile(mm[k], 90):.1f}")
