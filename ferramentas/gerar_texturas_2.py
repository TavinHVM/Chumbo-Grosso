"""Texturas da Estacao e das ruas: ladrilho hidraulico, reboco descascado, taco, pastilha, brita, madeira pintada, asfalto quebrado.
Uso: python gerar_texturas_2.py  (tudo desenhado aqui, sem foto nenhuma)"""
import os
import numpy as np, cv2
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "texturas")
N = 1024; rng = np.random.default_rng(21)
def ruido(f, oit=4, n=N):
    f = 2 ** round(np.log2(f)); out = np.zeros((n, n), np.float32); amp = 1.; tot = 0
    for _ in range(oit):
        g = np.pad(rng.random((f, f)).astype(np.float32), 2, mode="wrap"); k = n // f
        out += amp * cv2.resize(g, ((f + 4) * k,) * 2, interpolation=cv2.INTER_CUBIC)[2 * k:2 * k + n, 2 * k:2 * k + n]; tot += amp; amp *= .55; f *= 2
        if f > n // 2: break
    out /= tot; return (out - out.min()) / (out.max() - out.min())
def h(c): return np.array([int(c[i:i + 2], 16) for i in (4, 2, 0)], np.float32) / 255
def mis(a, b, m): return a * (1 - m[..., None]) + b * m[..., None]
def dg(a, x0, x1): t = np.clip((a - x0) / (x1 - x0), 0, 1); return t * t * (3 - 2 * t)
def salvar(n, cor, alt, forca, asp):
    cv2.imwrite(f"{S}/{n}.jpg", (np.clip(cor, 0, 1) * 255).astype(np.uint8), [1, 90])
    dx = (np.roll(alt, -1, 1) - np.roll(alt, 1, 1)) * forca; dy = (np.roll(alt, -1, 0) - np.roll(alt, 1, 0)) * forca
    v = np.dstack([np.ones_like(dx), dy, -dx]); v /= np.linalg.norm(v, axis=2, keepdims=True); cv2.imwrite(f"{S}/{n}_n.jpg", ((v * .5 + .5) * 255).astype(np.uint8), [1, 92])
    cv2.imwrite(f"{S}/{n}_r.jpg", (np.clip(asp, 0, 1) * 255).astype(np.uint8), [1, 88]); print(n)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
big, med, fino, po = ruido(4, 6), ruido(12, 5), ruido(64, 3), ruido(256, 2)
def risco(q, larg=1, compr=120):
    r = np.zeros((N * 3, N * 3), np.uint8)
    for _ in range(q):
        x, y = rng.integers(0, N, 2); a = rng.random() * 6.28; l = rng.random() * compr
        for i in (0, 1, 2):
            for j in (0, 1, 2): cv2.line(r, (int(x + i * N), int(y + j * N)), (int(x + i * N + l * np.cos(a)), int(y + j * N + l * np.sin(a))), int(80 + 170 * rng.random()), larg, cv2.LINE_AA)
    return r[N:2 * N, N:2 * N].astype(np.float32) / 255

# ladrilho hidraulico: 4 por lado, estrela de oito pontas com cantoneira que fecha um circulo entre quatro pecas
k = 4; u = (xx * k) % 1 - .5; v = (yy * k) % 1 - .5; r = np.hypot(u, v); a = np.arctan2(v, u)
estrela = .30 + .075 * np.cos(8 * a); petala = .15 + .07 * np.cos(4 * a + np.pi)
rc = np.hypot(np.abs(u) - .5, np.abs(v) - .5)
creme, preto, ocre, cinza = h("a79d86"), h("2a2826"), h("7d5a34"), h("6a6b66")
e = .008; cor = np.ones((N, N, 3), np.float32) * creme
cor = mis(cor, cinza, dg(estrela - r, -e, e)); cor = mis(cor, creme, dg(estrela - .035 - r, -e, e)); cor = mis(cor, preto, dg(petala - r, -e, e)); cor = mis(cor, ocre, dg(.05 - r, -e, e))
cor = mis(cor, preto, dg(.24 - rc, -e, e)); cor = mis(cor, ocre, dg(.19 - rc, -e, e)); cor = mis(cor, creme, dg(.09 - rc, -e, e))
cor = mis(cor, preto, dg(.022 - np.abs(np.maximum(np.abs(u), np.abs(v)) - .47), -.004, .004) * dg(rc, .24, .26))
idt = (np.floor(xx * k) + np.floor(yy * k) * k).astype(int); tom = (.82 + .3 * rng.random(k * k)).astype(np.float32)[idt]
junta = dg(np.minimum(.5 - np.abs(u), .5 - np.abs(v)), .002, .009)
trinca = np.zeros((N, N), np.uint8)
for q in range(5):
    p = np.array([rng.integers(0, k) * N / k + rng.random() * N / k, rng.integers(0, k) * N / k], float); d = np.array([rng.random() - .5, 1.])
    L = [p.copy()]
    for _ in range(12): d = d + (rng.random(2) - .5) * .9; d /= np.linalg.norm(d); p = p + d * N / k / 11; L.append(p.copy())
    cv2.polylines(trinca, [np.int32(L)], False, 255, 2, cv2.LINE_AA)
