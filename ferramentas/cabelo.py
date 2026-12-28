"""Cabelo em placas de fios: cada mecha e uma fita curva presa no couro cabeludo, recortada por uma folha de fios pintada aqui mesmo.
O cabelo do modelo original (um capacete liso) encolhe ate a cabeca e vira so o fundo escuro por baixo das mechas."""
import numpy as np, cv2, math
CEN, RAIO = np.array([0, .097, -.002]), np.array([.0785, .119, .106])      # cranio, a partir do osso da cabeca

def folha(estilo, cor, px=1024, col=6, semente=3):
    """RGBA. Cada coluna e um tipo de mecha; raiz em cima (v=0), ponta embaixo"""
    r = np.random.default_rng(semente); S = 2; W = px * S; lar = W // col; rgb = np.zeros((W, W, 3), np.float32); rgb[:] = np.array(cor) * .8; alf = np.zeros((W, W), np.uint8)
    for c in range(col):
        x0 = c * lar + lar * .5; n = int({"cacho": 58, "liso": 105, "franja": 60, "crespo": 80}[estilo] * (1 - .30 * (c % 3) / 2)); camada = []
        for i in range(n):
            t = np.linspace(0, 1, 260); fim = r.uniform(.62, .985); luz = r.uniform(.7, 2.3) ** 1.25; ph = r.uniform(0, 2 * math.pi)
            if estilo in ("cacho", "crespo"):
                # fio enrolado em mola visto de lado: vira argola quando o passo e menor que o raio
                volt = r.uniform(3.2, 5.2) if estilo == "cacho" else r.uniform(6, 9); A = lar * (r.uniform(.05, .13) if estilo == "cacho" else r.uniform(.03, .07)); eixo = r.normal(0, .17); ab = r.normal(0, .16)
                x = x0 + lar * np.clip(eixo * (.55 + .45 * t) + ab * t ** 1.5, -.36, .36) + A * np.sin(2 * math.pi * volt * t + ph) * np.minimum(1, t * 5 + .25); y = t * fim * W * .97 + A * 1.5 * np.cos(2 * math.pi * volt * t + ph) * np.minimum(1, t * 5) + W * .012; g = r.choice([2, 3, 3, 4])
            else:
                a = r.uniform(-.44, .44); junta = r.uniform(.55, .95); on = r.uniform(0, .035); x = x0 + lar * (a * (1 - (1 - junta) * t) + on * np.sin(2 * math.pi * r.uniform(.6, 1.6) * t + ph) + r.normal(0, .02) * t ** 2); y = t * fim * W * .985 + 2; g = r.choice([2, 2, 3, 4, 5])
            camada.append((luz, np.stack([x, y], 1), int(g)))
        camada.sort(key=lambda q: q[0] + r.normal(0, .35))
        for luz, P, g in camada:
            q = np.int32(P * 16); base = np.array(cor) * luz
            for a_, b_, e in ((0, 200, 0), (200, 240, 1), (240, 260, 2)):
                e = max(1, g - e); cv2.polylines(alf, [q[max(a_ - 1, 0):b_]], False, 255, e, cv2.LINE_AA, 4)
                cv2.polylines(rgb, [q[max(a_ - 1, 0):b_]], False, tuple(float(v) for v in base), e, cv2.LINE_AA, 4)
        # raiz mais fechada: some o buraco no couro cabeludo
    a = cv2.resize(alf, (px, px), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; im = cv2.resize(rgb, (px, px), interpolation=cv2.INTER_AREA)
    v = np.linspace(0, 1, px)[:, None, None]; im = im * (.45 + .75 * np.clip(v * 1.8, 0, 1))      # raiz na sombra
    return np.dstack([np.clip(im, 0, 1), np.clip(a * 1.35, 0, 1)])

def cranio(p, c, f=1.): q = (p - c) / (RAIO * f); return np.linalg.norm(q, axis=-1), q
def encolhe(m, h, cab, lim=.17, longo=False):
    """empurra o cabelo do modelo pra dentro ate o cranio e devolve quais vertices eram cabelo"""
    px = len(h); uv = np.zeros((len(m.pos), 2)); uv[m.tri.ravel()] = m.uv.reshape(-1, 2); ij = np.clip((uv * px).astype(int), 0, px - 1); L = cv2.GaussianBlur(h, (0, 0), px / 300)[ij[:, 1], ij[:, 0]].mean(1); d = m.pos - cab
    e = (L < lim) & ((d[:, 1] > .112) | ((d[:, 2] < -.022) & (d[:, 1] > .0))) & (d[:, 1] > -.01) & ~((d[:, 2] > .055) & (d[:, 1] < .14))
    if longo: e |= (L < lim) & (d[:, 1] < .06) & ((np.abs(d[:, 0]) > .058) | (d[:, 2] < -.055)) & (d[:, 1] > -.2)
    r, q = cranio(m.pos, cab + CEN); k = e & (r > 1) & (d[:, 1] > .09 if longo else d[:, 1] > -9); m.pos[k] = (cab + CEN + q[k] / r[k][:, None] * RAIO).astype(m.pos.dtype); return e
def escurece(m, h, e, cor):
    """couro cabeludo escuro embaixo das mechas, com a beirada do cabelo esfumada"""
    px = len(h); k = np.zeros((px, px), np.uint8); t = m.uv[e[m.tri].all(1)] * px; [cv2.fillPoly(k, [np.int32(p)], 255) for p in t]; k = cv2.dilate(k, np.ones((5, 5), np.uint8)); 
    k = cv2.GaussianBlur(k, (0, 0), px / 170).astype(np.float32) / 255; r = np.random.default_rng(5); g = cv2.GaussianBlur(r.normal(size=(px, px)).astype(np.float32), (0, 0), 1.2); k = np.clip(k + g * .5 * k * (1 - k) * 4, 0, 1)[..., None]; return h * (1 - k) + np.array(cor, np.float32) * .42 * k

def _raizes(m, e, n, r):
    """pontos espalhados por igual no couro cabeludo"""
    T = m.pos[m.tri[e[m.tri].sum(1) >= 2]].astype(float); a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); a = np.minimum(a, np.percentile(a, 97)); i = r.choice(len(T), n * 9, p=a / a.sum()); u, v = r.random((2, n * 9)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; P = T[i, 0] + (T[i, 1] - T[i, 0]) * u[:, None] + (T[i, 2] - T[i, 0]) * v[:, None]; S = [P[0]]; dm = np.linalg.norm(P - P[0], axis=1)
    for _ in range(n - 1): j = int(np.argmax(dm)); S.append(P[j]); dm = np.minimum(dm, np.linalg.norm(P - P[j], axis=1))
    return np.array(S)
def fita(P, larg, lado, N, col, cols, vira):
    """fita de quads ao longo de P; lado = direcao da largura em cada ponto"""
    n = len(P); w = larg * np.interp(np.linspace(0, 1, n), [0, .25, .75, 1], [.8, 1, 1, .72]); A, B = P - lado * w[:, None] / 2, P + lado * w[:, None] / 2; V = np.stack([A, B], 1).reshape(-1, 3); Nn = np.repeat(N, 2, 0); u0, u1 = (col + .02) / cols, (col + .98) / cols; u0, u1 = (u1, u0) if vira else (u0, u1); v = np.linspace(.004, .996, n)
    uv = np.stack([np.tile([u0, u1], n), np.repeat(v, 2)], 1); t = [];
    for i in range(n - 1): a = i * 2; t += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    return V, Nn, uv, t
def junta(L, W_de):
    V, N, U, T = [], [], [], []; k = 0
    for v, n, u, t in L: V.append(v); N.append(n); U.append(u); T.append(np.array(t) + k); k += len(v)
    V, N, U, T = np.vstack(V), np.vstack(N), np.vstack(U), np.vstack(T); return V.astype(np.float32), T, U[T], W_de(V), N / np.linalg.norm(N, axis=1, keepdims=True)

def cacheado(m, e, cab, n=430, alto=.045, lado=.030, nuca=.035, frente=.02, larg=.030, semente=1):
    """mechas enroladas, deitadas umas por cima das outras; alto/lado/nuca = quanto o cabelo levanta em cada parte"""
    r = np.random.default_rng(semente); c = cab + CEN; L = []; R = _raizes(m, e, n, r)
    for p in R:
        d = p - cab; nn = (p - c) / RAIO ** 2; nn /= np.linalg.norm(nn); topo = np.clip((d[1] - .13) / .07, 0, 1); tras = np.clip(-(d[2] + .03) / .05, 0, 1); H = (lado * (1 - topo) + alto * topo) * (1 - tras * (1 - topo)) + nuca * tras * (1 - topo); H *= r.uniform(.55, 1.12)
        # foge do redemoinho, cai um pouco, e cada mecha tem vontade propria
        f = d - np.array([0, .215, -.035]); f -= nn * (f @ nn); f /= max(np.linalg.norm(f), 1e-5); al = r.normal(size=3); al -= nn * (al @ nn); al /= np.linalg.norm(al); t = f * .8 + al * .75; t /= np.linalg.norm(t); C = r.uniform(.75, 1.25) * (.030 + H * .75); na_testa = (d[2] > .070) & (d[1] > .15)
        if na_testa: t = np.array([d[0] * 3 + r.normal(0, .25), -.25, 1.]); t -= nn * (t @ nn) * .8; t /= np.linalg.norm(t); C *= 1.1
        s = np.linspace(0, 1, 6)[:, None]; P = p - nn * .004 + nn * H * np.sin(np.minimum(s * 2.3, 2.75)) + t * C * s ** 1.15
        if na_testa: P[:, 1] -= (frente * s ** 2.4)[:, 0]
        rr_, q = cranio(P, c, 1.02); P = np.where(rr_[:, None] < 1, c + q / np.maximum(rr_, .2)[:, None] * RAIO * 1.02, P)
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); rad = (P - c) / RAIO ** 2; rad /= np.linalg.norm(rad, axis=1, keepdims=True); l = np.cross(T, rad); l /= np.linalg.norm(l, axis=1, keepdims=True); gi = r.normal(0, .55); l = l * math.cos(gi) + np.cross(T, l) * math.sin(gi)
        L.append(fita(P, larg * r.uniform(.8, 1.25), l, rad * .8 + T * .15 + r.normal(0, .16, 3), r.integers(6), 6, r.random() < .5))
    return L
