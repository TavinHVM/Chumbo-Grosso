"""python3 vidro_arame.py: vidro aramado sujo de galpao, com a noite da cidade borrada atras -> assets/cenario/tex/vidro_arame.jpg (2,4 x 1,6 m)"""
import numpy as np, cv2, os
W, H = 1200, 800; r = np.random.default_rng(12)
def ru(px):
    a, b = max(2, W // px), max(2, H // px); return cv2.resize(r.random((b + 2, a + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
v, u = np.mgrid[0:H, 0:W].astype(np.float32); u /= W; v /= H
im = np.stack([.050 + .035 * (1 - v), .066 + .045 * (1 - v), .098 + .060 * (1 - v)], -1)                    # ceu de chuva por tras do vidro martelado
for x, y, s, c, f in ((.18, .80, .10, (1, .62, .28), .42), (.72, .70, .07, (1, .72, .40), .30), (.46, .92, .16, (.75, .85, 1), .12), (.90, .30, .20, (.8, .5, .3), .08)): im += (np.exp(-(((u - x) * 1.5) ** 2 + (v - y) ** 2) / (2 * s * s)) * f)[..., None] * np.array(c, np.float32)
im *= (.80 + .40 * ru(7) * ru(23))[..., None]                                                               # martelado
suj = np.clip(.55 * ru(140) + .35 * ru(46) + .25 * ru(11) - .25, 0, 1); esc = np.clip(cv2.resize(r.random((3, 300)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) - .45, 0, 1); suj = np.clip(suj * .8 + esc * .7 * (.4 + v), 0, 1)
nq = 4                                                                                                         # quatro panos por tres: cada um com a sua sujeira e a borda encardida
for i in range(nq):
    for j in range(3):
        m = np.s_[j * H // 3:(j + 1) * H // 3, i * W // nq:(i + 1) * W // nq]; h, w = suj[m].shape; y, x = np.mgrid[0:h, 0:w]; b = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 60; suj[m] = np.clip(suj[m] * r.uniform(.6, 1.2) + .75 * np.exp(-b * 1.6), 0, 1); im[m] *= r.uniform(.78, 1.12)
im = im * (1 - .82 * suj[..., None]) + .010 * suj[..., None] * np.array([1, .85, .6], np.float32)
p = 15; dx = np.abs((u * W + 1.2 * np.sin(v * 40)) % p - p / 2); dy = np.abs((v * H + 1.2 * np.sin(u * 60)) % p - p / 2); arame = np.clip(1.3 - np.minimum(dx, dy), 0, 1); im *= (1 - .55 * arame)[..., None]
for (a, b, q) in ((2, 1, 1), (0, 0, 0)):                                                                        # um pano quebrado, outro remendado de papelao
    m = np.s_[b * H // 3 + 4:(b + 1) * H // 3 - 4, a * W // nq + 4:(a + 1) * W // nq - 4]; h, w = im[m].shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    if q:   # buraco de pedrada: poligono de ponta seca, com trinca saindo das pontas
        n = 13; an = np.sort(r.random(n) * 6.28); ra = np.where(np.arange(n) % 2, r.uniform(20, 38, n), r.uniform(48, 84, n)); cx_, cy_ = a * W / nq + w * .5, b * H / 3 + h * .52; P = np.stack([cx_ + ra * np.cos(an), cy_ + ra * np.sin(an)], 1); cv2.fillPoly(im, [P.astype(np.int32)], (.026, .034, .052), cv2.LINE_AA); cv2.polylines(im, [P.astype(np.int32)], True, (.17, .20, .25), 1, cv2.LINE_AA)
        for k in range(0, n, 2): t = np.linspace(1, r.uniform(1.6, 2.6), 6); L = np.stack([cx_ + ra[k] * t * np.cos(an[k] + .09 * np.sin(t * 4 + k)), cy_ + ra[k] * t * np.sin(an[k] + .09 * np.sin(t * 4 + k))], 1); cv2.polylines(im, [L.astype(np.int32)], False, (.13, .15, .19), 1, cv2.LINE_AA)
    else: im[m] = np.array([.034, .025, .016]) * (.8 + .3 * ru(5)[m] + .1 * np.sin(y * .8))[..., None]
cv2.imwrite(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cenario", "tex", "vidro_arame.jpg"), (np.clip(im, 0, 1)[..., ::-1] ** (1 / 1.35) * 255).astype(np.uint8), [1, 92])
