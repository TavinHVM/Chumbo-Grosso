"""Pichacao feita como tinta de verdade: a lata solta tinta por tempo, entao onde a mao demora fica grosso e escorre, onde corre fica ralo e mostra a parede.
faz(texto, jeito, cor) grava assets/cenario/tex/pixo_<nome>.png e devolve (nome, proporcao largura/altura).
jeitos: "reto" (pixo alto e pontudo, letra grudada), "mao" (frase corrida: minuscula vira letra emendada, maiuscula vira letra de forma torta), "bomb" (letra gorda com contorno), "rolo" (rolinho de parede, traco chato e seco)"""
import os, re, sys, unicodedata, zlib
import numpy as np, cv2
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cenario", "tex")
# letra de forma: tracos em caixa de 1 x 2 (y pra baixo). Varias tem perna sobrando, como quem risca com pressa
L = {
 "A": ["0,2 .45,0 .95,2", ".12,1.3 .9,1.15"], "B": [".1,2 .12,0 .8,.25 .75,.8 .12,1 .95,1.35 .85,1.85 .1,2"], "C": [".95,.2 .3,.05 .05,.9 .2,1.85 1,1.75"], "D": [".1,0 .12,2 .95,1.3 .85,.4 .05,.05"],
 "E": [".95,.05 .1,.1 .12,1.95 1,1.9", ".1,1 .75,.92"], "F": [".95,.05 .1,.1 .1,2.2", ".1,1 .7,.92"], "G": [".95,.25 .4,0 .05,.9 .25,1.9 .9,1.75 .9,1.05 .5,1.08"], "H": [".1,0 .08,2", ".9,0 .95,2.15", ".08,1.1 .92,.95"],
 "I": [".5,0 .48,2"], "J": [".75,0 .75,1.7 .4,2 .05,1.6"], "K": [".12,0 .1,2", ".95,.05 .12,1.05 1,2.1"], "L": [".12,0 .1,1.95 1,1.88"], "M": ["0,2 .15,0 .5,1.1 .85,0 1,2.1"], "N": [".05,2 .1,0 .9,2 .95,-.1"],
 "O": [".5,0 .05,.7 .15,1.7 .6,2 .98,1.2 .85,.3 .45,.02"], "P": [".1,2.2 .12,.05 .9,.3 .85,.9 .1,1.1"], "Q": [".5,0 .05,.7 .15,1.7 .6,2 .98,1.2 .85,.3 .45,.02", ".6,1.5 1.05,2.25"], "R": [".1,2 .12,.05 .9,.3 .8,.9 .12,1.05 1,2.1"],
 "S": [".95,.2 .4,0 .1,.45 .85,1.2 .75,1.8 .05,1.9"], "T": ["0,.08 1.05,0", ".52,.05 .5,2.1"], "U": [".08,0 .1,1.6 .5,2 .9,1.6 .95,-.05"], "V": [".02,0 .5,2.05 1,-.1"], "W": ["0,0 .25,2 .5,.9 .75,2 1.05,-.1"], "X": [".02,0 1,2.1", "1,0 0,2"],
 "Y": [".02,0 .5,1 1,-.05", ".5,1 .45,2.15"], "Z": [".02,.08 .98,.02 .02,1.95 1.05,1.88"], "?": [".1,.4 .5,0 .9,.4 .5,1 .5,1.45", ".5,1.85 .52,1.95"], "!": [".5,0 .48,1.4", ".5,1.85 .5,1.95"], ",": [".5,1.85 .35,2.3"], ".": [".5,1.92 .52,1.98"], "-": [".1,1.1 .9,1.05"],
 "0": [".5,0 .05,.7 .15,1.7 .6,2 .98,1.2 .85,.3 .45,.02"], "1": [".2,.4 .55,0 .52,2"], "2": [".1,.4 .5,0 .9,.4 .1,1.95 1,1.9"], "3": [".1,.15 .8,.1 .4,.85 .95,1.3 .6,1.95 .05,1.8"], "4": [".7,2 .72,0 .05,1.3 1,1.25"], "5": [".9,.05 .2,.08 .15,.85 .9,1.1 .75,1.8 .05,1.9"], "6": [".8,0 .1,1.1 .3,1.95 .9,1.6 .7,1 .1,1.2"], "7": [".05,.08 .95,.02 .4,2"], "8": [".5,1 .1,.4 .5,0 .9,.4 .5,1 .05,1.6 .5,2 .95,1.6 .5,1"], "9": [".9,.8 .3,.95 .1,.4 .6,0 .95,.5 .7,2"],
}
L["Ê"] = L["E"]
# segunda opcao de algumas letras, pra mesma palavra nunca repetir desenho
L2 = {"A": [".02,2.1 .5,0 1,2", ".05,1.55 1.05,1.2"], "E": [".9,0 .12,.12 .05,1 .15,1.95 .95,2", ".02,.95 .85,1.02"], "O": [".55,.08 .1,.35 .08,1.6 .45,2 .92,1.7 .95,.5 .6,0"], "R": [".08,2.1 .1,0 .75,.1 .92,.5 .15,1 .9,1.95"], "S": [".9,.1 .25,.12 .15,.75 .8,1.15 .85,1.7 .3,2 0,1.7"], "T": ["-.05,.12 1.1,.05", ".5,0 .45,2.1"], "M": [".05,2.1 .08,0 .5,.9 .92,.05 .95,2"], "N": ["0,2.1 .12,.05 .85,1.95 .9,0"], "I": [".5,.0 .52,2.05"], "V": ["0,.05 .45,2 .98,0"], "D": [".12,0 .08,2.05 .85,1.6 .9,.6 .1,-.02"], "C": [".9,.3 .5,0 .1,.6 .08,1.5 .5,2 .98,1.8"]}
# minuscula emendada: altura do corpo de 1 a 2, haste ate 0, perna ate 3
M = {
 "a": ["0,1.9 .5,1.12 .28,1.12 .08,1.5 .2,1.92 .5,1.8 .74,1.12 .72,1.8 1,1.88"], "b": ["0,1.8 .32,1 .42,.12 .24,.12 .18,1.1 .2,1.85 .5,1.98 .74,1.55 .5,1.2 .24,1.5"], "c": [".72,1.25 .45,1.05 .12,1.4 .16,1.85 .48,2 .92,1.8"], "d": [".72,1.2 .4,1.05 .1,1.45 .2,1.92 .52,1.85 .8,1.1 .9,.08 .78,1.2 .8,1.85 1.05,1.9"],
 "e": ["0,1.8 .5,1.5 .62,1.2 .4,1.05 .14,1.4 .22,1.88 .6,1.98 .98,1.78"], "f": ["0,1.9 .42,1 .6,.2 .42,.05 .3,.6 .28,2 .18,2.8", ".02,1.2 .7,1.08"], "g": [".74,1.2 .4,1.05 .1,1.42 .22,1.85 .55,1.75 .78,1.12 .72,2.4 .42,2.9 .12,2.62 .5,2.2 1.02,1.8"], "h": ["0,1.85 .3,1 .38,.1 .2,.1 .14,2 .2,1.55 .5,1.1 .7,1.25 .7,1.85 1,1.9"],
 "i": ["0,1.8 .3,1.1 .27,1.78 .62,1.9", ".36,.66 .4,.72"], "j": ["0,1.75 .4,1.1 .36,2.4 .1,2.9 -.1,2.6 .6,1.85", ".45,.66 .48,.72"], "k": ["0,1.85 .3,1 .36,.1 .18,.12 .14,2", ".72,1.1 .18,1.55 .9,2"], "l": ["0,1.8 .34,.9 .4,.1 .2,.1 .17,1.6 .36,1.98 .76,1.8"], "m": ["0,1.3 .14,1.1 .12,2 .2,1.45 .42,1.1 .5,1.3 .48,2 .58,1.45 .82,1.1 .92,1.3 .92,1.85 1.22,1.88"], "n": ["0,1.3 .14,1.1 .12,2 .22,1.45 .5,1.1 .68,1.3 .68,1.85 1,1.88"],
 "o": ["0,1.7 .5,1.05 .12,1.4 .2,1.92 .58,1.92 .78,1.42 .5,1.06 .6,1.3 1.02,1.2"], "p": [".08,1.1 .1,2.9 .12,1.5 .46,1.06 .78,1.42 .58,1.9 .16,1.85"], "q": [".74,1.2 .4,1.05 .1,1.42 .22,1.9 .58,1.8 .78,1.1 .76,2.95 1.05,2.3"], "r": ["0,1.5 .16,1.05 .2,1.98 .24,1.45 .5,1.1 .82,1.2"], "s": ["0,1.95 .42,1.08 .3,1.35 .62,1.72 .4,2 .08,1.88 .6,1.95 .85,1.8"], "t": ["0,1.8 .34,.4 .28,1.75 .5,1.98 .86,1.8", "-.05,1.06 .72,.96"],
 "u": ["0,1.2 .12,1.1 .12,1.75 .38,1.98 .66,1.7 .74,1.1 .74,1.82 1.04,1.88"], "v": ["0,1.1 .34,1.98 .66,1.12 .98,1.2"], "x": [".04,1.1 .78,1.98", ".78,1.08 0,2"], "y": ["0,1.15 .16,1.75 .42,1.85 .74,1.1 .6,2.5 .2,2.92 .1,2.5 1,1.85"], "z": [".05,1.14 .72,1.08 .05,1.95 .5,1.9 .95,1.95"],
}
CORES = {"preto": (14, 13, 16), "branco": (214, 210, 200), "vermelho": (138, 18, 16), "azul": (24, 40, 96), "prata": (150, 152, 156), "verde": (24, 74, 44), "vinho": (74, 14, 22)}
def curva(P, n=10):
    P = np.array(P, float); out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])
