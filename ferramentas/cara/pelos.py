"""Cabelo, barba, sobrancelha e cilio em placas recortadas. Uma folha so (fio_X.png) com 16 quadros: tufo de cacho, cacho solto, frizz, mecha lisa, fio curto, cilio.
O volume do cabelo e dado em metros por direcao, medido na foto; as placas nascem no couro e terminam na superficie desse volume."""
import numpy as np, cv2
from tela import nrm
PX = 2048; Q = PX // 4
# quadros (coluna, linha)
TUFO = [(0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (1, 1)]; SOLTO = [(2, 1), (3, 1)]; FRIZZ = [(0, 2), (1, 2)]; LISO = [(2, 2), (3, 2)]; CURTO = [(0, 3)]; BARBA = [(1, 3)]; SOBRANCELHA = [(2, 3)]; CILIO = [(3, 3)]
def quadro(q, u, v): """u, v 0..1 dentro do quadro (v = 0 na raiz)"""; m = 3 / Q; return np.stack([(q[0] + m + np.asarray(u) * (1 - 2 * m)) / 4, (q[1] + m + np.asarray(v) * (1 - 2 * m)) / 4], -1)
class Folha:
    def __init__(s, cor, semente=3, ponta=None, branco=0.):
        s.cor = np.array(cor, np.float32); s.ponta = s.cor if ponta is None else np.array(ponta, np.float32); s.r = np.random.default_rng(semente); s.branco = branco; s.rgb = np.zeros((PX, PX, 3), np.float32); s.rgb[:] = s.cor * .7; s.a = np.zeros((PX, PX), np.float32); s.n = np.zeros((PX, PX, 3), np.float32); s.n[..., 2] = 1
    def risca(s, q, fios):
        """fios = [(P (n,3) em unidades do quadro, z pra perto; grossura px; brilho; t0)] desenhados do fundo pra frente com luz"""
        r = s.r; SS = 2; L = Q * SS; rgb = np.zeros((L, L, 3), np.float32); a = np.zeros((L, L), np.float32); seg = []
        for P, g, lum, corf in fios:
            T = nrm(np.gradient(P, axis=0)); luzk = np.sqrt(np.clip(1 - (T @ nrm(np.array([-.35, -.8, .5]))) ** 2, 0, 1)); esp = np.sqrt(np.clip(1 - (T @ nrm(np.array([-.2, -.5, .85]))) ** 2, 0, 1)) ** 26
            for i in range(len(P) - 1): seg.append((P[i, 2], P[i], P[i + 1], g if np.isscalar(g) else g[i], lum * (.38 + .62 * luzk[i] + .85 * esp[i]), corf, i / len(P)))
        zs = np.array([k[0] for k in seg]); z0, z1 = np.percentile(zs, 3), np.percentile(zs, 97); 
        for i in np.argsort(zs, kind="stable"):
            z, p0, p1, g, l, cf, t = seg[i]; pr = np.clip((z - z0) / max(z1 - z0, 1e-6), 0, 1); c = (cf * (1 - t) + s.ponta / np.maximum(s.cor, 1e-4) * cf * t) * l * (.30 + .85 * pr); a0, a1 = (int(p0[0] * L * 16), int(p0[1] * L * 16)), (int(p1[0] * L * 16), int(p1[1] * L * 16)); e = max(1, int(round(g * SS))); cv2.line(rgb, a0, a1, tuple(float(x) for x in c), e, cv2.LINE_AA, 4); cv2.line(a, a0, a1, 1., e, cv2.LINE_AA, 4)
        rgb = cv2.resize(rgb, (Q, Q), interpolation=cv2.INTER_AREA); a = cv2.resize(a, (Q, Q), interpolation=cv2.INTER_AREA); cor = rgb / np.maximum(a, .05)[..., None]; k = (a > .3).astype(np.float32); bl = cv2.GaussianBlur(cor * k[..., None], (0, 0), 5) / np.maximum(cv2.GaussianBlur(k, (0, 0), 5), 1e-3)[..., None]; cor = np.where(a[..., None] > .3, cor, np.where(cv2.GaussianBlur(k, (0, 0), 5)[..., None] > .004, bl, s.cor * .7)); a[:2] = 0; a[-2:] = 0; a[:, :2] = 0; a[:, -2:] = 0
        y, x = q[1] * Q, q[0] * Q; s.rgb[y:y + Q, x:x + Q] = cor; s.a[y:y + Q, x:x + Q] = np.clip(a * 1.25, 0, 1); h = cv2.GaussianBlur(cor.mean(2), (0, 0), 1.2) / max(float(s.cor.mean()), 1e-3); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3); s.n[y:y + Q, x:x + Q] = nrm(np.dstack([-gx * .22, gy * .22, np.ones((Q, Q))]))
    def tom(s, forte=.28): return (s.cor * s.r.lognormal(0, forte)) if s.r.random() > s.branco else np.array([.30, .29, .28], np.float32) * s.r.uniform(.6, 1.1)
    def cacho2d(s, x0, y0, dx, comp, raio, passo, n=None, abre=1., g=1.6, z=0., fino=.5, lum=1.):
        """mola vista de lado, da raiz (y0) pra ponta"""
        r = s.r; n = n or int(26 * comp / passo); t = np.linspace(0, 1, max(24, n)); w = 2 * np.pi * comp / passo * (t + .10 * np.sin(t * r.uniform(2, 5) + r.uniform(0, 6))) * r.choice((-1, 1)) + r.uniform(0, 6.28); ra = raio * np.clip(t * 4 + .15, 0, 1) * (1 + (abre - 1) * t) * (1 + .22 * np.sin(t * r.uniform(3, 8) + r.uniform(0, 6))); cur = r.normal(0, .10) * comp; X = x0 + dx * t + cur * np.sin(t * 3.0) + ra * np.cos(w); Y = y0 + comp * t + ra * .62 * np.sin(w); Z = z + ra * np.sin(w); m = np.minimum(np.minimum(X, 1 - X).min(), .02); X = np.clip(X, .015, .985); Y = np.clip(Y, .004, .985); return np.stack([X, Y, Z], 1), g * np.interp(t, [0, .7, 1], [1, .9, fino]), lum
    def cachos(s, raio=(.050, .085), passo=(.085, .14), fios=5):
        r = s.r
        for q in TUFO + SOLTO:
            solto = q in SOLTO; F = []; n = 26 if not solto else 9
            for i in range(n):
                x0 = .5 + r.normal(0, .13 if not solto else .08); fim = np.clip(r.uniform(.12, .88) if not solto else r.uniform(.2, .8), .1, .9); comp = r.uniform(.60, .93) if i > n * .3 else r.uniform(.40, .62); ra, pa = r.uniform(*raio), r.uniform(*passo); ab = r.uniform(.9, 1.35); z = r.uniform(0, .5); semen = r.integers(1 << 30); lum = r.uniform(.75, 1.25); c0 = s.tom(.16); bra = s.branco; s.branco = min(bra, 0.)
                for k in range(fios + int(r.integers(0, 3))):
                    ant = s.r; s.r = np.random.default_rng(semen); P, g, l = s.cacho2d(x0, r.uniform(0, .02), fim - x0, comp, ra, pa, abre=ab, g=1.7, z=z, lum=lum); s.r = ant; P[:, :2] += r.normal(0, .0052, 2) * np.linspace(.3, 1.3, len(P))[:, None]; P[:, 0] = np.clip(P[:, 0], .01, .99); F.append((P, g * r.uniform(.6, 1.15), l * r.lognormal(0, .16), c0 if r.random() > bra else np.array([.11, .105, .10], np.float32)))
                s.branco = bra
            for i in range(26 if not solto else 10): P, g, l = s.cacho2d(.5 + r.normal(0, .16), 0, r.normal(0, .18), r.uniform(.6, .97), r.uniform(.03, .11), r.uniform(.08, .2), g=1.0, z=r.uniform(.2, .6)); F.append((P, g, l, s.tom(.2)))
            s.risca(q, F)
        for q in FRIZZ:
            F = []
            for i in range(30): P, g, l = s.cacho2d(.5 + r.normal(0, .12), 0, r.normal(0, .24), r.uniform(.55, .97), r.uniform(.02, .13), r.uniform(.12, .34), abre=1.5, g=1.15, z=r.uniform(0, .5), fino=.7); F.append((P, g, l, s.tom(.2)))
            s.risca(q, F)
    def lisos(s, ondula=.012, so_liso=False):
        r = s.r
        for q in LISO + (TUFO[:4] if so_liso else []):
            F = []; n = 230 if q != LISO[1] else 60; t = np.linspace(0, 1, 40)
            for i in range(n):
                a = r.uniform(.03, .97); fecha = r.uniform(.86, 1.05); fim = r.uniform(.72, .985) if r.random() < .5 else r.uniform(.93, .99); x = .5 + (a - .5) * (1 - (1 - fecha) * t) + ondula * r.uniform(.3, 1.2) * np.sin(t * r.uniform(3, 9) + r.uniform(0, 6)); P = np.stack([np.clip(x, .01, .99), fim * t, np.full(40, r.random()) + .1 * np.sin(t * 5 + a * 9)], 1); F.append((P, np.interp(t, [0, .6, 1], [1.9, 1.6, .8]) * r.uniform(.6, 1.2), r.lognormal(0, .18), s.tom(.16)))
            s.risca(q, F)
    def curtos(s, cor=None):
        r = s.r; guarda = s.cor; s.cor = guarda if cor is None else np.array(cor, np.float32); pg = s.ponta; s.ponta = s.cor if cor is not None else pg
        for q, n, c, dobra, g in ((CURTO[0], 150, (.45, .96), .10, 2.4), (BARBA[0], 26, (.40, .95), .22, 2.6), (SOBRANCELHA[0], 18, (.55, .97), .12, 2.8)):
            F = []
            for i in range(n): t = np.linspace(0, 1, 14); x0 = r.uniform(.08, .92); de = r.normal(0, dobra); P = np.stack([np.clip(x0 + de * t + r.normal(0, dobra * .7) * t ** 2, .01, .99), r.uniform(0, .10) + r.uniform(*c) * t * .92, np.full(14, r.random())], 1); F.append((P, np.interp(t, [0, .5, 1], [1., .85, .35]) * g * r.uniform(.7, 1.2), r.lognormal(0, .2), s.tom(.22)))
            s.risca(q, F)
        s.cor, s.ponta = guarda, pg; F = []      # cilio: da esquerda (canto de dentro) pra direita, abrindo em leque e curvando
        for i in range(74): t = np.linspace(0, 1, 14); x0 = (i + r.uniform(-.4, .4)) / 74 * .94 + .03; ab = (x0 - .42) * .34; c = r.uniform(.55, .97) * (.62 + .38 * np.sin(np.pi * min(1, x0 * .72 + .22))); P = np.stack([np.clip(x0 + ab * t ** 1.4 + r.normal(0, .015) * t, .005, .995), c * t, np.full(14, r.random())], 1); F.append((P, np.interp(t, [0, .5, 1], [4.4, 3.0, .9]), .8, s.cor * .55))
        s.risca(CILIO[0], F)
    def pronta(s): return np.dstack([np.clip(np.where(s.rgb <= .0031308, s.rgb * 12.92, 1.055 * np.maximum(s.rgb, 1e-6) ** (1 / 2.4) - .055), 0, 1), s.a]).astype(np.float32), (s.n * .5 + .5).astype(np.float32)
