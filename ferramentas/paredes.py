"""python paredes.py <pasta com as fontes CC0>: acabamentos de parede e teto. Poly Haven e ambientCG (CC0); o forro de placa e' desenhado aqui"""
import sys, glob, os, numpy as np, cv2
F = sys.argv[1]; A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "texturas"); r = np.random.default_rng(94)
def ler(p): g = glob.glob(f"{F}/*/{p}"); assert g, p; i = cv2.imread(g[0]).astype(np.float32) / 255; return np.vstack([i, i]) if i.shape[1] == 2 * i.shape[0] else i   # as deitadas viram quadrado sem esticar
def grava(n, c, nor, ro, t=2048):
    for s, i in (("", c), ("_n", nor), ("_r", ro)): cv2.imwrite(f"{A}/{n}{s}.jpg", (np.clip(cv2.resize(i, (t, t), interpolation=cv2.INTER_AREA), 0, 1) * 255).astype(np.uint8), [1, 92])
def neutra(c, alvo=.73, sat=.25, contraste=1.):   # vira quase cinza: a cor quem da' e' a tinta da fase
    g = c.mean(-1, keepdims=True); med = np.median(c.reshape(-1, 3), 0); q = c / med; gq = q.mean(-1, keepdims=True); q = gq + (q - gq) * sat; return np.clip(np.power(q, contraste) * alvo, 0, 1)
PH = lambda n: (ler(f"{n}/2k/{n}_diff_2k.jpg"), ler(f"{n}/2k/{n}_nor_gl_2k.jpg"), ler(f"{n}/2k/{n}_rough_2k.jpg"), ler(f"{n}/2k/{n}_ao_2k.jpg"))
AC = lambda n: (ler(f"{n}/2K-JPG/{n}_2K-JPG_Color.jpg"), ler(f"{n}/2K-JPG/{n}_2K-JPG_NormalGL.jpg"), ler(f"{n}/2K-JPG/{n}_2K-JPG_Roughness.jpg"))
c, n, o, ao = PH("white_plaster_02"); grava("massa", neutra(c, .74, .35, 1.25), n, o)
def suave(n, k): v = n * 2 - 1; v[..., 1:] *= k; v[..., 0] = np.sqrt(np.clip(1 - v[..., 1] ** 2 - v[..., 2] ** 2, .05, 1)); return v * .5 + .5   # bgr: o z mora no azul
c2, n2, o2 = AC("PaintedPlaster017"); grava("reboco", neutra(c, .72, .35, 1.2) * neutra(c2, .70, .3, 1.6), suave(n2, .55), np.clip(o2 * .9, 0, 1))   # massa corrida velha, trincada
c, n, o = AC("PaintedPlaster017"); grava("trinca", neutra(c, .74, .3, 1.05) * (.62 + .38 * neutra(cv2.resize(PH("white_plaster_02")[0], (2048, 2048)), 1., .4, 1.4)), n, o)
c, n, o = AC("PaintedPlaster015"); grava("lasca", neutra(c, .74, .9, 1.1), n, o)
c, n, o, ao = PH("white_plaster_rough_01"); grava("mofo", neutra(c, .66, .5, 1.05), n, o)
c, n, o, ao = PH("concrete_slab_wall_02"); grava("laje", neutra(c, .52, .5, 1.1) * (.5 + .5 * ao), n, o)
c, n, o, ao = PH("dark_paneled_wood"); grava("lambri", np.clip(c * 1.35 * (.45 + .55 * ao), 0, 1), n, np.clip(o, 0, 1))
# forro de placa mineral de 62,5 cm: 8 x 8 placas em 5 m, perfil de aluminio, furinho de minhoca, mancha de goteira
N = 2048; K = 8; P = N // K; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
def ru(p, a=1.):
    q = max(2, int(N / p)); z = np.pad(r.random((q, q)).astype(np.float32), 3, mode="wrap"); s = cv2.resize(z, None, fx=N / q, fy=N / q, interpolation=cv2.INTER_CUBIC); k = int(3 * N / q); return s[k:k + N, k:k + N] * a
alt = np.zeros((N, N), np.float32) + .8; cor = np.full((N, N, 3), .74, np.float32) * (.96 + .06 * ru(300))[..., None]
furo = np.zeros((N, N), np.float32)
for _ in range(30000):   # fissura curtinha, cada uma prum lado
    x, y = r.integers(0, N, 2); a = r.normal(0, .5); L = r.uniform(1, 6); p = (int(x + L * np.cos(a)), int(y + L * np.sin(a))); cv2.line(furo, (int(x), int(y)), p, float(r.uniform(.5, 1)), 1, cv2.LINE_AA)