tr = trinca.astype(np.float32) / 255
gasto = dg(big * .6 + med * .5, .55, .85)
cor = mis(cor, cor.mean(2, keepdims=True) * .6 + h("8d8472") * .4, gasto * .55) * tom[..., None] * (.62 + .5 * big + .16 * (fino - .5))[..., None]
cor = mis(h("2b2621") * np.ones_like(cor), cor, junta * (1 - tr * .9)); cor *= (1 - .35 * dg(med, .62, .9))[..., None]
salvar("ladrilho", cor, junta * .8 - tr * .6 + fino * .10 + po * .05, 2.2, .42 + .35 * gasto + .15 * (fino - .5) + .4 * (1 - junta))

# reboco descascado: tinta creme que soltou, tinta verde velha por baixo e massa crua no fundo
q = ruido(2, 6) * .5 + big * .3 + med * .22 + fino * .08; l1, l2 = np.quantile(q, .90), np.quantile(q, .965)
t1, t2 = dg(q, l1 - .006, l1 + .006), dg(q, l2 - .008, l2 + .008)
massa = h("8d8475") * (.7 + .5 * fino + .2 * po)[..., None]; verde = h("9a9f90") * (.8 + .3 * med)[..., None]; tinta = np.ones((N, N, 3), np.float32) * (.84 + .2 * ruido(6, 4) + .06 * (po - .5))[..., None]
cor = mis(mis(tinta, verde, t1), massa, t2)
beira = np.exp(-((q - l1) / .010) ** 2) * (q < l1); cor *= (1 - .28 * np.exp(-((q - l1 - .012) / .010) ** 2))[..., None]; cor = cor + beira[..., None] * .06
esc = cv2.GaussianBlur(cv2.resize(ruido(32, 3)[:8], (N, N)), (0, 0), 3); esc = dg(esc * (.4 + .8 * big), .45, .8); cor *= (1 - .42 * esc)[..., None] * (1 - .20 * dg(ruido(4, 5), .5, .85))[..., None]
cv = risco(14, 1, 240); cor *= (1 - .4 * cv)[..., None]
salvar("descascado", cor, 1.2 * (1 - t1) + .8 * (1 - t2) + .16 * fino * t2 + .06 * po - .5 * cv, 1.7, .72 + .2 * t1 - .1 * esc)

# taco de escritorio em espinha de peixe
cor = np.zeros((N, N, 3), np.float32); alt = np.zeros((N, N), np.float32); w, l = 64, 256; tons = [h(c) for c in ("6b4526", "7a5130", "5c3a20", "80593a", "694223")]
veio = ruido(8, 6); veioH = cv2.resize(veio[:128], (N, N)); veioV = veioH.T
for i in range(-20, 40):
    for j in range(-10, 40):
        for tipo in (0, 1):
            # par de tacos em L repetindo de (w, w)
            x0 = i * w + (0 if tipo == 0 else 0); y0 = i * w
            if tipo == 0: X0, Y0, W, H = x0 + j * 2 * l, y0, l, w
            else: X0, Y0, W, H = x0 + j * 2 * l + l, y0 - l + w, w, l
            X0 -= 0; tomt = tons[rng.integers(5)] * (.8 + .35 * rng.random()); dx, dy = rng.integers(0, N, 2)
            for ox in (-N, 0, N):
                for oy in (-N, 0, N):
                    a0, b0, a1, b1 = max(X0 + ox, 0), max(Y0 + oy, 0), min(X0 + ox + W, N), min(Y0 + oy + H, N)
                    if a1 <= a0 or b1 <= b0: continue
                    vv = (veioH if tipo == 0 else veioV); vv = np.roll(vv, (dy, dx), (0, 1))[b0:b1, a0:a1]
                    gx = np.minimum(np.arange(a0, a1) - (X0 + ox), (X0 + ox + W - 1) - np.arange(a0, a1)); gy = np.minimum(np.arange(b0, b1) - (Y0 + oy), (Y0 + oy + H - 1) - np.arange(b0, b1)); b = np.clip(np.minimum(gx[None], gy[:, None]) / 3., 0, 1)
                    cor[b0:b1, a0:a1] = tomt * (.7 + .55 * vv)[..., None] * (.25 + .75 * b)[..., None]; alt[b0:b1, a0:a1] = b