def pontos(t): return np.array([[float(q) for q in c.split(",")] for c in t.split()])
def ruido(rng, h, w, passo): return cv2.resize(rng.random((max(2, int(h / passo) + 2), max(2, int(w / passo) + 2))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)

def lata(tr, W, H, rng, carga=1., escorre=.5, pingo=1.):
    """tr: lista de (pontos em px, raio, ritmo). ritmo > 1 = mao rapida, tinta rala. Devolve cobertura 0..1"""
    dens = np.zeros((H, W), np.float32); longe = np.zeros((H, W), np.float32); grupos = {}
    for P, r, rit in tr:
        d = np.linalg.norm(np.diff(P, axis=0), axis=1); 
        if d.sum() < 1e-3: continue
        s = np.concatenate([[0], np.cumsum(d)]); n = max(2, int(s[-1] / max(.8, r * .12))); u = np.linspace(0, s[-1], n); Q = np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], 1); T = np.gradient(Q, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-6); k = max(2, int(r * .8 / max(.8, r * .12))); vira = 1 - (T * np.roll(T, k, 0)).sum(1); vira[:k] = 0
        x = u / s[-1]; vel = rit * (.62 + .62 * np.sin(np.clip(x * 1.08, 0, 1) * np.pi) ** .6) / (1 + 1.1 * np.clip(vira, 0, 1.4)); vel *= 1 + .10 * np.sin(x * rng.uniform(4, 14) + rng.uniform(0, 6)); w = (s[-1] / n) / (vel * 1.9 * r); chave = round(np.log(r) * 7) / 7; grupos.setdefault(chave, []).append((Q, w))
    for ch, L_ in grupos.items():
        r = np.exp(ch); imp = np.zeros((H, W), np.float32)
        for Q, w in L_:
            i = np.floor(Q).astype(int); f = Q - i
            for dx in (0, 1):
                for dy in (0, 1):
                    a, b = i[:, 0] + dx, i[:, 1] + dy; ok = (a >= 0) & (a < W) & (b >= 0) & (b < H); np.add.at(imp, (b[ok], a[ok]), (w * np.abs(1 - dx - f[:, 0]) * np.abs(1 - dy - f[:, 1]))[ok])
        R = int(r * 1.35) + 2; yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; di = np.hypot(xx, yy) / r; K = np.clip((1.28 - di) / .56, 0, 1); K = (K * K * (3 - 2 * K)).astype(np.float32); dens += cv2.filter2D(imp, -1, K, borderType=cv2.BORDER_CONSTANT); longe += cv2.GaussianBlur(imp, (0, 0), r * 1.9) * (r * r * 7)
    dens *= 2.5 * carga * (.86 + .28 * ruido(rng, H, W, 40)); r = float(np.median([t[1] for t in tr])); a = 1 - np.exp(-dens * (1 + .5 * (rng.random((H, W)).astype(np.float32) - .5)))
    # nevoa: gotinha solta em volta do traco
    pr = np.clip(longe * .030 * pingo, 0, .5); g = (rng.random((H, W)) < pr).astype(np.float32); g2 = (rng.random((H, W)) < pr * .06).astype(np.float32); a = np.maximum(a, cv2.GaussianBlur(g, (0, 0), .7) * 1.25); a = np.maximum(a, np.clip(cv2.GaussianBlur(cv2.dilate(g2, np.ones((3, 3))), (0, 0), .8), 0, 1)); a = np.maximum(a, np.clip(longe * .055, 0, .13))
    # escorrido nasce onde juntou mais tinta
    if escorre > 0:
        lim = np.percentile(dens[dens > .5], 90) if (dens > .5).any() else 9e9; cy, cx = np.where(dens > lim)
        for _ in range(int(escorre * max(1, len(tr)) * .55 + rng.random())):
            if not len(cy): break
            j = rng.integers(len(cy)); x, y = float(cx[j]), float(cy[j]); d = r * rng.gamma(2.2, 2.2) * min(1.6, dens[cy[j], cx[j]] / max(lim, .1)); w = r * rng.uniform(.13, .24); m = np.zeros((H, W), np.float32); tt = np.linspace(0, 1, max(4, int(d / 2))); X = x + np.cumsum(rng.normal(0, .10, len(tt))); Y = y + d * tt
            for k in range(len(tt) - 1): cv2.line(m, (int(X[k] * 16), int(Y[k] * 16)), (int(X[k + 1] * 16), int(Y[k + 1] * 16)), float(.98 - .20 * tt[k]), max(1, int(round(2 * w * (1 - .35 * tt[k])))), cv2.LINE_AA, 4)
            cv2.circle(m, (int(X[-1] * 16), int(Y[-1] * 16)), int(w * 1.25 * 16), 1., -1, cv2.LINE_AA, 4); a = np.maximum(a, m)
    return np.clip(a, 0, 1)