for _ in range(26000): cv2.circle(furo, tuple(int(v) for v in r.integers(0, N, 2)), 1, float(r.uniform(.2, .7)), -1, cv2.LINE_AA)
alt -= furo * .35; cor *= (1 - .55 * furo)[..., None]
RA, RB, RC = ru(90), ru(24), ru(60)
GOT = {(1, 1), (2, 1), (6, 2), (4, 5), (0, 6), (5, 7), (3, 3)}
for i in range(K):
    for j in range(K):
        s = np.s_[j * P:(j + 1) * P, i * P:(i + 1) * P]; cor[s] *= r.uniform(.88, 1.03) * np.array([r.uniform(.93, .97), .985, 1], np.float32); bx, by = (xx[s] - i * P) / P - .5, (yy[s] - j * P) / P - .5
        if (i, j) in GOT:   # goteira: borda escura, miolo desbotado
            cx, cy, R = r.uniform(-.25, .25), r.uniform(-.25, .25), r.uniform(.2, .42); d = np.hypot(bx - cx, by - cy) / R + (RA[s] - .5) * .9 + (RB[s] - .5) * .3; f_ = r.uniform(.45, 1); m = np.clip((1 - d) * 5, 0, 1) * f_; borda = f_ * (np.exp(-((d - .93) / .09) ** 2) * RC[s] * 1.3 + .4 * np.exp(-((d - .6) / .12) ** 2) * RC[s])
            cor[s] = cor[s] * (1 - (m * .30)[..., None]) + np.array([.30, .47, .60], np.float32) * (m * .30)[..., None]; cor[s] *= (1 - .34 * np.clip(borda, 0, 1))[..., None] * np.array([.80, .92, 1.], np.float32) ** (np.clip(borda, 0, 1)[..., None])
u, v = np.minimum(xx % P, P - xx % P), np.minimum(yy % P, P - yy % P); d = np.minimum(u, v); perfil = np.clip((5.5 - d) / 1.5, 0, 1); rebaixo = np.exp(-((d - 7.5) / 2.) ** 2)
cor = cor * (1 - .72 * rebaixo[..., None]); cor = cor * (1 - perfil[..., None]) + np.array([.60, .62, .63], np.float32) * (.85 + .25 * ru(60))[..., None] * perfil[..., None]; alt = alt * (1 - perfil) + 1. * perfil - .5 * rebaixo
g = cv2.GaussianBlur(alt, (0, 0), 1.); gx, gy = cv2.Sobel(np.pad(g, 2, mode="wrap"), cv2.CV_32F, 1, 0)[2:-2, 2:-2], cv2.Sobel(np.pad(g, 2, mode="wrap"), cv2.CV_32F, 0, 1)[2:-2, 2:-2]; nn = np.stack([np.ones_like(gx), gy * 1.1, -gx * 1.1], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
grava("forro_placa", cor * np.array([.95, .985, 1.], np.float32), nn * .5 + .5, np.dstack([np.where(perfil > .5, .55, .92)] * 3))
# pastilha de vidro 2 x 2 cm, 64 x 64 em 1,44 m: tom mudando de peca em peca, sem nuvem preta (de longe virava camuflagem)
N = 2048; K = 64; P = N // K; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); ix, iy = (xx // P).astype(int), (yy // P).astype(int); u, v = xx % P, yy % P
tom = r.normal(1, .055, (K, K)).astype(np.float32); tom *= np.where(r.random((K, K)) < .06, r.uniform(.72, .85, (K, K)), 1); falta = r.random((K, K)) < .012; tom = tom * (1 + (cv2.resize(r.random((8, 8)).astype(np.float32), (K, K), interpolation=cv2.INTER_CUBIC) - .5) * .10)
d = np.minimum(np.minimum(u, P - 1 - u), np.minimum(v, P - 1 - v)); peca = np.clip((d - 1.6) / 1.6, 0, 1); peca = np.where(falta[iy, ix], 0, peca); lustro = 1 + .05 * (1 - v / P) - .04 * (u / P)
suj = np.clip(ru(260) * .6 + ru(70) * .4 - .52, 0, 1) * 1.1; cor = (.70 * tom[iy, ix] * lustro * (1 - .22 * suj))[..., None] * np.array([1., 1., .99], np.float32); rej = (.30 * (.85 + .3 * ru(40)))[..., None] * np.array([.86, .95, 1.], np.float32); cor = rej * (1 - peca[..., None]) + cor * peca[..., None]
inc = r.normal(0, .035, (2, K, K)).astype(np.float32); g = cv2.GaussianBlur(peca, (0, 0), 1.1); gx, gy = cv2.Sobel(np.pad(g, 2, mode="wrap"), cv2.CV_32F, 1, 0)[2:-2, 2:-2], cv2.Sobel(np.pad(g, 2, mode="wrap"), cv2.CV_32F, 0, 1)[2:-2, 2:-2]
nn = np.stack([np.ones_like(gx), gy * .55 + inc[0][iy, ix], -gx * .55 + inc[1][iy, ix]], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); grava("pastilha", cor, nn * .5 + .5, np.dstack([.95 - .55 * peca * (1 - .5 * suj)] * 3))
print("paredes ok")
