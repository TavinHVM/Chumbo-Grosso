"""Gera as texturas do jogo. Uso: python gerar_texturas.py <pasta das texturas do Downtown City MegaKit>"""
import sys, os
import numpy as np, cv2
from scipy.spatial import cKDTree

FONTE = sys.argv[1]
SAIDA = os.path.join(os.path.dirname(__file__), "..", "assets", "texturas")
N = 1024
rng = np.random.default_rng(7)

def ler(nome, n=N):
    return cv2.resize(cv2.imread(f"{FONTE}/{nome}.png"), (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

def salvar(nome, img):
    cv2.imwrite(f"{SAIDA}/{nome}.jpg", (np.clip(img, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])

def ruido(freq, oitavas=4):
    """ruido suave que repete nas bordas"""
    out = np.zeros((N, N), np.float32); amp = 1.0; tot = 0
    for _ in range(oitavas):
        g = rng.random((freq, freq)).astype(np.float32)
        g = np.pad(g, 2, mode="wrap")
        k = N // freq
        big = cv2.resize(g, ((freq + 4) * k,) * 2, interpolation=cv2.INTER_CUBIC)
        out += amp * big[2 * k:2 * k + N, 2 * k:2 * k + N]; tot += amp
        amp *= .5; freq *= 2
    return out / tot

def normal(altura, forca):
    dx = (np.roll(altura, -1, 1) - np.roll(altura, 1, 1)) * forca
    dy = (np.roll(altura, -1, 0) - np.roll(altura, 1, 0)) * forca
    n = np.dstack([np.ones_like(dx), dy, -dx])          # BGR = z, y, x
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * .5 + .5

def cor(h):
    return np.array([int(h[i:i + 2], 16) for i in (4, 2, 0)], np.float32) / 255

manchas, fino = ruido(4, 5), ruido(64, 3)
escorrido = ler("T_Noise_Drips")[..., 0]

# piso de caquinho: cacos de ceramica vermelha com um ou outro amarelo e preto
pts = rng.random((420, 2))
rep = np.concatenate([pts + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)])
yy, xx = np.mgrid[0:N, 0:N] / N
d, idx = cKDTree(rep).query(np.dstack([xx, yy]).reshape(-1, 2), k=2)
idc = (idx[:, 0] % len(pts)).reshape(N, N)
borda = (d[:, 1] - d[:, 0]).reshape(N, N).astype(np.float32)
paleta = np.stack([cor(c) for c in ["7e2a1c", "8c3322", "6d2318", "93402a", "a87a2e", "1d1a1a"]])
escolha = rng.choice(6, len(pts), p=[.3, .26, .2, .12, .07, .05])
tom = (.85 + .3 * rng.random(len(pts))).astype(np.float32)
caco = paleta[escolha][idc] * tom[idc][..., None]
rejunte = np.clip((borda - .004) / .004, 0, 1)
piso = caco * rejunte[..., None] + cor("4a4238") * (1 - rejunte[..., None])
piso *= (.55 + .6 * manchas + .15 * (fino - .5))[..., None]
salvar("caquinho", piso); salvar("caquinho_n", normal(rejunte + .15 * fino, 1.6))

# azulejo branco com florzinha azul, 8 por lado
c = N // 8
u, v = np.meshgrid((np.arange(N) % c) / c - .5, (np.arange(N) % c) / c - .5)
r, a = np.hypot(u, v), np.arctan2(v, u)
flor = (np.abs(r - .2 - .07 * np.cos(4 * a)) < .018) | (r < .05)
canto = np.abs(np.hypot(np.abs(u) - .5, np.abs(v) - .5) - .2) < .02
az = np.where((flor | canto)[..., None], cor("3a5d86"), cor("c9c8ba")).astype(np.float32)
az = cv2.GaussianBlur(az, (3, 3), 0)
junta = np.clip((.5 - np.maximum(np.abs(u), np.abs(v)) - .012) / .012, 0, 1).astype(np.float32)
az *= (.9 + .16 * rng.random((8, 8)).astype(np.float32)).repeat(c, 0).repeat(c, 1)[..., None]
az = az * junta[..., None] + cor("55503f") * (1 - junta[..., None])
suja = np.clip(1.15 - .55 * escorrido * manchas * 1.6, .45, 1)
az = az * suja[..., None] * np.array([.86, .95, 1.0], np.float32)
salvar("azulejo", az); salvar("azulejo_n", normal(junta + .02 * manchas, 2.0))

# reboco verde agua descascando, com tijolo aparecendo
conc, tij = ler("T_Concrete_BaseColor"), ler("T_RedBrick_BaseColor")
tinta = cor("5f7f74") * (conc.mean(2, keepdims=True) * 1.9)
tinta = tinta * (1.12 - .45 * escorrido[..., None])
buraco = np.clip((ruido(4, 6) - .66) * 28, 0, 1)
falha = np.clip((ruido(8, 5) - .64) * 16, 0, 1)
velho = conc * np.array([.62, .72, .74], np.float32)      # reboco cru, encardido
rb = tinta * (1 - falha[..., None]) + velho * falha[..., None]
rb = rb * (1 - buraco[..., None]) + tij * .8 * buraco[..., None]
nb = cv2.resize(cv2.imread(f"{FONTE}/T_RedBrick_Normal.png"), (N, N)).astype(np.float32) / 255
nr = normal((1 - falha) * .3 + (1 - buraco) + .1 * fino, 1.8)
salvar("reboco", rb); salvar("reboco_n", nr * (1 - buraco[..., None]) + nb * buraco[..., None])

# madeira em tabuas
t = 6; h = N // t + 1
faixa = np.minimum(np.arange(N) // h, t - 1)
desl = rng.integers(0, N, t)
veio = cv2.GaussianBlur(rng.random((N, N)).astype(np.float32), (0, 0), sigmaX=60, sigmaY=1.2, borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT)
veio = (veio - veio.min()) / (veio.max() - veio.min())
veio = np.stack([np.roll(veio[y], desl[faixa[y]]) for y in range(N)])
tomt = (.8 + .4 * rng.random(t).astype(np.float32))[faixa][:, None]
fr = np.clip((np.minimum(np.arange(N) % h, h - np.arange(N) % h) - 2) / 3, 0, 1).astype(np.float32)[:, None]
mad = (cor("3a2113") + (cor("7a4a28") - cor("3a2113")) * veio[..., None]) * (tomt * (.25 + .75 * fr) * (.7 + .5 * manchas))[..., None]
salvar("madeira", mad); salvar("madeira_n", normal(np.repeat(fr, N, 1) + .35 * veio, 1.2))

salvar("concreto", conc); salvar("asfalto", ler("T_Concrete_Asphalt_BaseColor")); salvar("tijolo", tij)
for a, b in (("tijolo_n", "T_RedBrick_Normal"), ("concreto_n", "T_Concrete_Normal")):
    salvar(a, ler(b))
salvar("asfalto_n", normal(ruido(8, 6) * 1.1 + fino * .5, 5.0))
salvar("grao", np.dstack([ruido(128, 3)] * 3) * .7 + np.dstack([manchas] * 3) * .3)

# mapas de aspereza (branco = fosco, preto = espelhado)
def aspereza(nome, r): salvar(nome + "_r", np.dstack([r] * 3))
aspereza("caquinho", .92 - rejunte * (.62 - .35 * manchas))
aspereza("azulejo", .95 - junta * (.78 * np.clip(suja * 1.15 - .15, 0, 1)))
aspereza("reboco", .82 + .16 * falha + .1 * (fino - .5))
aspereza("madeira", .42 + .3 * veio + .35 * (1 - fr))
aspereza("tijolo", .78 + .2 * fino); aspereza("concreto", .6 + .35 * manchas)
aspereza("asfalto", .55 + .4 * fino)
salvar("pocas", np.dstack([np.clip((ruido(4, 5) - .42) * 5, 0, 1)] * 3))   # onde junta agua

# recartilha do cabo da pistola e trama de tecido
gx, gy = np.meshgrid(np.arange(N), np.arange(N))
salvar("recartilha_n", normal((np.abs(((gx + gy) % 64) / 32 - 1) + np.abs(((gx - gy) % 64) / 32 - 1)).astype(np.float32), 5))
trama = np.where(((gx // 8 + gy // 8) % 2) == 0, np.sin(gx / 8 * np.pi) ** 2, np.sin(gy / 8 * np.pi) ** 2).astype(np.float32)
salvar("tecido_n", normal(trama * .7 + ruido(64, 4) * .8, 1.4))

# ceu noturno em HDR: alimenta a luz ambiente e os reflexos (luz baseada em imagem)
H, W = 512, 1024
el = (0.5 - (np.arange(H) + .5) / H) * np.pi
az_ = (np.arange(W) + .5) / W * 2 * np.pi
EL, AZ = np.meshgrid(el, az_, indexing="ij")
ceu = np.zeros((H, W, 3), np.float32)
nuv = np.tile(cv2.resize(ruido(4, 6), (W // 2, H)), (1, 2))
ceu += np.exp(-np.abs(EL) * 3.2)[..., None] * np.array([.055, .07, .13], np.float32)       # clarao da cidade no horizonte (BGR)
ceu += (np.clip(nuv - .35, 0, 1) * np.clip(np.sin(EL) + .15, 0, 1))[..., None] * np.array([.17, .10, .075], np.float32)
ceu += np.array([.030, .018, .012], np.float32)
r2 = np.random.default_rng(3)
for _ in range(70):                                                                       # postes e janelas ao longe
    a0, e0, t0 = r2.random() * 2 * np.pi, r2.random() * .22 + .01, .006 + .012 * r2.random()
    c0 = [np.array([.25, .55, 1.0]), np.array([.5, .8, 1.0]), np.array([.9, .8, .7]), np.array([.25, .12, 1.0])][r2.integers(0, 4)]
    da = np.angle(np.exp(1j * (AZ - a0)))
    ceu += (np.exp(-(da ** 2 + (EL - e0) ** 2) / t0 ** 2) * (2 + 9 * r2.random()))[..., None] * c0.astype(np.float32)
ceu[EL < -.02] *= .25
cv2.imwrite(f"{SAIDA}/noite.hdr", ceu.astype(np.float32))

# sprites
def sprite(nome, alfa, rgb=(1, 1, 1)):
    n = alfa.shape[0]; im = np.zeros((n, n, 4), np.float32); im[..., :3] = rgb; im[..., 3] = np.clip(alfa, 0, 1)
    cv2.imwrite(f"{SAIDA}/{nome}.png", (im * 255).astype(np.uint8))
m = 256
yy, xx = (np.mgrid[0:m, 0:m] - m / 2 + .5) / (m / 2); r = np.hypot(xx, yy); a = np.arctan2(yy, xx)
nz = cv2.resize(ruido(8, 5), (m, m)); n2 = cv2.resize(ruido(16, 4), (m, m))
sprite("fumaca", np.clip(1 - r, 0, 1) ** 1.2 * np.clip(nz * 2.4 - .5, 0, 1))
# clarao: labareda irregular, com lingua de fogo de tamanho diferente pra cada lado
linguas = sum(g * np.exp(-(np.angle(np.exp(1j * (a - c))) / l) ** 2) for c, l, g in ((.3, .22, .62), (1.5, .13, .35), (2.4, .2, .5), (3.5, .12, .7), (4.4, .25, .4), (5.5, .15, .55)))
sprite("clarao", np.clip((.22 + linguas) * (.7 + .6 * nz) - r, 0, 1) ** .7 * 1.7 * (.6 + .7 * n2) + np.clip(.26 - r, 0, 1) * 4)
sprite("furo", np.clip((.34 + .12 * n2 - r) * 14, 0, 1) + .55 * np.clip((.55 + .5 * n2 - r) * 3, 0, 1) * (n2 > .45), (.05, .05, .05))
gotas = np.zeros((m, m), np.float32)
for _ in range(46):
    ang, dist = rng.random() * 6.283, rng.random() ** .6 * 100
    cv2.circle(gotas, (int(m / 2 + np.cos(ang) * dist), int(m / 2 + np.sin(ang) * dist)), int(3 + 15 * (1 - dist / 105) * rng.random() + 2), 1, -1, cv2.LINE_AA)
cv2.circle(gotas, (m // 2, m // 2), 34, 1, -1, cv2.LINE_AA)
sprite("sangue", np.clip(cv2.GaussianBlur(gotas, (0, 0), 2) * 1.6 - .2, 0, 1), (.03, .02, .22))
sprite("brilho", np.clip(1 - r, 0, 1) ** 2.2)

# mapas alfa: alambrado, samambaia e cartaz rasgado
def alfa(nome, bgr, a): cv2.imwrite(f"{SAIDA}/{nome}.png", (np.clip(np.dstack([bgr, a]), 0, 1) * 255).astype(np.uint8))
n = 512
gx, gy = np.meshgrid(np.arange(n), np.arange(n)); k = 128
d1 = np.abs(((gx + gy) % k) - k / 2); d2 = np.abs(((gx - gy) % k) - k / 2)
fio = np.maximum(np.clip(6.5 - d1, 0, 1), np.clip(6.5 - d2, 0, 1))
sombra = .45 + .5 * np.clip(1 - np.minimum(d1, d2) / 6, 0, 1)
fer = cv2.resize(ruido(16, 4), (n, n))
alfa("alambrado", (np.array([.55, .58, .6]) * (1 - np.clip(fer * 3 - 1.4, 0, 1))[..., None] + np.array([.12, .22, .4]) * np.clip(fer * 3 - 1.4, 0, 1)[..., None]) * sombra[..., None], fio)
f = np.zeros((n, n, 4), np.float32)
for i in range(46):
    y = int(18 + i * 10.4); larg = 92 * np.sin(np.pi * min(1, (i + 3) / 49)) ** .7
    for s_ in (-1, 1):
        pts = np.array([[256, y], [256 + s_ * larg * .5, y + 2], [256 + s_ * larg, y + 22], [256 + s_ * larg * .5, y + 17], [256, y + 9]], np.int32)
        g = .32 + .3 * r2.random()
        cv2.fillPoly(f, [pts], (.10 * g, .62 * g, .30 * g, 1), cv2.LINE_AA)
cv2.line(f, (256, 4), (256, 505), (.06, .2, .16, 1), 5, cv2.LINE_AA)
alfa("samambaia", f[..., :3], f[..., 3])
