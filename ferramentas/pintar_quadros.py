"""Transforma as fotos do jogo em quadro de quadrinho: nanquim, aguada e papel.
Uso: python pintar_quadros.py <pasta das fotos> [nomes]"""
import sys, os, glob
import numpy as np, cv2
P = sys.argv[1]; S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "quadrinhos"); os.makedirs(S, exist_ok=True)
# recorte pedido pela pagina: largura/altura de cada quadro
import re, json
_g = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "quadrinho.gd")).read(); _t = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textos", "quadrinhos.json")))
FORMA = {}
for pg, m_ in re.findall(r'"([A-Z]\d?)": (\[\[.*?\]\]),', _g):
    for qd, r_ in zip(_t[pg], json.loads(m_)): FORMA[qd["q"]] = (r_[2], r_[3])
def nuvem(w, h, f, o=5, s=0):
    r = np.random.default_rng(s); a = np.zeros((h, w), np.float32); g = 1.
    for _ in range(o): a += g * cv2.resize(r.random((max(2, f * h // max(w, h) + 1), f + 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); g *= .55; f *= 2
    return (a - a.min()) / (a.max() - a.min())
def dg(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
for arq in sorted(glob.glob(P + "/*.png")):
    n = os.path.basename(arq)[:-4]
    if n not in FORMA or (len(sys.argv) > 2 and n not in sys.argv[2:]): continue
    im = cv2.imread(arq); h, w = im.shape[:2]; r = FORMA[n][0] * 16 / (FORMA[n][1] * 9)
    if w / h > r: k = int(h * r); im = im[:, (w - k) // 2:(w + k) // 2]
    else: k = int(w / r); im = im[(h - k) // 2:(h + k) // 2]
    W = int(1500 * FORMA[n][0] / .57); H = int(W / r); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); sd = sum(map(ord, n))
    # pincelada: anda um pouco com a cor pra perder o jeito de foto
    b = im.copy()
    for _ in range(5): b = cv2.bilateralFilter(b, 9, 34, 9)
    b = cv2.edgePreservingFilter(b, flags=1, sigma_s=28, sigma_r=.32); jx, jy = (nuvem(W, H, 90, 3, sd) - .5) * 7, (nuvem(W, H, 90, 3, sd + 1) - .5) * 7; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); b = cv2.remap(b, xx + jx, yy + jy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
    L = b @ np.array([.11, .59, .30], np.float32); lo, hi = np.percentile(L, [3, 98.5]); L = np.clip((L - lo) / max(hi - lo, .05), 0, 1) ** .82
    # aguada em quatro tons, com beirada de tinta que secou
    agua = nuvem(W, H, 7, 6, sd + 2); grao = nuvem(W, H, 260, 2, sd + 3); T = L + (agua - .5) * .13 + (grao - .5) * .05; tons = [.05, .24, .47, .72, .95]; Q = np.full((H, W), tons[0], np.float32); borda = np.zeros((H, W), np.float32)
    for lim, a, c in zip((.13, .31, .53, .77), tons, tons[1:]): Q += (c - a) * dg(T, lim - .022, lim + .022); borda += np.exp(-((T - lim - .012) / .014) ** 2)
    Q = Q * .74 + L * .26 - .055 * np.clip(borda, 0, 1) * (Q > .12)
    # traço de nanquim (diferenca de gaussianas)
    g = cv2.GaussianBlur(L, (0, 0), 1.1); D = g - .985 * cv2.GaussianBlur(L, (0, 0), 2.6); tr = 1 - dg(-D, .010, .034); g2 = cv2.GaussianBlur(L, (0, 0), 2.2) - .99 * cv2.GaussianBlur(L, (0, 0), 5.5); tr = np.minimum(tr, 1 - .7 * dg(-g2, .030, .07)); Q *= .08 + .92 * tr
    # respingo de tinta e riscado de pincel seco no escuro
    rr = np.random.default_rng(sd); resp = np.zeros((H, W), np.uint8)
    for _ in range(60): x, y = rr.integers(0, W), rr.integers(0, H); cv2.circle(resp, (int(x), int(y)), int(1 + rr.exponential(1.3)), 255, -1, cv2.LINE_AA)
    Q *= 1 - .55 * resp.astype(np.float32) / 255
    papel = np.array([.70, .815, .875], np.float32) * (.93 + .09 * nuvem(W, H, 14, 5, sd + 5) + .05 * (nuvem(W, H, 500, 1, sd + 6) - .5))[..., None]; tinta = np.array([.075, .062, .055], np.float32); C = tinta + (papel - tinta) * np.clip(Q, 0, 1)[..., None]
    frio = np.array([1.13, 1.0, .88], np.float32); C *= 1 + (frio - 1) * (dg(1 - Q, .3, .8) * .8)[..., None]
    # so o vermelho de verdade ganha cor, como guache por cima
    m = b.max(2) + .001; v = dg((b[..., 2] - np.maximum(b[..., 1], b[..., 0])) / m, .5, .78) * dg(m, .10, .25); v = cv2.GaussianBlur(v, (0, 0), 1.5); verm = np.array([.085, .075, .62], np.float32) * (.45 + .9 * Q)[..., None]; C = C * (1 - v[..., None] * .9) + verm * v[..., None] * .9
    cv2.imwrite(f"{S}/{n}.jpg", (np.clip(C, 0, 1) * 255).astype(np.uint8), [1, 91]); print(n, W, H)
