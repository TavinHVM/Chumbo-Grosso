"""python predio.py: fachada de predio de apartamento dos anos 80 a noite (so emissao) -> assets/cenario/tex/predio.jpg. 18 m x 36 m, emenda nos dois sentidos"""
import numpy as np, cv2, os
r = np.random.default_rng(1994); E = 86; W, H = 18 * E, 36 * E; A = 12; PD = 3 * E
def ru(px, py=None):
    a, b = max(3, round(W / px)), max(3, round(H / (py or px))); z = np.pad(r.random((b, a)).astype(np.float32), 3, mode="wrap"); s = cv2.resize(z, None, fx=W / a, fy=H / b, interpolation=cv2.INTER_CUBIC); y, x = int(3 * H / b), int(3 * W / a); s = s[y:y + H, x:x + W]; return cv2.resize(s, (W, H)) if s.shape != (H, W) else s
im = np.zeros((H, W, 3), np.float32); R = lambda x0, y0, x1, y1: np.s_[int(round(y0)):int(round(y1)), int(round(x0)):int(round(x1))]
C = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
parede, faixa, sombra = C("1d2129"), C("292b31"), C("0b0d12")
im[:] = parede
for x0, x1 in ((0, .55), (8.45, 9.55), (17.45, 18)): im[:, int(x0 * E):int(x1 * E)] = faixa                      # prumada de pastilha clara
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); past = ((xx % 7 < 1) | (yy % 7 < 1)); im[past] *= .86
def luz(q, tipo):   # comodo aceso: teto claro, parede, cortina, movel
    h, w = im[q].shape[:2]; v, u = np.mgrid[0:h, 0:w].astype(np.float32); u /= w; v /= h
    cor = {"lampada": C("ffc06a"), "forte": C("ffdf9f"), "fria": C("cfe6ea"), "tv": C("5f83c4"), "ambar": C("d97f3c")}[tipo]; f = {"lampada": .62, "forte": .86, "fria": .62, "tv": .36, "ambar": .46}[tipo] * r.uniform(.75, 1.1); lx = r.uniform(.25, .75)
    g = np.exp(-(((u - lx) * w / E) ** 2 + ((v - .12) * h / E) ** 2) / .9) * .75 + .42 - .16 * v; c = cor[None, None] * (g * f)[..., None]
    if r.random() < .62:   # cortina
        a, b = (0, r.uniform(.3, 1)) if r.random() < .5 else (r.uniform(0, .7), 1); m = ((u > a) & (u < b)).astype(np.float32); pr = .62 + .22 * np.sin(u * w / E * 2 * np.pi * 7 + np.sin(v * 3 + lx * 9)) + .08 * np.sin(u * w / E * 2 * np.pi * 17); c = c * (1 - m[..., None]) + c * (m * pr * r.uniform(.6, .95))[..., None]
    else:
        for _ in range(int(r.integers(1, 4))): a = r.uniform(0, .8); b = a + r.uniform(.08, .3); t = r.uniform(.5, .85); m = (u > a) & (u < b) & (v > t); c[m] *= .28          # movel na contraluz
        if r.random() < .16 and h > E:   # gente na janela
            Y, X_ = np.mgrid[0:h, 0:w].astype(np.float32); a = r.uniform(.25, .75) * w; y = h * .50; k = E * .115; d = np.minimum(np.hypot((X_ - a) / k, (Y - y) / (k * 1.25)), np.hypot((X_ - a) / (k * 2.1), (Y - y - k * 3.6) / (k * 2.2))); d = np.where((Y > y + k * 3.6) & (abs(X_ - a) < k * 2.0), .5, d); d = np.where((abs(X_ - a) < k * .45) & (Y > y) & (Y < y + k * 2.5), .5, d); c *= (1 - .86 * np.clip((1.04 - d) * 8, 0, 1))[..., None]
    im[q] = c
def escuro(q):
    h, w = im[q].shape[:2]; v, u = np.mgrid[0:h, 0:w].astype(np.float32); t = r.uniform(.5, 1.1); im[q] = C("12161e") * t; m = ((u / w + v / h * .5) % 1 < .16); im[q] += (m * .018)[..., None] * np.array([.7, .85, 1.], np.float32)
    if r.random() < .5: k = int(h * r.uniform(.2, 1)); im[int(q[0].start):int(q[0].start) + k, q[1]] = C("23262b") * (.85 + .15 * ((np.arange(k) % 5) > 1))[:, None, None]      # persiana baixada
