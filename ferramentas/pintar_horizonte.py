"""Pinta a volta inteira da cidade no fundo (Goiania de noite: serra baixa, predios de apartamento, telhados, caixas d'agua)
e a textura de nuvem. Uso: python3 pintar_horizonte.py [pasta]. Faixa de -5 a +25 graus de altura, 360 graus de volta."""
import sys, math, numpy as np, cv2
S = sys.argv[1] if len(sys.argv) > 1 else "assets/texturas/"
rg = np.random.default_rng(1994); W, H = 8192, 1024; G0, G1 = -5.0, 25.0
y = lambda g: int(round((G1 - g) / (G1 - G0) * H)); px = W / 360.0

def nuvem(w, h, celulas, oit=5, s=0):
    r = np.random.default_rng(s); out = np.zeros((h, w), np.float32); a, soma = 1.0, 0
    for o in range(oit):
        cx, cy = celulas * 2 ** o, max(2, int(celulas * 2 ** o * h / w)); g = r.random((cy, cx)).astype(np.float32); g = np.pad(g, 2, mode="wrap")
        big = cv2.resize(g, (int(w * (cx + 4) / cx), int(h * (cy + 4) / cy)), interpolation=cv2.INTER_CUBIC); ox, oy = int(w * 2 / cx), int(h * 2 / cy); out += a * big[oy:oy + h, ox:ox + w]; soma += a; a *= .52
    return out / soma

cor = np.zeros((H, W, 3), np.float32); alfa = np.zeros((H, W), np.float32)
def cobre(m, c): global cor, alfa; m3 = m[..., None]; cor[:] = cor * (1 - m3) + np.asarray(c, np.float32) * m3; alfa[:] = np.maximum(alfa, m)
def bruma(forca, ate):
    """nevoa clara entre uma fileira e outra: o que esta longe some embaixo"""
    g = np.linspace(G1, G0, H, dtype=np.float32)[:, None]; k = forca * np.clip((ate - g) / (ate + 1.0), 0, 1) ** 1.4; cor[:] = cor * (1 - k[..., None]) + np.array((.105, .092, .082), np.float32) * k[..., None]

# serra
x = np.arange(W); s = sum(a * np.sin(x / W * 2 * np.pi * f + p) for a, f, p in ((.5, 3, 1), (.35, 7, 2), (.18, 17, .4), (.08, 41, 3))); topo = np.array([y(1.7 + v) for v in s])
m = (np.arange(H)[:, None] >= topo[None]).astype(np.float32); cobre(m, (.050, .050, .056)); bruma(.8, 3.5)
for _ in range(1100):      # luzinhas da periferia no pe da serra
    a, b = int(rg.integers(W)), y(rg.normal(.6, .45)); cor[b:b + 2, a:a + 2] += np.array((.42, .30, .16)) * rg.uniform(.2, 1)

