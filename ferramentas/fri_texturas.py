"""Materiais que repetem do Frigorifico: azulejo branco, painel de camara fria, telha de zinco e piso ceramico. Uso: python fri_texturas.py"""
import os
import numpy as np, cv2
T = os.path.dirname(os.path.abspath(__file__)) + "/../assets/texturas"; N = 1024; rng = np.random.default_rng(214)
def tile(f, oit=5):
    out = np.zeros((N, N), np.float32); amp = 1.; tot = 0
    for _ in range(oit):
        if f > N // 2: break
        g = np.pad(rng.random((f, f)).astype(np.float32), 2, mode="wrap"); k = N // f; b = cv2.resize(g, ((f + 4) * k,) * 2, interpolation=cv2.INTER_CUBIC); out += amp * b[2 * k:2 * k + N, 2 * k:2 * k + N]; tot += amp; amp *= .55; f *= 2
    return out / tot
def norm(a, fo): dx = (np.roll(a, -1, 1) - np.roll(a, 1, 1)) * fo; dy = (np.roll(a, -1, 0) - np.roll(a, 1, 0)) * fo; n = np.dstack([np.ones_like(dx), dy, -dx]); n /= np.linalg.norm(n, axis=2, keepdims=True); return n * .5 + .5
def cor(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (4, 2, 0)], np.float32)
def sv(n, c, alt, fo, r): [cv2.imwrite(f"{T}/{n}{s}.jpg", (np.clip(a, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90]) for s, a in (("", c), ("_n", norm(alt, fo)), ("_r", np.dstack([r] * 3)))]
def malha_de(n, junta):   # quadriculado: devolve distancia da borda normalizada e o numero de cada peca
    t = N // n; y, x = np.mgrid[0:N, 0:N]; u, v = x % t, y % t; b = np.minimum(np.minimum(u, t - 1 - u), np.minimum(v, t - 1 - v)).astype(np.float32); return np.clip((b - junta) / 2, 0, 1), (y // t) * n + x // t, u / t, v / t
g1, g2, g3 = tile(4), tile(16), tile(64, 3); yy = np.arange(N)[:, None] / N
esc = cv2.GaussianBlur(np.repeat(np.roll(rng.random((1, N)).astype(np.float32), 3, 1), N, 0), (0, 0), sigmaX=5, sigmaY=.1); esc = np.clip((esc - esc.mean()) * 9, 0, 1) * tile(4, 3)   # escorrido
# azulejo branco 15x15, dezesseis por lado (2,4 m): rejunte encardido, peca trocada, lascada e faltando
n = 16; b, q, u, v = malha_de(n, 1.4); tom = (.9 + .1 * rng.random(n * n)).astype(np.float32); amar = (rng.random(n * n) < .07).astype(np.float32); falta = np.zeros(n * n, np.float32); falta[[77, 198]] = 1; lasc = np.zeros(n * n, np.float32); lasc[[5, 60, 61, 93, 140, 171, 214, 233]] = 1
c = cor("dfe0d8")[None, None] * tom[q][..., None]; c = c * (1 - amar[q][..., None]) + c * np.array([.8, .93, 1.])[None, None] * amar[q][..., None]; sujo = np.clip(g1 * 1.5 - .5, 0, 1); c = c * (1 - .16 * sujo - .22 * esc)[..., None]
rej = cor("6b6557") * (.7 + .5 * g2)[..., None]; c = rej * (1 - b[..., None]) + c * b[..., None]; canto = lasc[q] * np.clip((u + v + g3 * .5 - 1.75) * 30, 0, 1); f = np.maximum(falta[q] * b, canto); c = c * (1 - f[..., None]) + cor("8d8272") * (.6 + .6 * g3)[..., None] * f[..., None]
rac = np.zeros((N, N), np.float32); [cv2.polylines(rac, [np.array([(x0 + i * 16, y0 + int(9 * np.sin(i * 1.3 + x0)) + i * k) for i in range(9)])], False, 1., 1, cv2.LINE_AA) for x0, y0, k in ((520, 300, 6), (130, 700, -8), (800, 860, 3))]; c *= (1 - .6 * rac)[..., None]
sv("fri_azulejo", c, b * .5 - f * .5 - rac * .1 + .02 * g3, 2.2, .82 - b * (.62 - .3 * sujo) + f * .5)
# painel de camara: chapa branca com junta em pe a cada 1,2 m, escorrido e ferrugem na emenda
x = np.arange(N)[None, :] / N; j = np.minimum(x, 1 - x) * np.ones((N, 1)); jt = np.clip((j - .004) * 260, 0, 1).astype(np.float32); fer = np.clip((1 - j * 14) * 1.2, 0, 1) * np.clip(g2 * 3 - 1.5, 0, 1); am = np.clip(tile(8, 4) * 6 - 3.9, 0, 1)
c = cor("d6dad6")[None, None] * (.86 + .2 * g1 - .13 * esc)[..., None]; c = c * (1 - .7 * fer[..., None]) + cor("5a3018") * .7 * fer[..., None]; c = c * (.35 + .65 * jt)[..., None]; c *= (1 - .1 * am)[..., None]
sv("fri_painel", c, jt * .6 + am * .12 + g1 * .1, 2.0, .34 + .25 * g1 + .4 * fer)
# telha de zinco ondulada (12 ondas), com emenda e ferrugem
on = (.5 + .5 * np.sin(x * 2 * np.pi * 12)) * np.ones((N, 1)); em = np.clip(1 - np.abs(yy - .5) * 180, 0, 1) * np.ones((1, N)); fe = np.clip((tile(5 if N % 5 == 0 else 4, 6) - .56) * 9, 0, 1) * (.4 + .6 * on)
c = cor("8f969a")[None, None] * (.55 + .5 * on)[..., None] * (.8 + .35 * g1)[..., None]; c = c * (1 - .8 * fe[..., None]) + cor("5e3017") * (.6 + .7 * g2)[..., None] * .8 * fe[..., None]; c *= (1 - .5 * em)[..., None]
sv("fri_zinco", c.astype(np.float32), (on * 6 + em).astype(np.float32), 1.0, .4 + .45 * fe + .1 * g1)
# geada: cristal miudo, com azul no fundo
c = cor("dfe8ee")[None, None] * (.74 + .22 * g1 + .16 * g3)[..., None] * np.array([1.04, 1., .96])[None, None]; br = (rng.random((N, N)) > .997).astype(np.float32); c = np.clip(c + .3 * cv2.GaussianBlur(br, (0, 0), .8)[..., None], 0, 1)
sv("fri_geada", c.astype(np.float32), g2 * .5 + g3 * .5 + .2 * cv2.GaussianBlur(rng.random((N, N)).astype(np.float32), (0, 0), 1.5), 3.2, .62 + .25 * g3 - .3 * br)
# piso ceramico de industria, 24x11 em pe de galinha nao: fileira amarrada, cor de barro lavado
t1, t2 = 128, 64; Y, X = np.mgrid[0:N, 0:N]; lin = Y // t2; XX = (X + (lin % 2) * t1 // 2) % N; u, v = XX % t1, Y % t2; d = np.minimum(np.minimum(u, t1 - 1 - u), np.minimum(v, t2 - 1 - v)).astype(np.float32); b = np.clip((d - 2) / 2.5, 0, 1); q = lin * 8 + XX // t1; tom = (.78 + .3 * rng.random(q.max() + 1)).astype(np.float32)
c = cor("9a9186")[None, None] * tom[q][..., None] * (.75 + .4 * g1)[..., None]; c = cor("3a352e") * (1 - b[..., None]) + c * b[..., None]; c *= (1 - .3 * np.clip(g2 * 2 - 1, 0, 1))[..., None]
sv("fri_piso", c, b * .5 + .06 * g3, 2.0, .62 - .34 * b * g1 - .1 * b)