def comprido(m, e, cab, corpo, n=330, comp=(.30, .42), onda=.010, risca=.012, larg=.034, franja=26, semente=2):
    """cabelo longo: a mecha sai da risca, escorre pela cabeca e cai pelo ombro sem entrar no corpo"""
    r = np.random.default_rng(semente); c = cab + CEN; L = []; R = _raizes(m, e & (m.pos[:, 1] > cab[1] + .07), n, r); from_ = corpo
    from scipy.spatial import cKDTree; K = cKDTree(from_[0])
    for i, p in enumerate(R):
        d = p - cab
        if d[1] < .02: continue
        nn = (p - c) / RAIO ** 2; nn /= np.linalg.norm(nn); lad = np.sign(d[0] - risca) or 1; C = r.uniform(*comp) - max(0, .16 - d[1]) * .9; N = 12; ds = C / (N - 1); v = np.array([lad * .9, -.1, -.35 - 2.2 * max(0, d[2])]); v -= nn * (v @ nn); v /= np.linalg.norm(v); P = [p.copy()]; folga = r.uniform(1.02, 1.10); ph = r.uniform(0, 6.3); 
        for j in range(1, N):
            v = v * .62 + np.array([0, -1., 0]) * .42; v /= np.linalg.norm(v); q = P[-1] + v * ds; q[0] += onda * math.sin(ph + j * 1.05) * (j / N); q[2] += onda * .7 * math.cos(ph + j * .9) * (j / N); a, b = cranio(q, c, folga)
            if a < 1: q = c + b / a * RAIO * folga
            dd = q - cab
            if dd[2] > .045 and dd[1] < .15 and abs(dd[0]) < .074: q[0] = cab[0] + lad * .074     # nao cobre o rosto
            solto = np.clip((.02 - dd[1]) / .12, 0, 1); lx, lz = .092 + .075 * solto + .018 * (folga - 1.02) / .08, -.118 - .05 * solto; q[0] = cab[0] + np.clip(q[0] - cab[0], -lx, lx); q[2] = max(q[2], cab[2] + lz)      # nao abre em leque
            dist, k = K.query(q, k=4); nv = from_[1][k].mean(0); nv /= np.linalg.norm(nv); fora = float((q - from_[0][k].mean(0)) @ nv)
            if fora < .012 and dist[0] < .06: q = q + nv * (.012 - fora)
            v = (q - P[-1]); v[1] = min(v[1], -.35 * ds) if j > 4 else v[1]; v /= max(np.linalg.norm(v), 1e-6); P.append(q)
        P = np.array(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); rad = P - (c + [0, 0, -.0]); rad[:, 1] = np.where(P[:, 1] > c[1], rad[:, 1], 0); rad /= np.linalg.norm(rad, axis=1, keepdims=True); l = np.cross(T, rad); l /= np.maximum(np.linalg.norm(l, axis=1, keepdims=True), 1e-6); gi = r.normal(0, .22); l = l * math.cos(gi) + np.cross(T, l) * math.sin(gi)
        L.append(fita(P, larg * r.uniform(.8, 1.3), l, rad + r.normal(0, .08, 3), r.integers(6), 6, r.random() < .5))
    # franja: mechas finas que descem ate a sobrancelha, com vao no meio
    for i in range(franja):
        x = (i + .5) / franja * 2 - 1; x += r.normal(0, .04); a0 = np.array([x * .056, .204 - .012 * x * x, .066 - .012 * x * x]); P = []; C = .088 + .055 * abs(x) ** 2.2 + r.uniform(-.018, .008)
        for s in np.linspace(0, 1, 7):
            y = a0[1] + .012 * math.sin(s * 3) * (1 - s) - C * s; xx = a0[0] * (1 + .45 * s * abs(x)) + .008 * s * (x + r.normal(0, .03)); w = (y - CEN[1]) / RAIO[1]; zz = CEN[2] + RAIO[2] * math.sqrt(max(.04, 1 - min(w * w, .9) - (xx / RAIO[0]) ** 2 * .75)) * 1.05 + .017; P.append(cab + [xx, y, zz])
        P = np.array(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); rad = P - c; rad /= np.linalg.norm(rad, axis=1, keepdims=True); l = np.cross(T, rad); l /= np.linalg.norm(l, axis=1, keepdims=True); L.append(fita(P, .017 * r.uniform(.7, 1.2), l, rad, r.integers(6), 6, r.random() < .5))
    return L