def torre(cx, larg, alto, escuro, aceso, luz, det):
    """predio de apartamento de goiania: corpo, prumada de sacada, caixa d'agua em cima, luz de obstaculo"""
    x0, x1 = int(cx - larg / 2), int(cx + larg / 2); t, base = y(alto), y(-1.5); c = np.array((escuro, escuro * 1.02, escuro * 1.12), np.float32); X = np.arange(x0, x1) % W; cor[t:base, X] = c; alfa[t:base, X] = 1
    claro = X[: int(larg * rg.uniform(.25, .4))] if rg.random() < .5 else X[-int(larg * rg.uniform(.25, .4)):]; cor[t:base, claro] = c * 1.45      # a face virada pra avenida
    cw = max(3, int(larg * rg.uniform(.22, .45))); cx0 = x0 + int((larg - cw) * rg.uniform(.2, .8)); ch = int(rg.uniform(.35, .7) * H / 30); C = np.arange(cx0, cx0 + cw) % W; cor[t - ch:t, C] = c * .85; alfa[t - ch:t, C] = 1
    if rg.random() < .45: a = cx0 + cw // 2; h_ = int(rg.uniform(.4, 1.1) * H / 30); cor[t - ch - h_:t - ch, a % W] = c; alfa[t - ch - h_:t - ch, a % W] = .8; cor[t - ch - h_ - 2:t - ch - h_ + 2, np.arange(a - 2, a + 2) % W] = (1.1, .06, .03); alfa[t - ch - h_ - 2:t - ch - h_ + 2, np.arange(a - 2, a + 2) % W] = 1
    andar = det; nc = max(2, int(larg / (det * 1.05))); lw = larg / nc; tipo = rg.random(nc)
    for k, yy in enumerate(range(t + int(andar * .6), min(base, y(-.6)), int(andar))):
        if tipo[0] < .5: cor[yy + int(andar * .72):yy + int(andar * .72) + 1, X] *= .72                  # laje
        for j in range(nc):
            jx = x0 + int((j + .22) * lw); jw = max(2, int(lw * (.56 if tipo[j] > .35 else .3))); jh = max(2, int(andar * (.5 if tipo[j] > .35 else .3))); q = np.arange(jx, jx + jw) % W; r = rg.random()
            if tipo[j] < .12: continue
            if r < aceso: v = luz * rg.uniform(.35, 1.0); tom = ((1, .74, .42), (1, .86, .62), (.72, .86, 1), (.45, .62, 1))[rg.choice(4, p=(.5, .28, .16, .06))]; cor[yy:yy + jh, q] = np.array(tom) * v; cor[yy:yy + jh, q[: max(1, jw // 3)]] *= rg.uniform(.35, 1)
            else: cor[yy:yy + jh, q] = c * rg.uniform(.45, .8)

def fileira(n, larg, alto, escuro, aceso, luz, det, juntas=9):
    cen = rg.uniform(0, W, juntas)
    for _ in range(n):
        cx = (rg.choice(cen) + rg.normal(0, W * .035)) % W if rg.random() < .7 else rg.uniform(0, W); torre(cx, rg.uniform(*larg), max(1.2, rg.normal(*alto)), escuro * rg.uniform(.8, 1.2), aceso * rg.uniform(.3, 1.6), luz, det * rg.uniform(.9, 1.15))
fileira(230, (18, 44), (3.6, 1.1), .060, .13, .42, 6); bruma(.62, 5.0)
fileira(110, (36, 82), (6.2, 1.9), .043, .12, .75, 9); bruma(.45, 5.5)
fileira(34, (70, 150), (9.0, 2.6), .026, .10, 1.15, 14, 7); bruma(.28, 4.5)

# bairro perto: telhado de duas aguas, muro, copa de arvore, caixa d'agua, antena
b8 = np.zeros((H, W + 600), np.uint8); jan = []
a = 0
while a < W:
    w = int(rg.uniform(90, 230)); h = rg.uniform(.7, 2.3); r = rg.random()
    if r < .62:
        cu = rg.uniform(.35, .9); cv2.fillPoly(b8, [np.int32([(a - 8, y(h)), (a + w // 2, y(h + cu)), (a + w + 8, y(h)), (a + w, y(-5)), (a, y(-5))])], 255, cv2.LINE_AA)
        if rg.random() < .5: q = a + int(w * rg.uniform(.15, .7)); e = y(h + cu * .55); cv2.rectangle(b8, (q, e - 22), (q + 30, e - 2), 255, -1); [cv2.line(b8, (q + d, e), (q + d, e + 26), 255, 3) for d in (3, 27)]
        if rg.random() < .6:
            q = a + int(w * rg.uniform(.3, .8)); e = y(h + cu + rg.uniform(.5, 1.1)); cv2.line(b8, (q, y(h)), (q, e), 255, 2, cv2.LINE_AA); [cv2.line(b8, (q - l, e + 3 + i * 5), (q + l, e + 1 + i * 5), 200, 1, cv2.LINE_AA) for i, l in enumerate((13, 11, 9, 7))]
    elif r < .82: cv2.rectangle(b8, (a, y(h + .6)), (a + w, y(-5)), 255, -1); [cv2.line(b8, (a + int(w * u), y(h + .6)), (a + int(w * u), y(h + .85)), 255, 2) for u in np.arange(.05, 1, .15)]
    else:
        gal = [(a + rg.normal(w / 2, w / 4.5), y(h + rg.normal(1.0, .55)), rg.uniform(10, 27)) for _ in range(24)]
        for gx, gy, gr in gal:
            cv2.circle(b8, (int(gx), int(gy)), int(gr), 255, -1, cv2.LINE_AA)
            for _ in range(46): t = rg.uniform(0, 6.28); d = gr * rg.uniform(.85, 1.3); cv2.circle(b8, (int(gx + math.cos(t) * d), int(gy + math.sin(t) * d)), int(rg.integers(1, 5)), 255, -1, cv2.LINE_AA)
        cv2.rectangle(b8, (a + w // 2 - 7, y(h)), (a + w // 2 + 7, y(-5)), 255, -1); cv2.rectangle(b8, (a, y(.6)), (a + w, y(-5)), 255, -1)
    if r < .82 and rg.random() < .16: jan.append((a + int(w * rg.uniform(.15, .7)), y(h * rg.uniform(.35, .7)), int(rg.uniform(12, 20)), int(rg.uniform(12, 18)), rg.uniform(.4, 1.0)))
    a += int(w * rg.uniform(.75, 1.0))
b8[:, :600] = np.maximum(b8[:, :600], b8[:, W:]); cobre(b8[:, :W].astype(np.float32) / 255, (.0125, .0125, .0155))
for a, b, w, h, v in jan: Q = np.arange(a, a + w) % W; cor[b:b + h, Q] = np.array((1, .70, .36)) * v; cor[b:b + h, Q[: w // 2]] *= rg.uniform(.15, .8)
# postes da rua de tras, com fio e lampada de sodio
halo = np.zeros((H, W, 3), np.float32); P = [(int(k * W / 26 + rg.uniform(-60, 60)), rg.uniform(3.0, 4.6)) for k in range(26)]
fio = np.zeros((H, W + 600), np.uint8)
for i, (a, g) in enumerate(P):
    cv2.line(fio, (a, y(-5)), (a, y(g)), 255, 5, cv2.LINE_AA); cv2.line(fio, (a - 20, y(g - .25)), (a + 20, y(g - .25)), 255, 3); b, g2 = P[(i + 1) % 26]; b += W if b < a else 0
    for o in (-18, 0, 18): t = np.linspace(0, 1, 40); cv2.polylines(fio, [np.int32(np.stack([a + o + (b - a) * t, y(0) - ((g - .2) * (1 - t) + (g2 - .2) * t - 1.7 * t * (1 - t) * 2) * H / 30], 1))], False, 170, 1, cv2.LINE_AA)
    if rg.random() < .7: l = y(g - .9); cv2.line(fio, (a, l + 6), (a + 26, l), 255, 2, cv2.LINE_AA); halo[l:l + 3, (a + 20) % W:(a + 32) % W] = np.array((1, .62, .26)) * 60
fio[:, :600] = np.maximum(fio[:, :600], fio[:, W:]); cobre(fio[:, :W].astype(np.float32) / 255, (.0125, .0125, .0155))
halo = sum(cv2.GaussianBlur(halo, (0, 0), q) * p for q, p in ((3, .55), (14, .5), (44, .9))); cor += np.minimum(halo, 1.6); alfa = np.maximum(alfa, np.clip(halo.max(2) * .8, 0, .7))
alfa = cv2.GaussianBlur(alfa, (0, 0), .7); out = np.dstack([np.sqrt(np.clip(cor, 0, 1.5) / 1.5), alfa]); im = (np.clip(out, 0, 1) * 255 + rg.random(out.shape) * .9).clip(0, 255).astype(np.uint8)
cv2.imwrite(S + "horizonte.png", cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA))
n = 1024; f = lambda a, lo=.28, hi=.74: np.clip((a - lo) / (hi - lo), 0, 1); nb = np.dstack([f(nuvem(n, n, 4, 7, 5)), f(nuvem(n, n, 7, 7, 8)), 1 - np.abs(f(nuvem(n, n, 6, 6, 11)) * 2 - 1)]); cv2.imwrite(S + "nuvem.png", (nb[..., ::-1] * 255).astype(np.uint8))