def poro(a, rng, forca=1.):
    """a parede aspera nao pega tinta em todo poro, e o tempo come um pouco"""
    H, W = a.shape; g = ruido(rng, H, W, 2.2) * .6 + ruido(rng, H, W, 5) * .4; gasto = ruido(rng, H, W, 60) * .6 + ruido(rng, H, W, 18) * .4; b = np.clip(a * (1.12 + .1 * forca) - forca * .62 * np.clip(g - .52, 0, 1) - forca * .9 * np.clip(gasto - .70, 0, 1), 0, 1); return b
def torce(P, rng, f): return P + f * np.stack([np.sin(P[:, 1] * 1.3 + rng[0]) * .5 + np.sin(P[:, 0] * .9 + rng[1]) * .5, np.sin(P[:, 0] * .55 + rng[2]) + .4 * np.sin(P[:, 0] * 1.7 + rng[3])], 1)

def acento(nfd, x, y, lw, tr, rit):
    if "\u0327" in nfd: tr.append((curva([[x + lw * .5, y + 1.95], [x + lw * .66, y + 2.2], [x + lw * .36, y + 2.42]]), rit))
    if "\u0303" in nfd: tr.append((curva([[x - .02, y - .02], [x + lw * .3, y - .22], [x + lw * .62, y - .04], [x + lw * 1.05, y - .26]]), rit * 1.2))
    if "\u0301" in nfd: tr.append((np.linspace([x + lw * .42, y - .02], [x + lw * .95, y - .46], 8), rit * 1.3))
    if "\u0302" in nfd: tr.append((np.array([[x + lw * .1, y - .04], [x + lw * .5, y - .42], [x + lw * .92, y - .02]]), rit * 1.2))