def oculos(mc):
    """armacao sem aro: duas lentes, ponte e hastes finas. mc = 468 pontos do rosto ja no modelo. Devolve (metal, lente) como (V, T)"""
    M, Le = ([], []), ([], [])
    def tubo(P, r, k=6):
        P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); a = np.cross(T, [0, 1, 0.01]); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(T, a); n0 = sum(map(len, M[0])); an = np.arange(k) * 2 * math.pi / k
        M[0].append((P[:, None] + a[:, None] * np.cos(an)[None, :, None] * r + b[:, None] * np.sin(an)[None, :, None] * r).reshape(-1, 3))
        M[1].append([(n0 + i * k + j, n0 + i * k + (j + 1) % k, n0 + (i + 1) * k + (j + 1) % k) for i in range(len(P) - 1) for j in range(k)] + [(n0 + i * k + j, n0 + (i + 1) * k + (j + 1) % k, n0 + (i + 1) * k + j) for i in range(len(P) - 1) for j in range(k)])
    meio = (mc[168] + mc[6]) / 2; y = (mc[33] + mc[133] + mc[362] + mc[263])[1] / 4 - .003; z = meio[2] + .005; ex = .5 * (abs(mc[33][0] - mc[133][0]) + abs(mc[362][0] - mc[263][0])); xs = [(mc[33] + mc[133])[0] / 2, (mc[362] + mc[263])[0] / 2]; w, h_, ro = .0245, .0170, .009
    for x in xs:
        s = np.sign(x); x = x + s * .001; an = np.linspace(0, 2 * math.pi, 41)[:-1]; c, q = np.cos(an), np.sin(an); px = np.sign(c) * np.abs(c) ** .55 * w; py = np.sign(q) * np.abs(q) ** .62 * h_ - .001 * (px * s < 0); pz = z - .010 * np.clip((px * s + w) / (2 * w), 0, 1) ** 1.6 - .003 * (py < 0) * (-py / h_); an3 = np.stack([x + px, y + py, pz], 1); n0 = sum(map(len, Le[0])); Le[0].append(np.vstack([an3, an3.mean(0)])); Le[1].append([(n0 + i, n0 + (i + 1) % 40, n0 + 40) for i in range(40)])
        tubo(np.vstack([an3, an3[:1]]), .00035, 4)       # quina polida da lente, pega um fio de luz
        be = np.array([x + s * w * .98, y + .009, z - .010]); tubo([be + [-s * .004, 0, .002], be + [s * .004, 0, -.001], [s * .0735, y + .010, z - .022], [s * .0775, y + .009, .045 + meio[2] - .115], [s * .0775, y + .004, meio[2] - .110], [s * .076, y - .010, meio[2] - .122]], .0010)
    x0, x1 = xs[0] + w * .93 * (1 if xs[0] < 0 else -1), xs[1] - w * .93 * (1 if xs[1] > 0 else -1); tubo([[x0, y + .004, z - .001], [x0 * .5, y + .009, z + .003], [0, y + .0105, z + .004], [x1 * .5, y + .009, z + .003], [x1, y + .004, z - .001]], .0010)
    return [(np.vstack(a), np.vstack(b)) for a, b in (M, Le)]
