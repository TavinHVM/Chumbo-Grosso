"""Pinta placas, cartazes, telas e texturas extras do bar (tudo de dezembro de 1994).
Uso: python gerar_placas.py <pasta com shrikhand.ttf yellowtail.ttf bowlby-one.ttf chango.ttf bebas.ttf maquina.ttf>"""
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = sys.argv[1]; AQUI = os.path.dirname(os.path.abspath(__file__))
S = AQUI + "/../assets/cenario/tex"; T = AQUI + "/../assets/texturas"
rng = np.random.default_rng(4)
def fonte(n, t): return ImageFont.truetype(f"{F}/{n}.ttf", t)
def h(c): return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def nuvem(w, hh, f, oit=5):
    a = np.zeros((hh, w), np.float32); s = 1.0
    for _ in range(oit): a += s * cv2.resize(rng.random((max(2, f * hh // max(w, hh) + 1), f + 1)).astype(np.float32), (w, hh), interpolation=cv2.INTER_CUBIC); s *= .55; f *= 2
    return (a - a.min()) / (a.max() - a.min())
def velho(im, sujo=.35, risco=.3, ferrugem=0.0, borda=.4):
    """desbota, suja, risca e enferruja uma pintura limpa"""
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255; H, W = a.shape[:2]
    n1, n2, n3 = nuvem(W, H, 5), nuvem(W, H, 24), nuvem(W, H, 90, 3)
    a = a * (1 - sujo * n1[..., None]) * (1 - .25 * sujo * n3[..., None])
    a = a * (1 - .15) + .15 * a.mean(2, keepdims=True)
    esc = cv2.resize(nuvem(max(8, W // 3), 8, 30, 3), (W, H)) * np.linspace(.2, 1, H)[:, None]
    a *= (1 - sujo * .7 * np.clip(esc * 1.6 - .5, 0, 1))[..., None]
    yy, xx = np.mgrid[0:H, 0:W]; d = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / (.12 * min(H, W))
    if ferrugem:
        m = np.clip((n2 * .7 + n1 * .5 + np.clip(1 - d, 0, 1) * .5 - (1.02 - ferrugem * .5)) * 9, 0, 1)
        fer = np.array([.30, .14, .06]) * (.5 + .9 * n3[..., None]); a = a * (1 - m[..., None]) + fer * m[..., None]
    a *= (1 - borda * np.clip(1 - d, 0, 1) ** 2)[..., None]
    if risco:
        r = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(r)
        for _ in range(int(60 * risco)):
            x, y = rng.integers(0, W), rng.integers(0, H); t = rng.integers(10, W // 6); g = rng.random() * 6.3
            dr.line([x, y, x + t * np.cos(g), y + t * np.sin(g)], fill=int(90 + 120 * rng.random()), width=1)
        a = a + (np.asarray(r)[..., None] / 255.) * .22 * (a.mean() < .5) - (np.asarray(r)[..., None] / 255.) * .2 * (a.mean() >= .5)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
def salvar(n, im): im.convert("RGB").save(f"{S}/{n}.jpg", quality=90)
def centro(d, xy, t, f, cor, contorno=0, cc=None, esp=0):
    d.text(xy, t, font=f, fill=cor, anchor="mm", stroke_width=contorno, stroke_fill=cc, spacing=esp, align="center")

def tamandua(d, x, y, s, cor, olho):
    """o bicho da cerveja: focinho comprido, corcova, rabo de vassoura e um copo na pata"""
    p = [(-2.05, .32), (-1.5, .02), (-1.1, -.18), (-.75, -.42), (-.35, -.62), (.15, -.68), (.6, -.52), (.95, -.28), (1.4, -.55), (1.95, -.8), (2.35, -.62), (2.45, -.15), (2.2, .35), (1.7, .62), (1.2, .55), (1.0, .35), (.95, .75), (1.02, 1.08), (.62, 1.08), (.55, .6), (.1, .52), (-.12, .62), (-.05, 1.08), (-.45, 1.08), (-.55, .45), (-.95, .28), (-1.4, .34), (-2.0, .46)]
    # curva suave por cima dos pontos
    P = np.array(p); q = []
    for i in range(len(P)):
        a, b, c, e = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
        for t in np.linspace(0, 1, 8, endpoint=False): q.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (-a + 3 * b - 3 * c + e) * t ** 3))
    d.polygon([(x + s * a, y + s * b) for a, b in q], fill=cor)
    d.polygon([(x + s * a, y + s * b) for a, b in [(-.7, -.1), (-.2, .1), (.5, -.35), (.62, -.45), (-.1, -.12), (-.62, -.3)]], fill=olho)
    d.ellipse([x - s * 1.03, y - s * .13, x - s * .93, y - s * .03], fill=olho)
    return [(a, b) for a, b in q]

# rotulo da cerveja Tamandua: luminoso redondo
n = 1024; im = Image.new("RGB", (n, n), h("e8b93a")); d = ImageDraw.Draw(im)
for i in range(36):
    if i % 2: d.pieslice([-200, -200, n + 200, n + 200], i * 10, i * 10 + 10, fill=h("f2cf63"))
d.ellipse([28, 28, n - 28, n - 28], outline=h("7d1410"), width=46); d.ellipse([92, 92, n - 92, n - 92], outline=h("7d1410"), width=8)
tamandua(d, 520, 400, 150, h("2a120c"), h("f7e7b0"))
centro(d, (n / 2, 660), "Tamanduá", fonte("shrikhand", 170), h("a3160f"), 10, h("fff1c4"))
centro(d, (n / 2, 790), "ESTUPIDAMENTE GELADA", fonte("bebas", 62), h("4a120c"))
salvar("tamandua", velho(im, .22, .1, .05, .1))

# chapa do letreiro: raios de sol desbotados
W, H = 2048, 720; im = Image.new("RGB", (W, H), h("6e130f")); d = ImageDraw.Draw(im)
for i in range(60):
    a0 = np.pi + i * np.pi / 60; a1 = a0 + np.pi / 120
    d.polygon([(W / 2, H + 60)] + [(W / 2 + 2400 * np.cos(a), H + 60 + 2400 * np.sin(a)) for a in (a0, a1)], fill=h("8c1f17"))
salvar("chapa_letreiro", velho(im, .45, .5, .55, .35))

# quadro de precos, com o cruzeiro real riscado
W, H = 1024, 768; im = Image.new("RGB", (W, H), h("151a17")); d = ImageDraw.Draw(im)
d.text((60, 34), "Hoje tem", font=fonte("yellowtail", 92), fill=h("e7c14e")); f = fonte("maquina", 50)
for i, (a, b) in enumerate([("Pastel", "0,60"), ("Coxinha", "0,50"), ("Caldo de mocotó", "1,20"), ("Prato feito", "2,00"), ("Cerveja Tamanduá", "0,90"), ("Ovo colorido", "0,25"), ("Ficha de sinuca", "0,30")]):
    y = 170 + i * 76; d.text((60, y), a, font=f, fill=h("e6e0cf")); w = d.textlength(a, font=f); d.text((70 + w, y), "." * int((700 - w) / 26), font=f, fill=h("7d7a70")); d.text((800, y), "R$ " + b, font=f, fill=h("f0e6c8"))
d.text((690, 60), "CR$", font=fonte("maquina", 70), fill=h("8f8a7c")); d.line([670, 110, 850, 80], fill=h("c4261d"), width=9)
salvar("quadro", velho(im, .3, .6, 0, .3))

# folhinha de dezembro de 1994 (dia 1 caiu numa quinta)
W, H = 512, 768; im = Image.new("RGB", (W, H), h("e6dcc2")); d = ImageDraw.Draw(im)
d.rectangle([24, 24, W - 24, 380], fill=h("2f5a4a"))
for i in range(7): d.ellipse([40 + i * 60, 230 + 30 * np.sin(i), 190 + i * 60, 420], fill=[h("1f4336"), h("274f3f")][i % 2])
d.ellipse([330, 60, 420, 150], fill=h("e9a13b")); tamandua(d, 230, 270, 62, h("20140f"), h("e6dcc2"))
centro(d, (W / 2, 412), "DEZEMBRO 1994", fonte("bebas", 60), h("a3160f")); f = fonte("bebas", 36)
for i, l in enumerate("DSTQQSS"): centro(d, (62 + i * 64, 470), l, f, h("7a6f58"))
for dia in range(1, 32):
    k = dia + 3; x, y = 62 + (k % 7) * 64, 512 + (k // 7) * 44; centro(d, (x, y), str(dia), f, h("a3160f") if k % 7 == 0 else h("2a241c"))
    if dia in (1, 8): d.line([x - 20, y - 14, x + 20, y + 14], fill=h("a3160f"), width=4)
centro(d, (W / 2, 745), "Bebidas Tamanduá deseja boas festas", fonte("maquina", 20), h("4a3f2c"))
salvar("folhinha", velho(im, .3, .2, 0, .25))

def cartaz(nome, fundo, titulo, linhas, rodape, cor, ft="chango", tt=120):
    W, H = 640, 920; im = Image.new("RGB", (W, H), h(fundo)); d = ImageDraw.Draw(im)
    d.rectangle([22, 22, W - 22, H - 22], outline=h(cor), width=9); y = 120
    tt = min(tt, *[int(tt * (W - 100) / d.textlength(l, font=fonte(ft, tt))) for l in titulo.split("\n")])
    for l in titulo.split("\n"): centro(d, (W / 2, y), l, fonte(ft, tt), h(cor)); y += tt * 1.08
    y += 10
    for l, t in linhas: y += t * .55; centro(d, (W / 2, y), l, fonte("bebas", t), h("1c1511")); y += t * .62
    centro(d, (W / 2, H - 80), rodape, fonte("maquina", 25), h("2a201a")); salvar(nome, velho(im, .5, .5, 0, .5))
cartaz("cartaz_baile", "d9b04a", "BAILE DO\nCERRADO", [("SÁBADO  10 DE DEZEMBRO", 62), ("23 HORAS", 100), ("COM O CANTOR", 44), ("BERRANTE", 150)], "mulher até meia-noite não paga", "8c1a14", tt=104)
cartaz("cartaz_ouro", "c9c0a6", "COMPRO\nOURO", [("PAGO NA HORA", 80), ("CONSERTO BIP", 62), ("XEROX  E  DOCUMENTO", 56), ("223-0171", 130)], "falar com Wanderson, sem compromisso", "1f2f5a", "bowlby-one", 104)
cartaz("cartaz_circo", "b8472e", "GLOBO\nDA MORTE", [("ÚLTIMA SEMANA", 80), ("4 MOTOS", 120), ("LEÃO APOSENTADO", 66)], "ao lado da rodoviária", "f0d27a", tt=100)

# tela da TV: chiado com um jogo de futebol fantasma
W, H = 512, 384; a = nuvem(W, H, 6) * .35 + rng.random((H, W)) * .45; a = np.dstack([a * .75, a * .95, a * 1.1])
a[230:300] += .12; a[:, 250:256] += .1; a[::3] *= .72; Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(S + "/tv.jpg", quality=88)
# fliperama inventado
im = Image.new("RGB", (512, 384), h("0a0a1c")); d = ImageDraw.Draw(im)
for i in range(12): d.rectangle([i * 44, 330 - (i * 37 % 90), i * 44 + 40, 384], fill=h("3a1f5e"))
d.ellipse([350, 40, 430, 120], fill=h("e9c23a")); tamandua(d, 190, 270, 42, h("d8502a"), h("ffffff"))
centro(d, (256, 60), "TATU-BOLA 3", fonte("bebas", 60), h("52e0d0")); centro(d, (256, 170), "PONHA A FICHA", fonte("bebas", 40), h("ffffff")); a = np.asarray(im).copy(); a[::3] //= 2
Image.fromarray(a).save(S + "/fliper.jpg", quality=90)
im = Image.new("RGB", (512, 1024), h("1b2f6e")); d = ImageDraw.Draw(im)
for i in range(9): d.polygon([(0, 80 + i * 120), (512, 20 + i * 120), (512, 60 + i * 120), (0, 130 + i * 120)], fill=[h("e0482a"), h("e9b53a"), h("2fa89a")][i % 3])
centro(d, (256, 520), "TATU\nBOLA", fonte("chango", 130), h("fff3d0"), 10, h("10183a")); salvar("fliper_lado", velho(im, .35, .6, .1, .3))
# parede de anuncio pintado a mao
im = Image.new("RGB", (1536, 640), h("d3c9ae")); d = ImageDraw.Draw(im); d.rectangle([20, 20, 1516, 620], outline=h("1f3f6e"), width=16)
centro(d, (768, 180), "Auto Elétrica São Jorge", fonte("yellowtail", 170), h("a3160f")); centro(d, (768, 370), "BATERIA  DÍNAMO  PARTIDA", fonte("bebas", 120), h("1f3f6e")); centro(d, (768, 520), "atrás do posto, entrada pelo beco", fonte("maquina", 56), h("2a241c"))
salvar("muro_pintado", velho(im, .6, .8, 0, .3))

# ---- materiais que repetem (2048)
N = 1024
def tile(f, oit=5):
    out = np.zeros((N, N), np.float32); amp = 1.; tot = 0
    for _ in range(oit):
        g = np.pad(rng.random((f, f)).astype(np.float32), 2, mode="wrap"); k = N // f; b = cv2.resize(g, ((f + 4) * k,) * 2, interpolation=cv2.INTER_CUBIC); out += amp * b[2 * k:2 * k + N, 2 * k:2 * k + N]; tot += amp; amp *= .55; f *= 2
    return out / tot
def norm(a, fo):
    dx = (np.roll(a, -1, 1) - np.roll(a, 1, 1)) * fo; dy = (np.roll(a, -1, 0) - np.roll(a, 1, 0)) * fo; n = np.dstack([np.ones_like(dx), dy, -dx]); n /= np.linalg.norm(n, axis=2, keepdims=True); return n * .5 + .5
def sv(n, a): cv2.imwrite(f"{T}/{n}.jpg", (np.clip(a, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
def bgr(c): return np.array(h(c)[::-1], np.float32) / 255
g1, g2, g3 = tile(4), tile(16), tile(64, 3)
# granilite
gr = np.ones((N, N, 3), np.float32) * bgr("b9b2a2")
for _ in range(5200):
    x, y, r = rng.integers(0, N), rng.integers(0, N), 1 + 5 * rng.random() ** 2; c = [bgr("3a3632"), bgr("8a4a34"), bgr("e6dfcf"), bgr("6f7a6c")][rng.integers(0, 4)].tolist()
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            if -8 < x + ox < N + 8 and -8 < y + oy < N + 8: cv2.ellipse(gr, (int(x + ox), int(y + oy)), (int(r + 1), int(r * .7 + 1)), float(rng.random() * 180), 0, 360, c, -1, cv2.LINE_AA)
sv("granilite", gr * (.72 + .4 * g1)[..., None]); sv("granilite_n", norm(g3 * .1, 1)); sv("granilite_r", np.dstack([.28 + .4 * g1] * 3))
# tinta em metal: lascada mostrando ferrugem (o tom vem do jogo; aqui e cinza claro)
las = np.clip((g2 * .75 + g3 * .3 - .62) * 14, 0, 1); lata = np.ones((N, N, 3), np.float32) * (.78 + .25 * g1)[..., None]; lata *= (1 - .18 * tile(2, 6))[..., None]
sv("lata", lata * (1 - las[..., None]) + bgr("4a2614") * (.6 + .8 * g3)[..., None] * las[..., None]); sv("lata_n", norm(-las * .5 + g3 * .08, 2)); sv("lata_r", np.dstack([.34 + .25 * g1 + .4 * las] * 3))
# reboco de fora, ocre desbotado com mofo e trinca
base = bgr("b58a4a") * (.8 + .35 * g1)[..., None]; desc = np.clip((tile(5, 6) - .6) * 18, 0, 1) if N % 5 == 0 else np.clip((tile(4, 6) - .62) * 18, 0, 1)
mofo = np.clip(tile(8) * 1.6 - .75, 0, 1); base = base * (1 - .55 * mofo[..., None]); cinza = bgr("8a8278") * (.7 + .5 * g2)[..., None]
sv("ocre", base * (1 - desc[..., None]) + cinza * desc[..., None]); sv("ocre_n", norm((1 - desc) * .5 + g3 * .25, 2)); sv("ocre_r", np.dstack([.8 + .15 * g2] * 3))
# forro de tabua pintada
t = 8; hh = N // t; v = np.arange(N) % hh; fr = np.clip(np.minimum(v, hh - v) / 4, 0, 1).astype(np.float32)[:, None]; veio = cv2.GaussianBlur(rng.random((N, N)).astype(np.float32), (0, 0), sigmaX=50, sigmaY=1.1); veio = (veio - veio.min()) / np.ptp(veio)
fo = bgr("9a8f73") * ((.7 + .3 * veio) * (.2 + .8 * fr) * (.75 + .35 * g1))[..., None]; fo *= (1 - .5 * np.clip(tile(4) * 2 - 1.1, 0, 1))[..., None]
sv("forro", fo); sv("forro_n", norm(np.repeat(fr, N, 1) + .15 * veio, 1.4)); sv("forro_r", np.dstack([.7 + .2 * veio] * 3))
pp = bgr("a07a4c") * (.82 + .2 * g1 + .08 * np.sin(np.arange(N) / 3.2)[None, :])[..., None]; sv("papelao", pp); sv("papelao_r", np.dstack([np.full((N, N), .92)] * 3)); sv("papelao_n", norm(np.tile(np.sin(np.arange(N) / 3.2)[None, :] * .05, (N, 1)).astype(np.float32) + g3 * .1, 1.5))
