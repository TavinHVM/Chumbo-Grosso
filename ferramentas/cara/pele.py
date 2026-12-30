"""Pele a partir das fotos: cada ponto da folha procura a sua cor em cada foto, tira a luz da foto (sombra larga e brilho), junta tudo e preenche o que ninguem viu."""
import numpy as np, cv2
from modelo import *
from marcos import OVAL, OLHO, BOCA_F, BOCA_D, SOBR
LU = np.array([.2126, .7152, .0722])
def mapa_uv(M, V, N, px):
    """posicao e normal de cada ponto da folha"""
    buf = limpo(px, px); U = M.UV * px; desenha(buf, np.dstack([U, np.ones(U.shape[:2])]), M.UV, px, px); t = buf[0].reshape(px, px); b = buf[1].reshape(px, px, 3); return t, b
def leva(A, M, t, b):
    A = np.asarray(A, np.float32)
    q = np.zeros((*t.shape, A.shape[1]), np.float32); k = t >= 0; q[k] = (A[M.T[t[k]]] * b[k][:, :, None]).sum(1); return q
def tem_cabelo(im, L, corte=.62):
    """mascara 0..1 do que da pra usar na testa: tira cacho e franja caidos. im linear"""
    h, w = im.shape[:2]; Y = im @ LU; esc = np.linalg.norm(L[33, :2] - L[263, :2]); k = L[:, :2]; ref = np.median([Y[int(np.clip(k[i, 1], 0, h - 1)), int(np.clip(k[i, 0], 0, w - 1))] for i in (50, 280, 117, 346, 205, 425, 9, 151, 108, 337)]); m = np.zeros((h, w), np.uint8)
    up = (k[10] - k[152]) / np.linalg.norm(k[10] - k[152]); testa = [k[i] for i in (70, 63, 105, 66, 107, 9, 336, 296, 334, 293, 300)]; pol = [p + up * esc * .055 for p in testa] + [k[300] + up * esc * 1.6 + 0, k[70] + up * esc * 1.6]; cv2.fillPoly(m, [np.int32(pol)], 255); Yb = cv2.GaussianBlur(Y.astype(np.float32), (0, 0), max(1, esc * .006)); lo = cv2.GaussianBlur(Y.astype(np.float32), (0, 0), esc * .10); bh = cv2.morphologyEx(Yb, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(esc * .16) | 1,) * 2)) - Yb; rm = ((Yb < ref * corte) | (bh > ref * .13)) & (m > 0); rm = cv2.dilate(rm.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(esc * .035) | 1,) * 2)); return 1 - cv2.GaussianBlur(rm.astype(np.float32), (0, 0), max(1, esc * .008))