class Placas:
    def __init__(s): s.V, s.N, s.U, s.T, s.k = [], [], [], [], 0
    def fita(s, P, lado, N, larg, q, vira=False, v0=0., v1=1., u0=0., u1=1.):
        """placa curva: P = meio (n,3), lado (n,3) unitario, larg (n)"""
        n = len(P); larg = np.broadcast_to(larg, (n,))[:, None]; lado = np.broadcast_to(lado, (n, 3)); N = np.broadcast_to(N, (n, 3)); V = np.stack([P - lado * larg / 2, P + lado * larg / 2], 1).reshape(-1, 3); a, b = (u1, u0) if vira else (u0, u1); v = np.linspace(v0, v1, n); U = np.stack([quadro(q, np.full(n, a), v), quadro(q, np.full(n, b), v)], 1).reshape(-1, 2); i = np.arange(n - 1)[:, None] * 2 + s.k; s.V.append(V); s.N.append(np.repeat(N, 2, 0)); s.U.append(U); s.T.append(np.concatenate([i + [0, 1, 3], i + [0, 3, 2]])); s.k += 2 * n
    def fecha(s): return tuple(np.concatenate(a) for a in (s.V, s.T, s.U, s.N))
def espalha(T3, n, r, peso=None):
    """n raizes bem espalhadas numa superficie"""
    a = np.linalg.norm(np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]), axis=1) * (1 if peso is None else peso); m = max(n * 10, 50); i = r.choice(len(T3), m, p=a / a.sum()); u, v = r.random((2, m)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; P = T3[i, 0] + (T3[i, 1] - T3[i, 0]) * u[:, None] + (T3[i, 2] - T3[i, 0]) * v[:, None]; S = [0]; d = np.linalg.norm(P - P[0], axis=1)
    for _ in range(n - 1): j = int(np.argmax(d)); S.append(j); d = np.minimum(d, np.linalg.norm(P - P[j], axis=1))
    return P[S], i[S]
def direcao(P): """angulo (0 frente, 180 nuca) e elevacao em graus em volta do meio do cranio"""; d = P - np.array([0, .035, -.085]); return np.degrees(np.arctan2(np.abs(d[..., 0]), d[..., 2])), np.degrees(np.arctan2(d[..., 1], np.hypot(d[..., 0], d[..., 2])))
def altura(P, tab):
    """volume do cabelo (m acima do couro) por direcao. tab = {elevacao: [(angulo, altura)...]}"""
    a, e = direcao(P); es = sorted(tab); H = np.stack([np.interp(a, *np.array(tab[k], float).T) for k in es]); i = np.clip(np.searchsorted(es, e) - 1, 0, len(es) - 2) if len(es) > 1 else np.zeros(len(a), int); f = np.clip((e - np.array(es)[i]) / (np.array(es)[i + 1] - np.array(es)[i]), 0, 1); j = np.arange(len(a)); return H[i, j] * (1 - f) + H[i + 1, j] * f
def cacheado(V, N, T, olhos, dentro, c):
    """V, N, T da pele no jogo; dentro = 0..1 por vertice (onde nasce cabelo). c = config"""
    r = np.random.default_rng(c.get("semente", 4)); pl = Placas(); O = np.array(olhos); m = dentro[T].mean(1) > .5; T3 = V[T[m]]; N3 = N[T[m]].mean(1); P, i = espalha(T3, c["n"], r); n = nrm(N3[i]); R = P - O; H = altura(R, c["volume"]); a, e = direcao(R); meio = O + [0, .035, -.085]; prof = c.get("tam", .030); lados = c.get('achata', 1.)
    for k in r.permutation(len(P)):
        p, nn, h = P[k], n[k], H[k] * r.uniform(.80, 1.10); cam = k / len(P); rad = nrm(p - meio); d0 = nrm(nn * .7 + rad * .5 + r.normal(0, .20, 3)); g = np.array([0, -1., 0]) * (.40 if e[k] < 35 else .12); d1 = nrm(d0 * .9 + g + r.normal(0, .40, 3)); L = max(h, .010) * r.uniform(1.05, 1.30); ns = 4; s = np.linspace(0, 1, ns)[:, None]; X = p - nn * .002 + d0 * L * s * (1 - .35 * s) + d1 * L * .45 * s ** 2; esc = 1.
        ax = nrm(np.cross(d0, r.normal(size=3))); larg = max(prof, L * .85) * r.uniform(.85, 1.20); nor = nrm(rad * .85 + np.cross(ax, d0) * r.choice((-1, 1)) * .25 + np.array([0, .12, 0])); q = TUFO[r.integers(len(TUFO))]; pl.fita(X, ax, nor, larg * np.array([.72, 1., 1.06, 1.]), q, r.random() < .5, 0, 1)
    # casca de fora: tufo deitado sobre o volume, mostra cacho de frente e fecha a silhueta
    P2, i2 = espalha(T3, int(c["n"] * c.get("casca", .75)), r); n2 = nrm(N3[i2]); H2 = altura(P2 - O, c["volume"])
    for p, nn, h in zip(P2, n2, H2):
        if h < .012: continue
        rad = nrm(nn * .6 + nrm(p - meio) * .6); t = r.normal(size=3); t[1] -= .8; t = nrm(t - rad * (t @ rad)); L = r.uniform(.030, .046) * c.get("mecha", 1.); s = np.linspace(-.5, .5, 4)[:, None]; hh = h * r.uniform(.62, .98); X = p + rad * (hh - .012 * (2 * s) ** 2 * r.uniform(.4, 1.6)) + t * L * s; ax = nrm(np.cross(t, rad)); ax = nrm(ax + rad * r.normal(0, .35)); pl.fita(X, ax, nrm(rad + r.normal(0, .12, 3)), L * r.uniform(.8, 1.1), TUFO[r.integers(len(TUFO))] if r.random() < .8 else SOLTO[r.integers(2)], r.random() < .5)
    # frizz na silhueta
    P3, i3 = espalha(T3, int(c["n"] * c.get("frizz", .30)), r); n3 = nrm(N3[i3]); H3 = altura(P3 - O, c["volume"])
    for p, nn, h in zip(P3, n3, H3):
        if h < .012: continue
        rad = nrm(nn * .6 + nrm(p - meio) * .6 + r.normal(0, .22, 3)); L = r.uniform(.020, .038) * c.get("solta", 1.); s = np.linspace(0, 1, 3)[:, None]; b = r.normal(size=3); X = p + rad * (h * .55 + L * 1.1 * s) + b * L * .22 * s ** 2; ax = nrm(np.cross(rad, r.normal(size=3))); pl.fita(X, ax, rad, L * 1.05, FRIZZ[r.integers(2)] if r.random() < .75 else SOLTO[r.integers(2)], r.random() < .5)
    # cachos que caem na testa: fita enrolada de verdade
    for x, y, comp, raio, volt in c.get("caidos", []):
        k = np.argmin(np.hypot(V[:, 0] - O[0] - x, V[:, 1] - O[1] - y) + (V[:, 2] < O[2] - .06) * 9); p, nn = V[k], N[k]
        for m_ in range(2):      # duas fitas finas na mesma mola
            ns = int(volt * 12); s = np.linspace(0, 1, ns); w = 2 * np.pi * volt * s + m_ * .55; dx = r.normal(0, .003); y_ = p[1] + .006 - (comp + .006) * s; fr = np.array([V[(np.abs(V[:, 0] - p[0]) < .012) & (np.abs(V[:, 1] - q_) < .009) & (V[:, 2] > O[2] - .03), 2].max(initial=O[2]) for q_ in y_]); fr = np.convolve(np.pad(fr, 3, mode="edge"), np.ones(7) / 7, "valid"); meio_ = np.stack([p[0] + dx * s + .003 * np.sin(s * 4 + x * 300), y_, fr + .0055 + .006 * np.sin(np.pi * s)], 1); ra = raio * np.clip(s * 5, .3, 1) * (1 - .30 * s) * (1 + m_ * .10); X = meio_ + np.stack([np.cos(w) * ra, np.sin(w) * ra * .78, np.sin(w) * ra * .62], 1); k2 = nrm(np.stack([np.cos(w), 0 * w, np.sin(w)], 1)); tg = nrm(np.gradient(X, axis=0)); la = nrm(np.cross(k2, tg)); pl.fita(X, la, nrm(k2 * .6 + [0, .2, .9]), .0021 * np.interp(s, [0, .15, .8, 1], [.8, 1, .8, .35]), LISO[0], False, .02, .9, .30, .44)
    return pl
def pelinhos(pl, H, r, onde, n, comp, larg, q, dire, alto=.0004, deita=.30, abre=.25):
    """pelo curto por cima da pele. onde = imagem 0..1 na folha da pele (densidade); dire(P relativa) = direcao do fio"""
    px = onde.shape[0]; k = H.tem & (onde > .30); ys, xs = np.nonzero(k); w = onde[ys, xs]; 
    if len(ys) < 10: return
    i = r.choice(len(ys), n, p=w / w.sum()); P, N = H.P[ys[i], xs[i]], H.Nt[ys[i], xs[i]]; D = dire(H.rel(P)); D = D - N * (D * N).sum(1, keepdims=True); D = nrm(nrm(D) + r.normal(0, abre, (n, 3))); D = nrm(D - N * (D * N).sum(1, keepdims=True))
    for p, nn, d, f in zip(P, N, D, onde[ys[i], xs[i]]):
        c = r.uniform(*comp) * (.65 + .35 * f); s = np.array([0, .5, 1.])[:, None]; X = p + nn * alto - d * c * .1 + d * c * s + nn * c * deita * s ** 1.5; lado = nrm(np.cross(d, nn)); lado = nrm(lado + nn * r.normal(0, .25)); pl.fita(X, lado, nrm(nn + r.normal(0, .1, 3)), larg * r.uniform(.8, 1.2) * np.array([1, 1, .8]), q, r.random() < .5)
def cilios(pl, H, comp=.0085, baixo=.0045, quadro_=None):
    """uma tira por palpebra, presa na beirada do olho"""
    from marcos import OLHO
    P = H.f(H.A.L3(H.Vm))
    for k in "de":
        o = OLHO[k]; cima = P[o[:9]]; ba = P[[o[8], *o[9:], o[0]]]; cg = H.f(H.gl["r" if k == "d" else "l"][0][None])[0]
        for L, c, sinal in ((cima[::-1], comp, 1), (ba, baixo, -1)):
            if not c: continue
            t = np.linspace(0, 1, len(L)); u = np.linspace(0, 1, 10); X = np.stack([np.interp(u, t, L[:, i]) for i in range(3)], 1); fora = nrm(X - cg); X = X + fora * .0007; lat = np.sign(X[-1, 0] - X[0, 0]) * np.array([1., 0, 0]); d = nrm(fora * .9 + np.array([0, .42 * sinal, 0]) + lat * ((u - .4) * .8)[:, None]); d2 = nrm(fora * .5 + np.array([0, 1.0 * sinal, 0]) + lat * ((u - .4) * 1.)[:, None]); C = (c * np.interp(u, [0, .15, .65, 1], [.45, .8, 1, .85]))[:, None]; A, B, D = X, X + d * C * .55, X + d * C * .55 + d2 * C * .5; n = len(u); V = np.concatenate([A, B, D]); U = np.concatenate([quadro(CILIO[0], u, np.full(n, v)) for v in (0, .55, 1.)]); T = []
            for j in range(2):
                for i in range(n - 1): a = j * n + i; T += [(a, a + 1, a + 1 + n), (a, a + 1 + n, a + n)]
            pl.V.append(V); pl.N.append(np.tile(nrm(fora), (3, 1))); pl.U.append(U); pl.T.append(np.array(T) + pl.k); pl.k += len(V)