def riscos(texto, jeito, rng):
    """devolve [(pontos, ritmo)] e o tamanho da caixa, em unidades de meia letra"""
    tr, maxx, maxy = [], 0, 0; fase = rng.uniform(0, 6.3, 4)
    for li, linha in enumerate(texto.split("\n")):
        x = .7; y0 = .9 + li * 2.75; cansa = 1.; ult = None
        for ic, ch in enumerate(linha):
            corr = jeito == "mao" and ch.islower(); nfd = unicodedata.normalize("NFD", ch if corr else ch.upper()); b = nfd[0]
            if ch == " ": x += {"reto": .30, "mao": .62}.get(jeito, .5); ult = None; continue
            if corr:
                g = M.get(b)
                if g is None: continue
                esc = rng.uniform(.90, 1.10) * cansa; lw = .80 * esc * rng.uniform(.9, 1.14); y = y0 + rng.normal(0, .05); 
                for it, t in enumerate(g):
                    p = pontos(t) + rng.normal(0, .028, pontos(t).shape); q = np.stack([x + p[:, 0] * lw - .16 * (p[:, 1] - 2) * lw, y + 2 + (p[:, 1] - 2) * esc], 1)
                    if it == 0 and isinstance(ult, tuple): q[0] = ult[0][-1] * .5 + q[0] * .5; ult[0][-1:] = q[:1]
                    c = curva(q, 9); tr.append((c, rng.uniform(.9, 1.35)))
                    if it == 0: ult = tr[-1]
                if b in "pjxkbf": ult = None
                acento(nfd, x + .1 * lw, y + .72 if "\u0327" not in nfd else y, lw * .8, tr, 1.1); larg = max(pontos(g[0])[:, 0].max(), .55); x += lw * (larg - .02)
            else:
                g = L2[b] if b in L2 and rng.random() < .5 else L.get(b)
                if g is None: continue
                if jeito == "reto":
                    # pixo: alto, estreito, tudo quina, perna furando a linha de baixo e letra encostada na outra
                    lw = .50 * (.42 if b in "I!,.1" else 1.25 if b in "MW" else 1.) * rng.uniform(.88, 1.14); alt = 1.62 * rng.uniform(.95, 1.05); inc = rng.normal(.02, .02); desce = rng.uniform(0, .55) * (rng.random() < .45); sobe = rng.uniform(0, .4) * (rng.random() < .3)
                    for it, t in enumerate(g):
                        p = pontos(t) + rng.normal(0, .022, pontos(t).shape); q = np.stack([x + p[:, 0] * lw - inc * (p[:, 1] - 1), y0 + p[:, 1] * alt], 1)
                        if it == 0 and len(q) > 1:
                            if q[-1, 1] > y0 + alt * 1.7: q[-1] += (q[-1] - q[-2]) * desce / 2
                            if q[0, 1] < y0 + alt * .3: q[0] += (q[0] - q[1]) * sobe / 2
                        tr.append((np.vstack([np.linspace(u, v, 14, endpoint=False) for u, v in zip(q, q[1:])] + [q[-1:]]), rng.uniform(.85, 1.25)))
                    acento(nfd, x, y0 - .05, lw, tr, 1.); x += lw + .13 * rng.uniform(.6, 1.3)
                else:
                    esc = rng.uniform(.86, 1.12) * cansa; lw = .80 * esc * (.42 if b in "I!,.1" else 1.2 if b in "MW" else 1.) * rng.uniform(.86, 1.16); y = y0 + rng.normal(0, .08); inc = rng.normal(.09, .05); gi = rng.normal(0, .045)
                    for it, t in enumerate(g):
                        p = pontos(t) + rng.normal(0, .045, pontos(t).shape); u, v = p[:, 0] * lw, (p[:, 1] - 1) * esc; q = np.stack([x + u * np.cos(gi) - v * np.sin(gi) - inc * v, y + 1 + v * np.cos(gi) + u * np.sin(gi)], 1); c = curva(q, 9)
                        if it == 0 and isinstance(ult, np.ndarray) and rng.random() < .16: tr.append((np.linspace(ult, c[0], 8), 2.6))
                        tr.append((c, rng.uniform(.85, 1.3)))
                    ult = c[-1].copy(); acento(nfd, x, y, lw, tr, 1.); x += lw + .24 * rng.uniform(.5, 1.35)
            cansa *= .996
            maxx = max(maxx, x)
        maxy = y0
    if jeito == "reto":
        alto = 1.62 * 2; e = rng.random()
        if e < .45: tr.append((np.linspace([.3, .9 + alto * 1.10], [maxx + .15, .9 + alto * 1.05], 30), 1.7))
        elif e < .75: tr.append((np.array([[.35, .9 + alto * .5], [.62, .9 + alto * .42], [.62, .9 + alto * .6], [.35, .9 + alto * .5]]), 1.2))
        # marca pequena da turma no canto
        if rng.random() < .55: z = .30; ox, oy = maxx + .15, .9 + rng.uniform(0, 1.6); [tr.append((np.stack([ox + i * .26 + pontos(t)[:, 0] * z * .7, oy + pontos(t)[:, 1] * z], 1), 1.5)) for i, b in enumerate(str(rng.choice(["94", "VN", "93", "GN", "3X"]))) for t in L[b]]; maxx += .85
    elif jeito == "mao":
        tr = [(torce(P, fase, .10), k) for P, k in tr]
        if rng.random() < .35: tr.append((curva([[.6, maxy + 2.45], [maxx * .5, maxy + 2.32 + rng.normal(0, .06)], [maxx, maxy + 2.5], [maxx * .55, maxy + 2.62]], 14), 2.0))
    return tr, maxx + .6, (.9 + 1.62 * 2 + 1.1) if jeito == "reto" else maxy + 2.95

