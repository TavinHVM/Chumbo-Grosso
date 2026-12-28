"""Texturas do Hotel Beira-Mar: papel de parede de coqueiro, carpete, azulejo da sereia, mosaico da baleia e o quadro de jangada.
Uso: python3 hot_texturas.py  (tudo desenhado aqui)"""
import os
A = os.path.dirname(os.path.abspath(__file__)); exec(open(A + "/gerar_texturas_2.py").read().split("\n# ")[0].split("def risco")[0]); T = A + "/../assets/cenario/tex"
import math
def liga(P, n=14, fecha=True):
    P = np.array(P, float); m = len(P); o = []
    for i in range(m if fecha else m - 1):
        a, b, c, d = (P[(i + k) % m] if fecha else P[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not fecha: o.append(P[-1])
    return np.array(o)
def cheio(M, P, v=1., borda=0): cv2.fillPoly(M, [np.round(np.array(P) * 16).astype(np.int32)], v, cv2.LINE_AA, 4)
def traco(M, P, v, e, fecha=False): cv2.polylines(M, [np.round(np.array(P) * 16).astype(np.int32)], fecha, v, e, cv2.LINE_AA, 4)
def coqueiro(M, x, y, s, v=1., vira=1):
    tr = liga([(x, y), (x + vira * 6 * s, y - 40 * s), (x + vira * 22 * s, y - 84 * s)], 10, False)
    for i, p in enumerate(tr): cv2.circle(M, tuple(int(q) for q in p), max(1, int((4.6 - 2.4 * i / len(tr)) * s)), v, -1, cv2.LINE_AA)
    c = tr[-1]
    for a in (-168, -140, -105, -70, -38, -8, 18, 160):
        r = math.radians(a); L = (44 + 8 * math.sin(a)) * s; e = c + np.array([math.cos(r) * L, math.sin(r) * L * .62 + 20 * s * abs(math.cos(r))]); m = (c + e) / 2 + np.array([0, -17 * s]); esp = liga([c, m, e], 9, False)
        for i, p in enumerate(esp[1:], 1):
            for l in (-1, 1): f = 15 * s * math.sin(math.pi * min(i / len(esp), .98)) + 3 * s; q = p + np.array([.35 * f * math.copysign(1, math.cos(r)), f * (.95 if l > 0 else -.35)]); cv2.line(M, tuple(int(k) for k in p), tuple(int(k) for k in q), v, max(1, int(2.0 * s)), cv2.LINE_AA)
    for d in ((-4, 4), (4, 5), (0, 8)): cv2.circle(M, (int(c[0] + d[0] * s), int(c[1] + d[1] * s)), int(3.4 * s), v, -1, cv2.LINE_AA)
def emenda(f):
    """desenha com sobra e dobra as beiradas, pra repetir sem costura"""
    M = np.zeros((N * 3, N * 3), np.float32); f(M); return np.max([M[a * N:(a + 1) * N, b * N:(b + 1) * N] for a in range(3) for b in range(3)], 0)
# ---- papel de parede: coqueiro, onda e gaivota, desbotado e com mofo
def des(M):
    for i, (x, y) in enumerate(((190, 400), (700, 330), (420, 900), (930, 850))): coqueiro(M, N + x, N + y, (2.7, 2.2, 2.3, 2.6)[i], 1., 1 if i % 2 else -1); [traco(M, [(N + x - 150 + k * 5, N + y + 18 + j * 20 + 7 * math.sin(k * .42 + j)) for k in range(61)], .75 - j * .14, 5) for j in range(3)]
    for x, y in ((450, 180), (560, 100), (150, 640), (250, 740), (690, 560)): traco(M, liga([(N + x - 34, N + y - 10), (N + x - 15, N + y - 20), (N + x, N + y), (N + x + 15, N + y - 20), (N + x + 34, N + y - 10)], 5, False), .7, 5)
D = emenda(des); lis = dg(np.abs((xx * 8) % 1 - .5), .43, .47) * .3
cor = np.ones((N, N, 3), np.float32) * .86; cor = mis(cor, cor * h("d8cfb4"), lis); cor = mis(cor, np.ones_like(cor) * h("66705f"), D * .74 * (.72 + .4 * med))
mofo = dg(big * .6 + med * .4, .5, .85); cor = mis(cor, cor * h("8f8364"), mofo * .6); esc = dg(med * .5 + fino * .5, .63, .72) * dg(big, .5, .8); cor = mis(cor, cor * h("4a4a40"), esc * .5); emp = 1 - dg(np.minimum((xx * 2) % 1, 1 - (xx * 2) % 1), .0, .0035); cor *= (1 - .35 * emp)[..., None]; cor *= (.93 + .1 * po)[..., None]
salvar("papel_coqueiro", cor * .93, big * .5 + fino * .06 + D * .05 - emp * .25, 2.2, .72 + .2 * mofo - .1 * D)
# ---- carpete de concha, gasto no meio
def des(M):
    p = N / 4
    for j in range(-1, 9):
        for i in range(-1, 9):
            c = (N * .5 + (i + .5 * (j % 2)) * p, N * .5 + j * p * .5)
            for r_ in (p * .5, p * .39, p * .28, p * .16): cv2.ellipse(M, tuple(int(q) for q in c), (int(r_), int(r_)), 0, 180, 360, 1. if r_ > p * .45 else .72, 9 if r_ > p * .45 else 5, cv2.LINE_AA)
D = emenda(lambda M: des(M)); fibra = ruido(256, 2) * .5 + np.roll(ruido(512, 1), 7, 0) * .5; cor = np.ones((N, N, 3), np.float32) * h("a8a29c"); cor = mis(cor, np.ones_like(cor) * h("e8cfa0"), D * .62); gasto = dg(big * .5 + med * .5, .5, .72); cor = mis(cor, np.ones_like(cor) * h("8c857a"), gasto * .55); cor *= (.62 + .62 * fibra)[..., None]; man = dg(np.roll(big, 300, 1), .62, .7); cor *= (1 - .13 * man)[..., None]
salvar("carpete", cor, fibra * .8 + D * .25, 3.0, np.clip(.95 - .1 * D, 0, 1))
# ---- azulejos pintados: junta, esmalte, caco faltando
def azulejar(I, lado, falta=(), seed=3, junta=(.28, .28, .26), sujo=.5):
    H, W = I.shape[:2]; r = np.random.default_rng(seed); Y, X = np.mgrid[0:H, 0:W]; i, j = X // lado, Y // lado; tom = r.normal(1, .055, (H // lado + 2, W // lado + 2))[j, i]; I = I * tom[..., None]
    b = np.minimum.reduce([X % lado, lado - 1 - X % lado, Y % lado, lado - 1 - Y % lado]); I = mis(I, np.ones_like(I) * junta, (b < max(1, lado * .035)).astype(np.float32))
    for a, c in falta: q = (i == a) & (j == c); I[q] = np.array([.30, .36, .41]) * (.8 + .35 * r.random(q.sum()))[:, None]
    for _ in range(len(falta) * 2 + 6):
        a, c = r.integers(0, W // lado), r.integers(0, H // lado); p = liga([(a * lado + r.random() * lado, c * lado), (a * lado + lado * r.random(), c * lado + lado * .5), (a * lado + lado * r.random(), (c + 1) * lado)], 6, False); M = np.zeros((H, W), np.float32); traco(M, p, 1., 1); I = mis(I, I * .3, M)
    m = cv2.resize(big, (W, H)) * .6 + cv2.resize(med, (W, H)) * .4; I = mis(I, I * np.array([.45, .56, .6]), dg(m, .5, .78) * sujo); return I
def grava(n, I): cv2.imwrite(f"{T}/{n}.jpg", (np.clip(I, 0, 1) * 255).astype(np.uint8), [1, 91]); print(n)
# sereia em azul e branco, 3,0 x 3,4 m
W, H = 1200, 1360; I = np.ones((H, W, 3), np.float32) * h("dcdccf"); AZ, CL, ME = h("1f3f6e"), h("8fa9c4"), h("4d739c"); Z = lambda: np.zeros((H, W), np.float32)
def pinta(P, c, k=1.): global I; M = Z(); cheio(M, P); I = mis(I, np.ones_like(I) * c, M * k)
def linha(P, c, e, fecha=False): global I; M = Z(); traco(M, P, 1., e, fecha); I = mis(I, np.ones_like(I) * c, M)
for k in range(46):   # ceu riscado de pincel
    y = 170 + k * 14; linha([(120 + x * 24, y + 5 * math.sin(x * .6 + k)) for x in range(41)], CL * (.99 + .1 * (k % 3)), 2 + k % 3) if k % 2 else None
cv2_c = [(870 + 105 * math.cos(a), 330 + 105 * math.sin(a)) for a in np.linspace(0, 6.28, 40)]; pinta(cv2_c, h("e8e6d8")); linha(cv2_c, AZ, 5, True); [linha([(870 + 125 * math.cos(a), 330 + 125 * math.sin(a)), (870 + (160 + 26 * (i % 2)) * math.cos(a), 330 + (160 + 26 * (i % 2)) * math.sin(a))], ME, 7) for i, a in enumerate(np.linspace(0, 6.28, 25)[:-1])]
for k in range(9):    # mar
    y = 800 + k * 52; on = [(90 + x * 17, y + 17 * math.sin(x * .5 + k * 1.3) * (1 if x % 2 else .8)) for x in range(61)]; pinta(on + [(1110, H - 90), (90, H - 90)], [CL, ME, h("6f91b5")][k % 3], .8); linha(on, AZ, 5); linha([(x, yy_ + 13) for x, yy_ in on], h("dcdccf"), 3)
# pedra e coqueiro
pinta(liga([(150, 1250), (180, 1040), (300, 930), (470, 905), (640, 940), (740, 1040), (800, 1250)]), h("39587f")); linha(liga([(150, 1250), (180, 1040), (300, 930), (470, 905), (640, 940), (740, 1040), (800, 1250)], 14, False), AZ, 8); [linha(liga([(230 + k * 90, 1230), (260 + k * 84, 1100), (320 + k * 70, 1000)], 9, False), ME, 5) for k in range(5)]
M = Z(); coqueiro(M, 262, 960, 5.0, 1., -1); M[:, :94] = 0; I = mis(I, np.ones_like(I) * AZ, M)
# cauda, corpo, cabelo
rabo = liga([(392, 780), (400, 880), (470, 990), (620, 1050), (780, 1040), (880, 960), (930, 850), (1040, 760), (985, 880), (1080, 930), (950, 960), (880, 1080), (760, 1160), (590, 1160), (430, 1090), (330, 980), (300, 860), (308, 780)]); pinta(rabo, h("5b83ab")); M = Z(); cheio(M, rabo); S_ = Z()
for j in range(22):
    for i in range(48): cv2.ellipse(S_, (290 + i * 18 + 9 * (j % 2), 770 + j * 20), (10, 13), 0, 0, 180, 1., 3, cv2.LINE_AA)
I = mis(I, np.ones_like(I) * AZ, S_ * M); linha(rabo, AZ, 8, True)
cab = liga([(385, 372), (470, 395), (520, 500), (505, 640), (560, 760), (500, 720), (470, 840), (430, 720), (400, 600), (330, 640), (262, 760), (270, 620), (225, 540), (262, 430), (320, 378)]); pinta(cab, h("274a7a"))
tor = liga([(362, 520), (420, 545), (452, 600), (424, 660), (398, 720), (404, 792), (350, 822), (300, 790), (306, 710), (292, 640), (274, 590), (310, 540)]); pinta(tor, h("d3d6cd")); linha(tor, AZ, 5, True)
bra = [(430, 580), (520, 560), (600, 470), (640, 380), (668, 384), (632, 500), (540, 610), (446, 632)]; pinta(liga(bra), h("d3d6cd")); linha(liga(bra), AZ, 5, True); br2 = [(292, 572), (240, 670), (268, 770), (340, 800), (346, 776), (296, 742), (284, 672), (322, 606)]; pinta(liga(br2), h("d3d6cd")); linha(liga(br2), AZ, 5, True)
esp = [(655 + 46 * math.cos(a), 336 + 58 * math.sin(a)) for a in np.linspace(0, 6.28, 30)]; pinta(esp, h("b8cbdc")); linha(esp, AZ, 10, True)   # espelho de mao
ros = [(372 + 55 * math.cos(a) , 455 + 70 * math.sin(a)) for a in np.linspace(0, 6.28, 34)]; pinta(ros, h("dcddd2")); linha(ros, AZ, 4, True); pinta(liga([(318, 440), (340, 380), (400, 374), (432, 420), (420, 418), (380, 402), (340, 424)]), h("274a7a"))
for x in (356, 402): linha(liga([(x - 13, 446), (x, 438), (x + 13, 446)], 6, False), AZ, 5); linha(liga([(x - 11, 454), (x, 460), (x + 11, 453)], 6, False), AZ, 3); linha([(x - 14, 428), (x + 12, 424)], AZ, 4)
linha([(384, 450), (390, 478), (380, 482)], AZ, 3); linha(liga([(360, 498), (380, 506), (402, 494)], 6, False), AZ, 5)
for c in ((330, 640), (398, 632)): con = liga([(c[0] - 32, c[1] + 18), (c[0] - 24, c[1] - 18), (c[0], c[1] - 28), (c[0] + 24, c[1] - 18), (c[0] + 30, c[1] + 18), (c[0], c[1] + 28)]); pinta(con, ME); linha(con, AZ, 4, True); [linha([(c[0], c[1] + 26), (c[0] + d, c[1] - 18)], AZ, 3) for d in (-18, -6, 6, 18)]
for k in range(9): linha(liga([(300 + k * 22, 392 + abs(k - 4) * 6), (270 + k * 28, 520), (262 + k * 34, 660)], 9, False), CL, 2) if k not in (2, 3, 4) else None
# cercadura
for d, e, c in ((46, 10, AZ), (78, 4, ME)): linha([(d, d), (W - d, d), (W - d, H - d), (d, H - d)], c, e, True)
for t in range(24): x = 62 + t * (W - 124) / 23; [cheio(M_ := Z(), [(x, y - 13), (x + 13, y), (x, y + 13), (x - 13, y)]) or globals().__setitem__('I', mis(I, np.ones_like(I) * AZ, M_)) for y in (62, H - 62)]
grava("sereia", azulejar(I, 60, ((14, 3), (15, 3), (15, 4), (3, 19), (4, 20), (17, 14)), 3, sujo=.55) * .95)
# baleia, 12 x 3,6 m, pastilha de 10 cm
W, H = 2400, 720; I = np.ones((H, W, 3), np.float32); g = (np.mgrid[0:H, 0:W][0] / H)[..., None]; I = h("a9c0bd") * (1 - g) + h("5f8f96") * g
for k in range(7): y = 250 + k * 72; on = [(-20 + x * 24, y + 20 * math.sin(x * .38 + k * 1.7)) for x in range(104)]; pinta(on + [(W + 20, H + 20), (-20, H + 20)], [h("4f8590"), h("3f7180"), h("35606f")][k % 3], .7); linha(on, h("cfdcd2"), 7)
sol_ = [(300 + 110 * math.cos(a), 170 + 110 * math.sin(a)) for a in np.linspace(0, 6.28, 40)]; pinta(sol_, h("c98a3a")); [linha([(300 + 140 * math.cos(a), 170 + 140 * math.sin(a)), (300 + 200 * math.cos(a), 170 + 200 * math.sin(a))], h("c98a3a"), 14) for a in np.linspace(0, 6.28, 17)[:-1]]
corpo = liga([(700, 420), (760, 250), (980, 150), (1280, 130), (1560, 200), (1780, 330), (1900, 330), (1960, 200), (2110, 130), (2060, 250), (2190, 300), (2020, 370), (1930, 450), (1760, 540), (1480, 600), (1100, 610), (820, 560)]); pinta(corpo, h("27435a")); linha(corpo, h("14222f"), 10, True)
ba = liga([(706, 440), (900, 470), (1150, 480), (1380, 540), (1480, 598), (1100, 610), (820, 560)]); pinta(ba, h("c4c9b8")); [linha(liga([(770 + k * 20, 470 + k * 16), (1000, 490 + k * 18), (1300 - k * 10, 545 + k * 9)], 8, False), h("7d8c88"), 5) for k in range(6)]
linha(liga([(704, 430), (820, 478), (960, 470), (1050, 400), (1062, 372)], 12, False), h("0f1a24"), 13); linha([(1040, 366), (1088, 380)], h("0f1a24"), 11)   # o sorriso
for r_, c in ((30, "e6e4d4"), (17, "0f1a24")): pinta([(960 + r_ * math.cos(a), 340 + r_ * math.sin(a)) for a in np.linspace(0, 6.28, 24)], h(c))
pinta([(966 + 6 * math.cos(a), 332 + 6 * math.sin(a)) for a in np.linspace(0, 6.28, 12)], h("ffffff")); nad = liga([(1240, 480), (1400, 470), (1560, 560), (1600, 690), (1440, 640), (1300, 560)]); pinta(nad, h("1f374b")); linha(nad, h("14222f"), 8, True)
for a in (-1, 1): linha(liga([(1180, 132), (1180 + a * 20, 70), (1180 + a * 80, 40), (1180 + a * 120, 90)], 9, False), h("dfe8e0"), 14)
for x, y, s in ((2230, 560, 1), (420, 560, -1), (560, 640, -1)): p = liga([(x - 50 * s, y), (x, y - 26), (x + 40 * s, y), (x + 72 * s, y - 26), (x + 66 * s, y), (x + 72 * s, y + 26), (x + 40 * s, y), (x, y + 26)]); pinta(p, h("b8602c")); linha(p, h("5a2c16"), 5, True)
grava("baleia", azulejar(I, 20, tuple((a, c) for a, c in ((20, 9), (21, 9), (21, 10), (22, 10), (88, 28), (89, 28), (89, 29), (104, 4), (60, 33), (61, 33), (62, 34), (12, 30), (13, 30), (13, 31))), 9, (.55, .56, .52), .75))
# quadro de jangada, um por quarto
W, H = 640, 480; I = np.ones((H, W, 3), np.float32); g = (np.mgrid[0:H, 0:W][0] / H)[..., None]; I = np.where(g < .55, h("c98f55") * (1 - g / .55) + h("d8c08a") * (g / .55), h("4f7a7a") * (1 - (g - .55) / .45) + h("3a5a5a") * ((g - .55) / .45)).astype(np.float32); pinta(liga([(0, 480), (0, 400), (180, 385), (380, 430), (640, 440), (640, 480)]), h("b8a06c"))
for k in range(12): linha([(x * 20, 275 + k * 11 + 3 * math.sin(x + k)) for x in range(33)], h("8fb0a4"), 1)
pinta([(330, 330), (450, 330), (430, 350), (350, 350)], h("4a2f1c")); pinta(liga([(400, 326), (404, 150), (470, 240), (480, 322)]), h("e4dcc4")); linha([(400, 330), (402, 140)], h("4a2f1c"), 5); M = Z(); coqueiro(M, 110, 430, 3.0, 1., 1); I = mis(I, np.ones_like(I) * h("2c3a26"), M); grava("marinha", I * (.75 + .3 * cv2.resize(med, (W, H)))[..., None])
