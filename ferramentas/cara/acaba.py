"""Da forma ajustada e das cores tiradas das fotos ate a cabeca do jogo: endireita, encaixa no pescoco do corpo, pinta o que faltou, olho, dente, relevo, oclusao e aspereza."""
import numpy as np, cv2
from modelo import *
from pele import *
from marcos import OVAL, OLHO, BOCA_F, BOCA_D, SOBR
def giro(ax, g): a = np.radians(g); c, s = np.cos(a), np.sin(a); return {"x": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), "y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), "z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[ax]
def suave(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def pescoco(V, M, ref, y0, y1, fundo):
    """leva o pescoco novo pra cima do pescoco do corpo: mesmo raio em cada direcao (tabela angulo x altura), com passagem macia"""
    Vr, Tr = ref; W = V.copy(); k = np.nonzero(M.fora_boca & (V[:, 1] < y1))[0]; ys = np.linspace(fundo, y1 + .01, 26); baixo = Vr[Vr[:, 1] < fundo + .07]; z0 = (baixo[:, 2].min() + baixo[:, 2].max()) / 2; A, B, C = Vr[Tr[:, 0]], Vr[Tr[:, 1]], Vr[Tr[:, 2]]; e1, e2 = B - A, C - A; na = 72; R = np.full((na, len(ys)), np.nan)
    for i in range(na):
        t_ = 2 * np.pi * i / na; d = np.array([np.sin(t_), 0, np.cos(t_)]); h = np.cross(d, e2); a = (e1 * h).sum(1); a = np.where(np.abs(a) < 1e-12, 1e-12, a)
        for j, y in enumerate(ys):
            s_ = np.array([0, y, z0]) - A; u = (s_ * h).sum(1) / a; q = np.cross(s_, e1); w = (q @ d) / a; t = (e2 * q).sum(1) / a; ok = (u > -1e-3) & (w > -1e-3) & (u + w < 1.001) & (t > 0); R[i, j] = t[ok].max() if ok.any() else np.nan
    for i in range(na):
        q = ~np.isnan(R[i]); R[i] = np.interp(ys, ys[q], R[i][q]) if q.any() else np.nanmedian(R)
    R = np.minimum(R, .092); R = cv2.GaussianBlur(np.vstack([R, R, R]).astype(np.float32), (3, 7), 0)[na:2 * na]
    p = V[k]; y = np.clip(p[:, 1], fundo, None); dx, dz = p[:, 0], p[:, 2] - z0; t = (np.degrees(np.arctan2(dx, dz)) % 360) / 360 * na; i0 = np.floor(t).astype(int) % na; f = t - np.floor(t); jj = np.interp(y, ys, np.arange(len(ys))); j0 = np.minimum(jj.astype(int), len(ys) - 2); g = jj - j0; r = lambda i, j: R[i % na, j]; rr = (r(i0, j0) * (1 - f) + r(i0 + 1, j0) * f) * (1 - g) + (r(i0, j0 + 1) * (1 - f) + r(i0 + 1, j0 + 1) * f) * g; n = np.maximum(np.hypot(dx, dz), 1e-6); m = 1 - suave(p[:, 1], y0, y1); Q = np.stack([dx / n * rr, y, z0 + dz / n * rr], 1); W[k] = p * (1 - m[:, None]) + Q * m[:, None]; return W
def encaixa(M, V, cfg, ref, olhos):
    """V no espaco do molde -> espaco do jogo. olhos = meio dos olhos no corpo"""
    R = giro("x", cfg.get("sobe_queixo", 0)) @ giro("y", cfg.get("vira", 0)) @ giro("z", cfg.get("tomba", 0)); piv = np.array([0, -.02, -.085]); s = cfg.get("escala", 1.); gl = (M.globo(V, "l")[0] + M.globo(V, "r")[0]) / 2; W = (V - piv) @ R.T * s; g2 = (gl - piv) @ R.T * s; g2[0] = (W[M.usados, 0].min() + W[M.usados, 0].max()) / 2 * 0; T = np.array(olhos) - [0, g2[1], g2[2]]; f = lambda P: (P - piv) @ R.T * s + T
    W = f(V)
    if ref is not None:
        fundo = ref[0][:, 1].min() - .010; qy = cfg.get("pescoco", (.105, .066)); W = pescoco(W, M, ref, olhos[1] - qy[0] - .035, olhos[1] - qy[1] - .035, fundo)
    return W, f
ILHA_OLHO = {"r": (.010, .800, .150), "l": (.175, .800, .150)}; ILHA_DENTE = {"upper": (.355, .785, .52, .034), "lower": (.355, .822, .52, .034)}
def dentes(M, V, k):
    """arco de dente liso: gengiva em cima, dente embaixo (ou o contrario). Um arco por mandibula, feito em volta do dente do molde"""
    F = M.dente[k]; q = V[np.unique(F)]; z1 = np.percentile(q[:, 2], 98); x = np.abs(q[:, 0]).max() * .93; ym, yM = q[:, 1].min(), q[:, 1].max(); y0, y1 = (ym, yM) if k == "upper" else (yM, ym); n = 25; a = np.linspace(-1, 1, n); prof = (z1 - q[:, 2].min()) * .92; xs = np.sin(a * 1.25) / np.sin(1.25) * x; zs = z1 - prof * (1 - np.cos(a * 1.35)) / (1 - np.cos(1.35)); cx = q[:, 0].mean() * 0
    P, U, T = [], [], []; al = [0, .06, .58, .74, 1.]; re = [-.0016, 0, .0004, .0010, -.0010]
    for j, (h, r) in enumerate(zip(al, re)):
        for i in range(n): nn = nrm(np.array([xs[i] / x ** 2, 0, (zs[i] - (z1 - prof)) / prof ** 2 + 1e-6])); P.append([cx + xs[i] + nn[0] * r, y0 + (y1 - y0) * h, zs[i] + nn[2] * r]); U.append([i / (n - 1), h])
    for j in range(len(al) - 1):
        for i in range(n - 1): a_, b_ = j * n + i, j * n + i + 1; T += [(a_, b_, b_ + n), (a_, b_ + n, a_ + n)]
    T = np.array(T); T = T[:, ::-1] if k == "upper" else T; return np.array(P), T, np.array(U)
def dente_tex(w, h, k, semente=2, tom=(.70, .63, .52)):
    r = np.random.default_rng(semente); im = np.zeros((h, w, 3), np.float32); im[:] = np.array([.42, .16, .14]) if 1 else 0; im *= (1 + .15 * cv2.GaussianBlur(r.normal(size=(h, w)).astype(np.float32), (0, 0), 5) * 5)[..., None]; larg = np.array([.80, .88, .92, .95, 1.0, .82, 1.16, 1.16, .82, 1.0, .95, .92, .88, .80]) if k == "upper" else np.array([.9, .95, .95, .92, .92, .84, .78, .78, .84, .92, .92, .95, .95, .9])
    # largura vista: o arco e medido em angulo, entao os da frente ocupam mais folha
    e = np.concatenate([[0], np.cumsum(larg)]); e = e / e[-1]; e = .5 + (e - .5) * .98
    for i in range(len(larg)):
        a, b = e[i] * w, e[i + 1] * w; m = np.zeros((h, w), np.float32); y1 = h * (1.0 if k == "upper" and i not in (5, 8) else .93); c = (a + b) / 2; t = np.linspace(0, np.pi, 14); topo = h * (.60 - .02 * r.random()); ga = np.stack([c - np.cos(t) * (b - a) * .47, topo - np.sin(t) * h * .10], 1); P = np.vstack([ga, [[b - (b - a) * .05, y1 - h * .05], [b - (b - a) * .16, y1], [a + (b - a) * .16, y1], [a + (b - a) * .05, y1 - h * .05]]]); cv2.fillPoly(m, [np.int32(P * 16)], 1., cv2.LINE_AA, 4); lado = abs(i - 6.5) / 6.5; t_ = np.array(tom) * (1 - .26 * lado ** 1.5) * r.uniform(.94, 1.04); gx = np.clip(1 - ((np.arange(w) - c) / ((b - a) * .5)) ** 4 * .45, .2, 1)[None, :, None]; gy = (1.02 - .18 * np.clip(1 - (np.arange(h) / h - .5) / .3, 0, 1))[:, None, None]; im = im * (1 - m[..., None]) + t_ * gx * gy * m[..., None]
    return np.clip(im, 0, 1)
def ruido(px, f, o=4, s=0):
    r = np.random.default_rng(s); a = np.zeros((px, px), np.float32); g, q = 1., 0
    for k in range(o): a += g * cv2.resize(r.random((max(2, int(f * 2 ** k)),) * 2).astype(np.float32), (px, px), interpolation=cv2.INTER_CUBIC); q += g; g *= .55
    return a / q
_cubo = {}
def ruido3(P, mm, o=3, s=0):
    """ruido no espaco (tamanho em mm), sem esticar com a folha"""
    from scipy.ndimage import map_coordinates
    if s not in _cubo: _cubo[s] = np.random.default_rng(s).random((64, 64, 64)).astype(np.float32)
    r = np.zeros(P.shape[:-1], np.float32); g, q = 1., 0.; f = P.shape[:-1]; X = P.reshape(-1, 3).T * 1000 / mm + 7.3
    for k in range(o): r += g * map_coordinates(_cubo[s], X * 2 ** k + k * 11.7, order=1, mode="grid-wrap", output=np.float32).reshape(f); q += g; g *= .55
    return r / q
def linha_cabelo(P, curva, c=(0, 0, -.085)):
    """distancia (m) acima da linha do cabelo. curva = [(angulo do rosto pra nuca, altura)]; P em relacao ao meio dos olhos"""
    a = np.degrees(np.arctan2(np.abs(P[..., 0]), P[..., 2] - c[2])); q = np.array(curva, float); return P[..., 1] - np.interp(a, q[:, 0], q[:, 1])
class Cabeca:
    def __init__(s, M, A, cfg, ref=None, olhos=(0, 1.683, .093)):
        s.M, s.A, s.cfg = M, A, cfg; i = cfg.get("cara", 0); s.Vm = A.forma() + cfg.get("expressao", 1.) * (A.malha(i) - A.forma()); s.olhos = np.array(olhos)
        for n, v in cfg.get('ajeita', {}).items(): s.Vm = s.Vm + v * M.E[M.enomes.index(n)]
        s.fecha_boca()
        s.globos(); s.V, s.f = encaixa(M, s.Vm, cfg, ref, olhos); s.N = normais(s.V, M.T); s.rel = lambda P: P - s.olhos
    def fecha_boca(s):
        """encosta o labio de cima no de baixo (a boca neutra nao mostra dente)"""
        if s.cfg.get("boca_aberta"): return
        M, V = s.M, s.Vm; L = s.A.L3; ci, ba = [191, 80, 81, 82, 13, 312, 311, 310, 415], [95, 88, 178, 87, 14, 317, 402, 318, 324]
        for _ in range(3):
            P = L(V); C, B = P[ci], P[ba]; meio = (C + B) / 2; pel = M.usados; k = pel[(np.abs(V[pel, 1] - meio[:, 1].mean()) < .03) & (V[pel, 2] > meio[:, 2].min() - .035)]; X = V[k]; xm = np.interp(X[:, 0], meio[:, 0], meio[:, 1]); xf = np.interp(X[:, 0], meio[:, 0], (C - B)[:, 1], 0, 0) - s.cfg.get("folga_boca", -.0003); xf = np.maximum(xf, 0) * (np.abs(X[:, 0] - meio[4, 0]) < np.ptp(meio[:, 0]) * .56); d = X[:, 1] - xm; V[k, 1] -= np.sign(d) * xf / 2 * np.exp(-(np.maximum(np.abs(d) - .0015, 0) / .009) ** 2)
    def globos(s):
        """globo um pouco menor que o do molde e palpebra encostada nele"""
        M, V = s.M, s.Vm; s.gl = {}
        for k in "lr":
            c, r = M.globo(V, k); r *= s.cfg.get("globo", 1.); s.gl[k] = (c, r); L = Marcos3D(M)(V)
            q = M.usados; d = V[q] - c; n = np.linalg.norm(d, axis=1); perto = (n < r * 1.035) & (d[:, 2] > -r * .3) & M.palpebra(q) if hasattr(M, "palpebra") else (n < r * 1.035) & (d[:, 2] > -r * .3); V[q[perto]] = c + d[perto] / n[perto][:, None] * r * 1.035
    def pinta(s, C, w, px=2048):
        """C, w = cor linear e quanto dela vale (de fontes). Devolve cor, relevo, orm (rgb 0..1)"""
        M, cfg, V = s.M, s.cfg, s.V; t, b = mapa_uv(M, None, None, px); tem = t >= 0; P = leva(V, M, t, b); N = nrm(leva(s.N, M, t, b)); R = s.rel(P); L3 = s.A.L3; pt = pintor(M, px, L3); fecho = lambda ids: cv2.convexHull(np.float32(pt.U[ids]))[:, 0]
        s.t, s.b, s.P, s.Nt, s.pt, s.tem = t, b, P.astype(np.float32), N.astype(np.float32), pt, tem; R = R.astype(np.float32); C = C.astype(np.float32); boch = np.concatenate([fecho([117, 50, 205, 101, 36])[None], fecho([346, 280, 425, 330, 266])[None]]) if 0 else None
        m = (pt(fecho([117, 123, 50, 205, 101])) + pt(fecho([346, 352, 280, 425, 330]))) * (w > .6); c0 = np.array([np.median(C[..., e][m > .5]) for e in range(3)]); alvo = np.array(cfg.get("pele", c0)); C = C * (alvo / c0); c0 = alvo; s.c0 = c0; print("pele linear", c0.round(3), "srgb", (srgb(c0) * 255).round())
        # tira gordura (brilho) que sobrou e o vermelho/azul largo da luz do lugar
        Y = C @ LU; pele_m = np.clip(1.4 - np.abs(np.log(np.maximum(Y, 1e-3) / (c0 @ LU))) * 1.2, 0, 1) * w; larg = px / 22
        g = lambda a: cv2.GaussianBlur(a.astype(np.float32), (0, 0), larg); lc = np.stack([g(C[..., e] * pele_m) for e in range(3)], -1) / np.maximum(g(pele_m), 1e-3)[..., None]; k = cfg.get("aplaina", .45); fator = np.clip((c0 / np.maximum(lc, 1e-3)), .5, 2.) ** k; conf = np.clip(g(pele_m) * 3, 0, 1)[..., None]; C = C * (fator * conf + 1 - conf)
        Yb = cv2.GaussianBlur((C @ LU).astype(np.float32), (0, 0), px / 120); br = np.clip(Yb / (c0 @ LU) - 1.10, 0, 2); C = C / (1 + br * .8)[..., None]
        if cfg.get("testa_lisa"):      # sombra e resto de cacho na testa saem; ruga fina fica
            m = pt(fecho([54, 103, 67, 109, 10, 338, 297, 332, 284, 301, 293, 334, 296, 336, 9, 107, 66, 105, 63, 71]), .008, 1.0, (0, -.012)) * cfg["testa_lisa"] * (1 - np.maximum(pt(fecho(SOBR['d']), .003, 1.12), pt(fecho(SOBR['e']), .003, 1.12))); lo = cv2.GaussianBlur((C @ LU).astype(np.float32), (0, 0), px / 260); lo2 = cv2.GaussianBlur((C @ LU).astype(np.float32), (0, 0), px / 110); hp = np.clip((C @ LU) / np.maximum(lo, 1e-3), .90, 1.07) * np.clip(lo / np.maximum(lo2, 1e-3), .95, 1.03); C = C * (1 - m[..., None]) + c0 * hp[..., None] * m[..., None]; w = np.maximum(w, m)
        # o que ninguem viu: cor da beirada sumindo no tom da pele
        ch = empurra((C * 1.).astype(np.float32), np.clip((w - .15) * 1.2, 0, 1).astype(np.float32)); longe_ = cv2.GaussianBlur(w, (0, 0), px / 26); q = np.clip(longe_ * 2.4, 0, 1)[..., None]; ch = np.clip(ch, c0 * .70, c0 * 1.25); fundo = ch * q + c0 * (1 - q)
        # ponta da orelha e palpebra tem mais sangue; pescoco um pouco mais escuro
        ore = np.clip((np.abs(R[..., 0]) - .070) / .012, 0, 1) * (np.abs(R[..., 1] + .02) < .05) * (R[..., 2] < -.03); fundo = fundo * (1 + ore[..., None] * np.array([.06, -.12, -.12])); fundo *= (1 - .16 * suave(-R[..., 1], .10, .16))[..., None]
        n1, n2, n3 = ruido3(P, 22, 4, 1), ruido3(P, 3.5, 3, 2), ruido3(P, .55, 2, 3); fundo = fundo * (1 + (n1 - .5) * .28 + (n2 - .5) * .16 + (n3 - .5) * .22)[..., None] * (1 + (n2 - .5)[..., None] * np.array([.05, -.05, -.08])); W_ = np.clip(w * 1.1, 0, 1)[..., None]; col = fundo * (1 - W_) + C * W_
        # grao fino por cima da foto esticada
        nf = ruido3(P, .32, 1, 7) - .5; s.poro = cv2.GaussianBlur((np.random.default_rng(4).random((px, px)) > .985).astype(np.float32), (0, 0), px / 1900) * 6; pele_zona = tem & (np.indices((px, px))[0] < px * .80); col = col * (1 + nf * .10 - s.poro * .045)[..., None]
        s.pos_foto = col.copy()
        # beirada de palpebra e boca por dentro
        cav = np.zeros((px, px), bool); cav[tem] = M.ilha[t[tem]] == 2; col[cav] = np.array([.055, .014, .012]) * (1 - .6 * suave(-(R[..., 2] - R[..., 2][cav].max()), .004, .03))[cav][:, None]
        s.cav = cav; s.Rm = R; col = s.velho(col, pt, fecho, c0, px)
        cab = s.couro(R, px); cc = np.array(cfg["cabelo"]); fio_r = ruido3(P * [1, .35, 1], .5, 2, 11); col = col * (1 - cab[..., None]) + cc * (.45 + .8 * fio_r)[..., None] * cab[..., None]; s.cab = cab
        ao = np.ones((px, px), np.float32); pe = 512; k = px // pe; q = tem[::k, ::k]; a = np.ones((pe, pe), np.float32); Tt = np.concatenate([M.T]); a[q] = oclusao(V, Tt, P[::k, ::k][q], N[::k, ::k][q]); a = empurra(np.dstack([a] * 3), q.astype(np.float32))[..., 0]; ao = cv2.resize(cv2.GaussianBlur(a, (0, 0), 1.0), (px, px), interpolation=cv2.INTER_LINEAR); s.ao = ao; col = col * (1 - .42 * (1 - np.clip(ao * 1.25, 0, 1)) * (1 - np.clip(w * 1.2, 0, 1)) - .10 * (1 - np.clip(ao * 1.25, 0, 1)))[..., None]
        asp = .56 + .10 * (n2 - .5) - .07 * pt([10, 338, 297, 334, 9, 105, 67, 109], .015) - .10 * pt([6, 197, 195, 5, 4, 48, 64, 98, 2, 327, 294, 278], .008) - .06 * pt(np.array(BOCA_F), .002) + .22 * cab; asp = asp.astype(np.float32)
        # relevo: detalhe da foto (escuro = fundo), menos pelo, mais poro
        Yl = np.log(np.maximum(cv2.GaussianBlur((col @ LU).astype(np.float32), (0, 0), px / 2000), 3e-3)); alt = np.clip(Yl - cv2.GaussianBlur(Yl, (0, 0), px / 230), -.5, .5); pelo = np.clip(-(Yl - np.log(c0 @ LU)) - .55, 0, 1); alt = np.where(pelo > .1, np.abs(alt) * .6, alt) * (1 - cab * .5) * 1.; alt = alt * cfg.get("relevo", 1.) - s.poro * .05 + (n3 - .5) * .10; alt = alt * (.35 + .65 * np.clip(w * 1.5, 0, 1)); alt[cav] = 0
        col, nn, orm = col, None, np.dstack([np.clip(ao * 1.15, 0, 1), np.clip(asp, .3, .95), np.zeros((px, px), np.float32)]).astype(np.float32)
        orm[..., 0][cav] = .03; gx, gy = cv2.Sobel(alt.astype(np.float32), cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(alt.astype(np.float32), cv2.CV_32F, 0, 1, ksize=3) / 8; nn = nrm(np.dstack([-gx * 2.6, gy * 2.6, np.ones((px, px))])) * .5 + .5
        # olho e dente
        for k in "rl":
            x, y, l = (int(q * px) for q in ILHA_OLHO[k]); ol = olho_tex(l, cfg.get("iris", (.12, .07, .045)), raio_iris=cfg.get("raio_iris", .50), semente=5 if k == "l" else 6, veia=cfg.get("veia", .5)); yy = np.arange(l)[:, None] / l; ol = ol * (1 - .45 * suave(-(yy - .47), -.02, .16))[..., None]      # sombra da palpebra de cima
            cv2.circle(ol, (int(l * .455), int(l * .445)), max(1, int(l * .017)), (.95, .95, .95), -1, cv2.LINE_AA); ol = cv2.GaussianBlur(ol, (0, 0), .6); col[y:y + l, x:x + l] = lin(ol); orm[y:y + l, x:x + l] = (.95, .10, 0); nn[y:y + l, x:x + l] = (.5, .5, 1)
        for k, (x, y, l, h) in ILHA_DENTE.items():
            x, y, l, h = (int(q * px) for q in (x, y, l, h)); d = lin(dente_tex(l, h, k)); col[y:y + h, x:x + l] = d; orm[y:y + h, x:x + l] = (.35, .32, 0); nn[y:y + h, x:x + l] = (.5, .5, 1)
        # sangria em volta das ilhas
        cheio = tem.copy(); cheio[int(.785 * px):int(.955 * px), int(.0 * px):] |= False
        for k, (x, y, l) in ILHA_OLHO.items(): cheio[int(y * px):int((y + l) * px), int(x * px):int((x + l) * px)] = True
        for k, (x, y, l, h) in ILHA_DENTE.items(): cheio[int(y * px):int((y + h) * px), int(x * px):int((x + l) * px)] = True
        dt, lab = cv2.distanceTransformWithLabels((~cheio).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.nonzero(cheio); idx = np.zeros(lab.max() + 1, np.int64); idx[lab[ys, xs]] = ys * px + xs; j = idx[lab]; col, nn, orm = (a.reshape(px * px, -1)[j].reshape(px, px, 3) for a in (col, nn, orm)); return srgb(np.clip(col, 0, 1)).astype(np.float32), nn.astype(np.float32), orm.astype(np.float32)
    def couro(s, R, px):
        c = s.cfg; r = np.zeros(R.shape[:2], np.float32)
        if "linha" in c: d = linha_cabelo(R, c["linha"]) + (ruido3(R, 1.6, 3, 21) - .5) * .012; r = suave(d, *c.get("linha_pena", (-.004, .012))) * s.tem * (np.indices((px, px))[0] < px * .80)
        ore = (np.abs(R[..., 0]) > .072) & (R[..., 1] < .022) & (R[..., 1] > -.07) & (R[..., 2] < -.045); r = np.where(ore, 0, r); return (r * c.get("couro", .92)).astype(np.float32)
    def velho(s, col, pt, fecho, c0, px): 
        """olheira e barba feita, de leve"""
        c = s.cfg; o = c.get("olheira", 0)
        if o:
            for a, b_ in (([33, 7, 163, 144, 145, 153, 154, 155, 133, 243, 112, 26, 22, 23, 24, 110, 25], 0), ([263, 249, 390, 373, 374, 380, 381, 382, 362, 463, 341, 256, 252, 253, 254, 339, 255], 0)): m = pt(np.array(a), .006); col = col * (1 - (m * o)[..., None] * np.array([.42, .52, .46]))
        b = c.get("barba_feita", 0)
        if b:
            R = s.Rm; m = suave(-R[..., 1], .045, .075) * suave(R[..., 2], -.075, -.05) * (1 - suave(-R[..., 1], .105, .125)) * (1 - pt(np.array(BOCA_F), .004, 1.12)); r = np.random.default_rng(8); f = cv2.GaussianBlur((r.random((px, px)) > .93).astype(np.float32), (0, 0), .8) * 3.; m = m * (.6 + .8 * ruido3(R, 12, 3, 31)); col = col * (1 - (np.clip(m, 0, 1) * b * .20)[..., None] * np.array([1, .95, .85])); col = col * (1 - np.clip(m * b * f * .55, 0, .8))[..., None]
        return col
    def malha_final(s, extras=None):
        """junta pele, olhos e dentes numa malha so. Devolve V, T, UV por vertice, N e de onde veio cada ponto"""
        M = s.M; canto = np.concatenate([M.T.reshape(-1, 1), np.round(M.UV.reshape(-1, 2) * 65536)], 1).astype(np.int64); u, pri, inv = np.unique(canto, axis=0, return_index=True, return_inverse=True); vi = u[:, 0]; Vs, Ns, Us, Ts, org = [s.V[vi]], [s.N[vi]], [M.UV.reshape(-1, 2)[pri]], [inv.reshape(-1, 3)], vi; n = len(vi)
        for k in "rl":
            c, r = s.gl[k]; cg = s.f(c[None])[0]; e = s.cfg.get("escala", 1.); a = np.radians(s.cfg.get("olhar", (0, 0))); con = .035 * (1 if k == "r" else -1); d = np.array([np.sin(a[0] + con), np.sin(a[1]), np.cos(a[0] + con)]); v, t, uv = esfera(cg, r * e, d); x, y, l = ILHA_OLHO[k]; Vs.append(v); Ns.append(normais(v, t)); Us.append(uv * l + [x, y]); Ts.append(t + n); n += len(v)
        s.n_pele = len(vi); s.faixa_dente = {}
        for k in ("upper", "lower"): v, t, uv = dentes(M, s.V, k); x, y, l, h = ILHA_DENTE[k]; Vs.append(v); Ns.append(normais(v, t)); Us.append(uv * [l, h] + [x, y]); Ts.append(t + n); s.faixa_dente[k] = (n, n + len(v)); n += len(v)
        return (np.concatenate(q) for q in (Vs, Ts, Us, Ns)) , org