def bomba(texto, W, H, rng, dentro, fora):
    """letra gorda de duas cores, uma tapando a outra"""
    letras = [c for c in unicodedata.normalize("NFC", texto.upper()) if c != " "]; n = len(letras); lw = W / (n * .80 + .55); rgb = np.zeros((H, W, 3), np.float32); a = np.zeros((H, W), np.float32); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cont = []
    for i, ch in enumerate(letras):
        nfd = unicodedata.normalize("NFD", ch); m = np.zeros((H, W), np.uint8); gi = rng.normal(0, .10); cx, cy = lw * (.62 + i * .80), H * (.50 + rng.normal(0, .035)); eh = H * (.225 if "\u0301" not in nfd and "\u0303" not in nfd else .20) * rng.uniform(.94, 1.06); g = [pontos(t) for t in L.get(nfd[0], L["O"])]; tt = []
        [tt.append(q) for q, _ in (lambda z: (acento(nfd, 0, .1, 1, z, 1), z)[1])([])]
        for p in g + tt:
            u, v = (p[:, 0] - .5) * lw * .52, (p[:, 1] - 1) * eh; q = np.stack([cx + u * np.cos(gi) - v * np.sin(gi), cy + u * np.sin(gi) + v * np.cos(gi)], 1); cv2.polylines(m, [np.int32(curva(q, 8) * 16)], False, 255, int(lw * (.21 if nfd[0] in 'GEBRSAKP' else .29)), cv2.LINE_AA, 4)
        m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), lw * .055) > .42; fecha = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(lw * .07) | 1,) * 2)); C, _ = cv2.findContours(fecha, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); C = [c[:, 0].astype(float) for c in C if len(c) > lw * .22]
        # enche em vai e vem, sem capricho
        an = rng.uniform(-.5, .5); passo = lw * .085; sw = []; dirx, diry = np.cos(an), np.sin(an)
        for k in range(-int(H / passo), int(H / passo)):
            t = np.linspace(-lw, lw, 90); X = cx + t * dirx - k * passo * diry; Y = cy + t * diry + k * passo * dirx; ix, iy = np.clip(X.astype(int), 0, W - 1), np.clip(Y.astype(int), 0, H - 1); d = np.where(cv2.erode(fecha, np.ones((3, 3), np.uint8), iterations=max(1, int(lw * .018)))[iy, ix] > 0)[0]
            for s_ in np.split(d, np.where(np.diff(d) > 1)[0] + 1):
                if len(s_) > 2: sw.append((np.stack([X[s_], Y[s_] + rng.normal(0, 1.2)], 1), passo * .74, rng.uniform(1.1, 1.8)))
        k_ = cv2.GaussianBlur(fecha.astype(np.float32), (0, 0), 2)
        fa = lata(sw, W, H, rng, .85, 0, .35) if sw else np.zeros((H, W), np.float32); apaga = k_ * .97; rgb = rgb * (1 - apaga[..., None] * .0) ; a = a * (1 - apaga * (a > 0) * .0); rgb = rgb * (1 - fa[..., None]) + np.array(dentro, np.float32) * (.94 + .12 * ruido(rng, H, W, 30))[..., None] * fa[..., None]; a = np.maximum(a, fa); cobre = np.clip(k_ * 1.4 - .2, 0, 1) * np.clip(fa * 1.6, 0, 1)
        # contorno
        ou = []
        for c in C:
            c = np.stack([cv2.GaussianBlur(np.r_[c[-20:, j], c[:, j], c[:20, j]].astype(np.float32).reshape(-1, 1), (1, 0 + 13), 4).ravel()[20:-20] for j in (0, 1)], 1); s0 = rng.integers(len(c)); c = np.roll(c, s0, 0); c = np.vstack([c, c[:int(len(c) * .03) + 2]]); ou.append((c, lw * .036, rng.uniform(.8, 1.05)))
        oa = lata(ou, W, H, rng, 1.05, .5, .55); rgb = rgb * (1 - oa[..., None]) + np.array(fora, np.float32) * oa[..., None]; a = np.maximum(a, oa)
        # brilho riscado
        if C: c = C[0]; j = np.argmin(c[:, 0] + c[:, 1]); q = c[j] + np.array([lw * .10, lw * .10]); br = lata([(np.array([q, q + [lw * .07, -lw * .015]]), lw * .02, .9)], W, H, rng, 1, 0, .2); rgb = rgb * (1 - br[..., None] * .8) + 225 * br[..., None] * .8
    return np.clip(rgb, 0, 255), a