gasto = dg(big * .6 + med * .5, .5, .85); cor = mis(cor, h("7c7061") * (.5 + .4 * fino)[..., None], gasto * .5)
salvar("taco", cor * (.75 + .4 * med)[..., None], alt * .7 + .2 * fino, 1.4, .38 + .45 * gasto + .2 * (1 - alt))

# pastilha de vidro 2 x 2 cm, com umas caidas
k = 32; u = (xx * k) % 1; v = (yy * k) % 1; idt = (np.floor(xx * k) + np.floor(yy * k) * k).astype(int); t = rng.random(k * k); falta = rng.random(k * k) < .025
tom = (.72 + .5 * t).astype(np.float32)[idt]; b = dg(np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)), .05, .13) * (~falta)[idt]
cor = mis(h("4c463c") * np.ones((N, N, 3), np.float32), np.ones((N, N, 3), np.float32) * tom[..., None] * .92, b) * (.62 + .5 * big)[..., None] * (1 - .3 * dg(med, .6, .9))[..., None]
salvar("pastilha", cor, b, 1.5, .28 + .5 * (1 - b) + .2 * dg(med, .5, .9))

# brita e dormente
P = rng.random((900, 2)); from scipy.spatial import cKDTree
rep = np.concatenate([P + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); d, ix = cKDTree(rep).query(np.dstack([xx, yy]).reshape(-1, 2), k=2); idc = (ix[:, 0] % 900).reshape(N, N); bd = (d[:, 1] - d[:, 0]).reshape(N, N).astype(np.float32); dom = 1 - np.clip(d[:, 0].reshape(N, N) / .026, 0, 1).astype(np.float32)
t = (.45 + .75 * rng.random(900)).astype(np.float32)[idc]; m = dg(bd, .001, .008)
salvar("brita", h("6f6a63") * (t * (.35 + .65 * m) * (.6 + .5 * big + .2 * fino))[..., None], m * .7 + dom * .8 + t * .4, 2.6, np.full((N, N), .9, np.float32))

# madeira pintada descascando, tabua na vertical
nt = 8; u = (xx * nt) % 1; it = np.floor(xx * nt).astype(int); veio = cv2.resize(ruido(64, 4)[:24], (N, N), interpolation=cv2.INTER_CUBIC); q = med * .5 + big * .35 + veio * .28 + .05 * rng.random(nt).astype(np.float32)[it]
l = np.quantile(q, .80); t = dg(q, l - .015, l + .015); junta = dg(np.minimum(u, 1 - u), .01, .035); mad = h("6a5440") * (.45 + .8 * veio)[..., None]; tin = np.ones((N, N, 3), np.float32) * (.8 + .25 * big + .12 * (veio - .5))[..., None]
cor = mis(tin, mad, t) * (.2 + .8 * junta)[..., None] * (1 - .25 * np.exp(-((q - l - .02) / .012) ** 2))[..., None]
salvar("tinta_madeira", cor, junta * 1.2 + (1 - t) * .5 + veio * .25, 1.8, .6 + .3 * t)

# asfalto quebrado: remendo, trinca de couro de jacare e buraco
A = cv2.imread(f"{S}/asfalto.jpg").astype(np.float32) / 255; A = cv2.resize(A, (N, N)); P = rng.random((130, 2)); rep = np.concatenate([P + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)])
jx, jy = (ruido(24, 3) - .5) * .03, (ruido(24, 3) - .5) * .03; d, ix = cKDTree(rep).query(np.dstack([xx + jx, yy + jy]).reshape(-1, 2), k=2); bd = (d[:, 1] - d[:, 0]).reshape(N, N).astype(np.float32); z = dg(big, .42, .62)
tr = (1 - dg(bd, .0015, .0060)) * z; bur = dg(big * .7 + med * .4, .83, .87)
pedra = cv2.imread(f"{S}/brita.jpg").astype(np.float32) / 255; cor = mis(A * (1 - .75 * tr)[..., None], pedra * .7, bur); rem = ((xx > .08) & (xx < .36) & (yy > .55) & (yy < .93)).astype(np.float32); rem = cv2.GaussianBlur(rem, (0, 0), 2) * (1 - bur); cor = mis(cor, A * .55, rem * .8)
salvar("asfalto_ruim", cor, po * .5 + fino * .3 - tr * 1.1 * (1 - rem) - bur * 1.5 + rem * .4, 2.0, .82 + .1 * bur - .1 * rem)