def sh(n): x, y, z = n[..., 0], n[..., 1], n[..., 2]; return np.stack([np.ones_like(x), x, y, z, x * y, y * z, x * z, x * x - y * y, 3 * z * z - 1], -1)
def tira_luz(C, n, w, forte=1., brilho=.55):
    """regressao robusta de log da luz sobre a normal"""
    Y = np.maximum(C @ LU, 1e-3); k = np.nonzero(w.ravel() > .25)[0]; k = k[:: max(1, len(k) // 60000)]; S = sh(n.reshape(-1, 3)[k]); ly = np.log(Y.ravel()[k]); ww = w.ravel()[k].copy(); x = None
    for _ in range(12):
        A = S * ww[:, None]; reg = np.diag([0, .02, .02, .02, .12, .12, .12, .12, .12]) * ww.sum(); x = np.linalg.solve(A.T @ S + reg, A.T @ ly); r = ly - S @ x; s = np.median(np.abs(r)) * 1.5 + 1e-3; ww = w.ravel()[k] * np.where(r < 0, 1 / (1 + (r / s) ** 2) ** 1.5, 1 / (1 + (r / (1.6 * s)) ** 2))
    lg = np.clip(sh(n) @ x, np.percentile(S @ x, 1) - .1, np.percentile(S @ x, 99) + .1); med = np.average(S @ x, weights=ww); luz = np.exp((lg - med) * forte); return C / luz[..., None], x
def empurra(im, w):
    """preenche buraco puxando a cor de longe (piramide)"""
    ni, nw = [im * w[..., None]], [w]
    while min(nw[-1].shape) > 4: ni.append(cv2.pyrDown(ni[-1])); nw.append(cv2.pyrDown(nw[-1]))
    q = ni[-1] / np.maximum(nw[-1], 1e-5)[..., None]
    for a, b in zip(ni[-2::-1], nw[-2::-1]): q = cv2.resize(q, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_LINEAR); k = np.clip(b * 1.0, 0, 1)[..., None]; q = q * (1 - k) + a / np.maximum(b, 1e-5)[..., None] * k
    return q
def oclusao(V, T, P, N, dist=.05, n=48):
    """quanto cada ponto esta escondido, com raios (embree)"""
    from embreex import rtcore_scene as rs, rtcore as rt; from embreex.mesh_construction import TriangleMesh
    cena = rs.EmbreeScene(rt.EmbreeDevice()); TriangleMesh(cena, V[T].astype(np.float32)); r = np.random.default_rng(3); ac = np.zeros(len(P), np.float32)
    for i in range(n):
        d = r.normal(size=(len(P), 3)); d = nrm(d) + N; d = nrm(d).astype(np.float32); h = cena.run((P + N * .0006).astype(np.float32), d, query="DISTANCE"); ac += np.clip(h / dist, 0, 1) ** .7
    return ac / n
def fontes(M, A, fotos, px, cfg):
    """fotos = [dict(im, i=indice no ajuste, peso, corte)] -> pele em cor linear, sem luz"""
    t, b = mapa_uv(M, None, None, px); res = []; pele_ = t >= 0; ref = None
    for f in fotos:
        i = f["i"]; V = A.malha(i); N = normais(V, M.T); cam = A.cam(i); P = leva(V, M, t, b); n = nrm(leva(N, M, t, b)); o = cam.olho(); v = nrm(o - P); cs = (n * v).sum(-1); q = cam.proj(P.reshape(-1, 3)).reshape(px, px, 3); W, H = cam.W, cam.H; im = lin(f["im"]).astype(np.float32); K = cam.escala(2); buf = limpo(K.W, K.H); desenha(buf, K.proj(V)[M.T], M.UV, K.W, K.H); zb = buf[2].reshape(K.H, K.W); zb = cv2.erode(zb, np.ones((3, 3), np.uint8)); z = cv2.remap(zb, (q[..., 0] * 2).astype(np.float32), (q[..., 1] * 2).astype(np.float32), cv2.INTER_LINEAR); vis = (1 / q[..., 2] - 1 / np.maximum(z, 1e-6)) < .0035
        dentro = (q[..., 0] > 2) & (q[..., 0] < W - 3) & (q[..., 1] > 2) & (q[..., 1] < H - 3); uso = tem_cabelo(im, A.fotos[i].L, f.get("corte", .62)) if f.get("testa", 1) else np.ones((H, W), np.float32)
        for pol in f.get("tira", []): m_ = np.zeros((H, W), np.uint8); cv2.fillPoly(m_, [np.int32(pol)], 255); uso = uso * (1 - cv2.GaussianBlur(m_, (0, 0), 2.5).astype(np.float32) / 255)
        fica = np.ones((H, W), np.float32)
        if f.get("rosto"): m_ = np.zeros((H, W), np.uint8); cv2.fillPoly(m_, [np.int32(f["rosto"])], 255); fica = cv2.GaussianBlur(cv2.erode(m_, np.ones((5, 5), np.uint8)), (0, 0), 2.).astype(np.float32) / 255
        am = lambda a, c=cv2.INTER_CUBIC: cv2.remap(a, (q[..., 0] - .5).astype(np.float32), (q[..., 1] - .5).astype(np.float32), c, borderMode=cv2.BORDER_REPLICATE)
        C = np.maximum(am(im), 0); w = np.clip((cs - .18) / .5, 0, 1) ** 1.6 * vis * dentro * pele_ * am(uso, cv2.INTER_LINEAR) * am(fica, cv2.INTER_LINEAR); w[int(px * .80):] = 0; w = w * (1 - np.clip(leva(M.perto_orelha[:, None].astype(np.float32), M, t, b)[..., 0] * 1.5, 0, 1) * (0 if f.get('orelha') else 1))
        # luz: so em pele limpa (sem sobrancelha, olho, boca, barba)
        lim = w * f.get("regiao_luz", 1.); C2, x = tira_luz(C, n, lim * cfg["pele_limpa"], f.get("forte", .9)); res.append(dict(C=C2.astype(np.float32), w=w.astype(np.float32), peso=f.get("peso", 1.))); print("foto", i, "cobre", round(float((w > .3).sum() / pele_.sum()), 2), "luz", x.round(2))
    r0 = res[0]
    for r in res[1:]:
        k = (r["w"] > .3) & (r0["w"] > .3) & (cfg["pele_limpa"] > .6)
        if k.sum() > 500: g = np.median(r0["C"][k] / np.maximum(r["C"][k], 1e-3), 0); r["C"] = r["C"] * g; print("  ganho", g.round(2))
    # cor larga: media de todas; detalhe: a foto mais de frente pra cada pedaco
    W1 = sum(cv2.GaussianBlur(r["w"], (0, 0), px / 170) * r["peso"] for r in res) + 1e-5; e = px / 100; lar = sum(cv2.GaussianBlur(r["C"] * r["w"][..., None], (0, 0), e) * r["peso"] for r in res) / np.maximum(sum(cv2.GaussianBlur(r["w"], (0, 0), e) * r["peso"] for r in res), 1e-4)[..., None]
    pot = np.stack([(r["w"] * r["peso"]) ** 4 for r in res]); pot = np.stack([cv2.GaussianBlur(p.astype(np.float32), (0, 0), px / 500) for p in pot]); pot /= np.maximum(pot.sum(0), 1e-9); det = 0
    for r, p in zip(res, pot): l_ = cv2.GaussianBlur(r["C"] * r["w"][..., None], (0, 0), e) / np.maximum(cv2.GaussianBlur(r["w"], (0, 0), e), 1e-4)[..., None]; det = det + (np.log(np.maximum(r["C"], 2e-3)) - np.log(np.maximum(l_, 2e-3))) * p[..., None]
    w = np.clip(np.max([r["w"] * min(1, r["peso"] * 3) for r in res], 0) * 2.2, 0, 1); return np.clip(lar, 1e-3, 1) * np.exp(np.clip(det, -3, 1.2)), w.astype(np.float32), t, b, res
def pintor(M, px, L3):
    """desenha poligonos na folha a partir dos pontos do rosto: devolve funcao(lista de indices, borrao, escala)"""
    # posicao de cada ponto na folha
    U = (M.UV[L3.t] * L3.b[:, :, None]).sum(1)
    def p(ids, borra=0., infla=1., desloca=(0, 0), extra=None):
        q = U[ids] if not isinstance(ids, np.ndarray) or ids.ndim == 1 else ids; c = q.mean(0); q = c + (q - c) * infla + np.array(desloca); m = np.zeros((px, px), np.uint8); cv2.fillPoly(m, [np.int32(q * px * 16)], 255, cv2.LINE_AA, 4); return cv2.GaussianBlur(m, (0, 0), borra * px).astype(np.float32) / 255 if borra else m.astype(np.float32) / 255
    p.U = U; return p