def rolinho(tr, W, H, rng, w):
    """tinta de parede no rolinho: ponta quadrada, falha seca no fim do traco"""
    a = np.zeros((H, W), np.float32)
    for P, _ in tr:
        # so as quinas interessam
        T = np.diff(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-6); q = [0] + [i for i in range(1, len(P) - 1) if (T[i - 1] * T[i]).sum() < .985] + [len(P) - 1]
        for i, j in zip(q, q[1:]):
            A, B = P[i], P[j]; d = B - A; L_ = np.linalg.norm(d)
            if L_ < w * .3: continue
            d /= L_; A, B = A - d * w * .42, B + d * w * .42; L_ += w * .84; n = np.array([-d[1], d[0]]); lu, lv = max(8, int(L_)), max(6, int(w)); seco = np.linspace(0, 1, lu)[None] ** 1.8 * rng.uniform(.1, .75); risco = np.repeat(cv2.GaussianBlur(rng.random((lv, 1)).astype(np.float32), (1, 5), 1.), lu, 1) * .55 + cv2.resize(rng.random((lv, max(3, lu // 24))).astype(np.float32), (lu, lv), interpolation=cv2.INTER_CUBIC) * .45; t = np.clip((risco - seco * .75 + .12) * 7, 0, 1).astype(np.float32); bo = np.minimum(np.arange(lv), np.arange(lv)[::-1])[:, None] / (w * .06); t *= np.clip(bo + rng.random((lv, 1)) * .4, 0, 1); src = np.float32([[0, 0], [lu, 0], [0, lv]]); dst = np.float32([A - n * w / 2, B - n * w / 2, A + n * w / 2]); a = np.maximum(a, cv2.warpAffine(t.astype(np.float32), cv2.getAffineTransform(src, dst), (W, H), flags=cv2.INTER_LINEAR))
    return a

def desenha(texto, jeito="mao", cor=(12, 12, 14), alvo=None, altura=None, semente=None, fora=(14, 13, 16)):
    """devolve BGRA. alvo=(W, H) encaixa numa folha de tamanho certo"""
    rng = np.random.default_rng(zlib.crc32((texto + jeito).encode()) if semente is None else semente)
    if jeito == "bomb":
        n = len(texto.replace(" ", "")); H = altura or 420; W = int(H * (.62 * n + .35)); W, H = alvo or (W, H); rgb, a = bomba(texto, W, H, rng, cor, fora); a = poro(a, rng, .7)
        return np.dstack([rgb[..., ::-1], a * 255]).astype(np.uint8)
    tr, lx, ly = riscos(texto, "reto" if jeito == "rolo" else jeito, rng)
    if alvo: W, H = alvo; e = min(W / lx, H / ly); ox, oy = (W - lx * e) / 2, (H - ly * e) / 2
    else: H = altura or (430 if jeito in ("reto", "rolo") else int(105 * ly)); e = H / ly; W = int(lx * e); ox = oy = 0
    if jeito == "rolo": a = rolinho([(np.array(P) * e + [ox, oy], k) for P, k in tr], W, H, rng, .30 * e)
    else: r = {"reto": .070, "mao": .066}[jeito] * e; a = lata([(np.array(P) * e + [ox, oy], r * rng.uniform(.92, 1.1), k) for P, k in tr], W, H, rng, 1., .5 if jeito == "mao" else .38)
    a = poro(a, rng); im = np.zeros((H, W, 4), np.uint8); im[..., :3] = np.clip(np.array(cor[::-1], np.float32) * (.88 + .24 * ruido(rng, H, W, 12))[..., None], 0, 255); im[..., 3] = (a * 255).astype(np.uint8); return im

def nome_de(texto, jeito, cor): return "pixo_" + re.sub(r"[^a-z0-9]+", "_", unicodedata.normalize("NFD", texto.lower()).encode("ascii", "ignore").decode()).strip("_")[:28] + "_%03x" % (zlib.crc32(f"{texto}{jeito}{cor}".encode()) % 4096)
def faz(texto, jeito="mao", cor=(12, 12, 14), refaz=False):
    """nome de arquivo e proporcao ficam os mesmos se a folha ja existe: a malha assada continua servindo"""
    nome = nome_de(texto, jeito, cor); arq = f"{TEX}/{nome}.png"; v = cv2.imread(arq, -1) if os.path.exists(arq) else None; im = desenha(texto, jeito, cor, (v.shape[1], v.shape[0]) if v is not None else None)
    if v is None or refaz: cv2.imwrite(arq, im)
    return nome, im.shape[1] / im.shape[0]
VELHOS = ["falar com ninguém", "volta logo, trem", "aqui jaz o ponto final", "ZÓIO 94", "KBÇA", "OS TREM BÃO", "RATIM VL. NOVA", "PINGO", "ZÓIO", "caroço mata", "que trem", "trem nenhum volta", "quem viu não fala", "cadê o trem?", "OBRA PARADA DESDE 1991", "não pise no cimento fresco", "OBRA PARADA", "desde sempre", "CAROÇO MATA PARADO"]
if __name__ == "__main__":
    if "refaz" in sys.argv:
        n = 0
        for t in VELHOS:
            for j in ("mao", "reto"):
                for c in CORES.values():
                    if os.path.exists(f"{TEX}/{nome_de(t, j, c)}.png"): faz(t, j, c, True); n += 1
        print("refeitos", n, "de", len([f for f in os.listdir(TEX) if f.startswith("pixo_") and f.endswith(".png")])); sys.exit()
    P = [("cadê o trem?", "mao", "branco"), ("CAROÇO MATA PARADO", "mao", "preto"), ("ZÓIO 94", "reto", "preto"), ("KBÇA", "reto", "azul"), ("PRAGA", "rolo", "preto"), ("quem viu não fala", "mao", "vermelho"), ("ZÓI", "bomb", "prata"), ("GNOMO", "bomb", "branco"), ("OS TREM BÃO", "reto", "preto")]
    f = np.random.default_rng(1).normal(0, 1, (2100, 1900, 3)).astype(np.float32); f = cv2.GaussianBlur(f, (0, 0), 1.2) * 14 + np.array([140, 158, 170], np.float32); x = y = 10; linha = 0
    for t, j, c in P:
        i = desenha(t, j, CORES[c]).astype(np.float32); s = (270 if j == "mao" else 400) / i.shape[0]; i = cv2.resize(i, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)[:, :1880]
        if x + i.shape[1] > 1890: x = 10; y += linha + 10; linha = 0
        al = i[..., 3:] / 255; h, w = i.shape[:2]; h = min(h, f.shape[0] - y); f[y:y + h, x:x + w] = f[y:y + h, x:x + w] * (1 - al[:h]) + i[:h, :, :3] * al[:h]; x += w + 20; linha = max(linha, h)
    cv2.imwrite("/tmp/pixo.png", f.clip(0, 255).astype(np.uint8))
