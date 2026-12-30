"""Oculos sem aro: duas lentes retangulares grandes de canto redondo, ponte, plaqueta e haste fina. Medidas em mm, tiradas da foto."""
import numpy as np
from tela import nrm
def contorno(w, h, r, n=7, afina=.06):
    """retangulo de canto redondo, um pouco mais estreito embaixo; r = (dentro_cima, fora_cima, fora_baixo, dentro_baixo)"""
    P = []
    for (sx, sy), rr, a0 in zip(((1, 1), (-1, 1), (-1, -1), (1, -1)), r, (0, 90, 180, 270)):
        cx, cy = sx * (w / 2 - rr), sy * (h / 2 - rr)
        for a in np.radians(np.linspace(a0, a0 + 90, n)): P.append((cx + rr * np.cos(a), cy + rr * np.sin(a)))
    P = np.array(P); P[:, 0] *= 1 - afina * (.5 - P[:, 1] / h); return P
def tubo(P, r, n=7, achata=1.):
    P = np.asarray(P, float); T = nrm(np.gradient(P, axis=0)); u = nrm(np.cross(T[0], [0, 1., .01])); V = []; r = np.broadcast_to(r, (len(P),))
    for i in range(len(P)): u = nrm(u - T[i] * (u @ T[i])); v = np.cross(T[i], u); V += [P[i] + r[i] * (np.cos(a) * u * achata + np.sin(a) * v) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    k = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n) for i in range(len(P) - 1) for j in range(n)] + [(i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]; m = len(V); V += [P[0], P[-1]]; k += [(m, (j + 1) % n, j) for j in range(n)] + [(m + 1, (len(P) - 1) * n + j, (len(P) - 1) * n + (j + 1) % n) for j in range(n)]; return np.array(V), np.array(k)
def bezier(*p, n=10):
    p = np.array(p, float); t = np.linspace(0, 1, n)[:, None]; return ((1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t ** 2 * p[2] + t ** 3 * p[3]) if len(p) == 4 else ((1 - t) ** 2 * p[0] + 2 * (1 - t) * t * p[1] + t ** 2 * p[2])
def monta(centro, orelha, w=46., h=33., vao=18., sobe=-7., raio=(5, 6, 9, 8), tomba=7., curva=5., esp=1.6):
    """centro = ponto entre as lentes (ja na frente do nariz); orelha = {+1: ponto em cima da orelha esquerda, -1: direita}. Devolve armacao (V,T) e lente (V,T,cor rgba)"""
    mm = .001; C = np.array(centro); a = np.radians(tomba); Rx = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]]); Av, At, Lv, Lt, Lc = [], [], [], [], []; na = nl = 0
    def mundo(P): P = np.asarray(P, float); q = P.copy(); q[:, 2] = P[:, 2] - (np.abs(P[:, 0]) / 100) ** 2 * curva * 10 * .55; return C + (q * mm) @ Rx.T
    def poe(V, T):
        nonlocal na
        Av.append(V); At.append(T + na); na += len(V)
    for s in (1, -1):
        c = contorno(w, h, raio); c = c * [-1 if s > 0 else 1, 1]; c = c if s < 0 else c[::-1]; cx = s * (vao / 2 + w / 2); B = np.column_stack([c[:, 0] + cx, c[:, 1] + sobe, np.zeros(len(c))]); n = len(B); O = np.array([[cx, sobe, 0]])
        # vidro: miolo quase invisivel, beirada polida que pega luz
        aneis = [(O + (B - O) * k + [0, 0, z], al, br) for k, z, al, br in ((.93, esp / 2, .026, .75), (.985, esp / 2, .16, .9), (1., esp / 2 - .25, .55, 1.), (1., -esp / 2 + .25, .55, 1.), (.985, -esp / 2, .16, .9))]; ini = nl; Lv.append(mundo(O + [0, 0, esp / 2])); Lc.append([[.75, .8, .9, .02]]); nl += 1
        for q, al, br in aneis: Lv.append(mundo(q)); Lc.append(np.tile([.80 * br, .87 * br, .95 * br, al], (n, 1)))
        Lt += [(ini, ini + 1 + i, ini + 1 + (i + 1) % n) for i in range(n)]
        for j in range(len(aneis) - 1): Lt += [t for i in range(n) for t in ((ini + 1 + j * n + i, ini + 1 + (j + 1) * n + i, ini + 1 + (j + 1) * n + (i + 1) % n), (ini + 1 + j * n + i, ini + 1 + (j + 1) * n + (i + 1) % n, ini + 1 + j * n + (i + 1) % n))]
        nl += n * len(aneis)
        # chapinha da haste, parafuso e dobradica
        y = sobe + h / 2 - 4.2; xe = s * (vao / 2 + w - 3.); fora = s * (vao / 2 + w + 5.5); poe(*tubo(mundo(bezier((xe, y, 1.4), (xe + s * 4, y, 1.7), (fora - s * 1, y + .3, 1.0), (fora, y + .3, -3.5), n=9)), .00085, 7, 1.3)); 
        for xx in (xe + s * .3,): poe(*tubo(mundo([(xx, y, -1.6), (xx, y, 2.0), (xx, y, 2.5)]), [.0011, .0011, .0006], 7))
        A = mundo(np.array([[fora, y + .3, -3.5]]))[0]; E = np.array(orelha[s], float); D = E - A; Z = A + D * .55 + np.array([s * .0022, .0006, 0]); poe(*tubo(np.concatenate([bezier(A, A + D * .3 + [s * .0015, 0, 0], Z, n=7)[:-1], bezier(Z, A + D * .85 + [s * .001, .001, 0], E, n=6)[:-1], bezier(E, E + D * .07 + [0, -.001, 0], E + D * .16 + np.array([-s * .002, -.016, 0]), n=6)]), np.concatenate([np.full(11, .00072), np.linspace(.0008, .00125, 6)]), 6, 1.))
        # ponta da ponte e plaqueta
        xi = s * (vao / 2 + 2.6); yb = sobe + h / 2 - 4.6; poe(*tubo(mundo([(xi, yb, -1.6), (xi, yb, 2.0), (xi, yb, 2.5)]), [.0011, .0011, .0006], 7)); xp = s * (vao / 2 - 1.2); yp = yb - 7.5; poe(*tubo(mundo(bezier((xi, yb, -1.4), (xi + s * .5, yb - 3, -4.5), (xp + s * 1.5, yp + 1.5, -5.), n=7)), .00042, 5)); q = mundo(np.array([[xp, yp, -5.6]]))[0]; u = np.linspace(0, np.pi, 5); pl = []; m = 9
        poe(*tubo(np.array([q + np.array([0, k, 0]) * 1. for k in np.linspace(.0042, -.0042, 7)]), .0021 * np.sqrt(np.clip(1 - np.linspace(-1, 1, 7) ** 2, .06, 1)), 7, .45))
    yb = sobe + h / 2 - 4.6; xi = vao / 2 + 2.6; poe(*tubo(mundo(np.concatenate([bezier((-xi, yb, 2.), (-xi * .62, yb + .8, 2.6), (0, yb + 2.4, 3.4), n=8)[:-1], bezier((0, yb + 2.4, 3.4), (xi * .62, yb + .8, 2.6), (xi, yb, 2.), n=8)])), .00092, 7)); return (np.concatenate(Av), np.concatenate(At)), (np.concatenate(Lv), np.array(Lt), np.concatenate([np.array(q, float) for q in Lc]))