def acende(p): return r.random() < p
def tipo(): return r.choice(["lampada", "forte", "fria", "tv", "ambar"], p=[.36, .2, .14, .17, .13])
for k in range(A):
    y = k * PD; im[R(0, y, W, y + .16 * E)] = faixa * 1.12; im[R(0, y + .16 * E, W, y + .21 * E)] *= .5                                           # laje e sombra dela
    for lado in (0, 1):   # dois apartamentos espelhados
        X = lambda a: (9 + (9 - a) if lado else a) * E; cxs = lambda a, b: tuple(sorted((X(a), X(b)))); casa = acende(.42)
        a, b = cxs(.9, 4.1); q = R(a, y + .34 * E, b, y + 2.95 * E); im[q] = sombra; s = R(a + .25 * E, y + .55 * E, b - .25 * E, y + 2.75 * E)      # sacada
        on = casa and acende(.55); (luz(s, tipo()) if on else escuro(s))
        for f in (.33, .66): xf = s[1].start + (s[1].stop - s[1].start) * f; im[R(xf - 2.2, y + .55 * E, xf + 2.2, y + 2.75 * E)] = C("0c0e12")
        if on: c = im[s].reshape(-1, 3).mean(0); im[R(a, y + .34 * E, b, y + .55 * E)] = c * .55; im[R(a, y + .55 * E, a + .25 * E, y + 2.95 * E)] += c * .22; im[R(b - .25 * E, y + .55 * E, b, y + 2.95 * E)] += c * .22
        if (k + lado) % 5 < 3: im[R(a - .08 * E, y + 1.95 * E, b + .08 * E, y + 3.0 * E)] = faixa * 1.2; im[R(a - .08 * E, y + 1.95 * E, b + .08 * E, y + 2.01 * E)] = faixa * 1.9    # peitoril de alvenaria
        else:   # grade
            for g in np.arange(a, b, .13 * E): im[R(g, y + 1.95 * E, g + 2, y + 2.95 * E)] = C("2b2f36")
            im[R(a, y + 1.93 * E, b, y + 1.98 * E)] = C("3a3f47")
        if acende(.3):   # roupa na sacada
            for _ in range(int(r.integers(2, 5))): u = r.uniform(a + 6, b - .5 * E); im[R(u, y + 1.98 * E, u + r.uniform(.2, .45) * E, y + r.uniform(2.3, 2.75) * E)] = C(r.choice(["4a4d55", "2c3a52", "4c2f30", "55524a"])) * r.uniform(.6, 1)
        for x0, x1, y0, y1, p in ((4.75, 6.25, 1.0, 2.2, .46), (6.75, 7.35, .95, 1.55, .3), (7.6, 8.2, 1.0, 2.2, .22)):   # quarto, banheiro, servico
            a, b = cxs(x0, x1); im[R(a - .07 * E, y + (y0 - .07) * E, b + .07 * E, y + (y1 + .1) * E)] = faixa * 1.25; q = R(a, y + y0 * E, b, y + y1 * E); (luz(q, "fria" if x1 - x0 < .7 and r.random() < .5 else tipo()) if casa and acende(p) else escuro(q)); m = (a + b) / 2; im[R(m - 1.6, y + y0 * E, m + 1.6, y + y1 * E)] = C("0c0e12"); im[R(a - .07 * E, y + (y1 + .06) * E, b + .07 * E, y + (y1 + .12) * E)] = faixa * 1.7
        if acende(.55):   # ar-condicionado de janela, com o choro embaixo
            a, b = cxs(5.15, 5.8); im[R(a, y + 2.36 * E, b, y + 2.76 * E)] = C("34373c"); im[R(a + 4, y + 2.42 * E, b - 4, y + 2.70 * E)] = C("202327"); [im.__setitem__(R(a + 4, y + g * E, b - 4, y + g * E + 1.5), C("34373c")) for g in (2.48, 2.55, 2.62)]
            m = int((a + b) / 2); L = int(r.uniform(.8, 2.4) * E); y0 = int(y + 2.76 * E)
            for t in range(L): im[(y0 + t) % H, m - 5:m + 5] *= 1 - .3 * (1 - t / L)
suj = np.clip((ru(60, 700) * .6 + ru(300) * .4 - .45) * 2.2, 0, 1); esc = im.max(-1) < .22; im *= np.where(esc, 1 - .38 * suj, 1)[..., None]; im *= np.where(esc, .92 + .16 * ru(5), 1)[..., None]
bri = cv2.GaussianBlur(np.pad(np.clip(im - .28, 0, 1), ((60, 60), (60, 60), (0, 0)), mode="wrap"), (0, 0), 9)[60:-60, 60:-60]; im = im + bri * .30
cv2.imwrite(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cenario", "tex", "predio.jpg"), (np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8), [1, 91]); print(im.shape, im.mean() * 255)
