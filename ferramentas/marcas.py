"""Marcas de parede e de chao: pichacao, tinta de tapar pichacao, cartaz colado e rasgado, reboco caido mostrando o tijolo, trinca, agua escorrida, umidade, mofo, oleo, folha seca.
Uso: python marcas.py [folha]     grava assets/cenario/marcas/<nome>.png (+ _n.png quando tem relevo) e marcas.json com o tamanho em metros"""
import os, sys, json, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import pixo
AQUI = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(AQUI, "..", "assets"); SAI = f"{A}/cenario/marcas"; os.makedirs(SAI, exist_ok=True)
D = 340; LISTA = {}
def ler(p): return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-6)
def onda(rng, H, W, passo, oit=4):
    s = np.zeros((H, W), np.float32); t = 0; f = 1.
    for _ in range(oit): s += f * pixo.ruido(rng, H, W, max(1.5, passo)); t += f; f *= .55; passo *= .5
    s /= t; return (s - s.min()) / (s.max() - s.min())
def grava(nome, rgb, a, larg, alt, grupo, n=None, rug=None):
    """rgb 0..1, a 0..1"""
    a = np.clip(a, 0, 1).copy(); b = 3; a[:b] = a[-b:] = 0; a[:, :b] = a[:, -b:] = 0; cv2.imwrite(f"{SAI}/{nome}.png", (np.dstack([np.clip(rgb, 0, 1)[..., ::-1], a]) * 255).astype(np.uint8))
    if n is not None: cv2.imwrite(f"{SAI}/{nome}_n.png", (np.dstack([(nrm(n) * .5 + .5)[..., ::-1], a]) * 255).astype(np.uint8))
    LISTA[nome] = dict(l=round(larg, 3), a=round(alt, 3), g=grupo, n=n is not None)
def grava_pixo(nome, im, alt, grupo): H, W = im.shape[:2]; grava(nome, im[..., 2::-1] / 255., im[..., 3] / 255., alt * W / H, alt, grupo)

def pichacoes():
    C = {k: tuple(int(x * (.74 if sum(v) > 400 else 1)) for x in v) for k, v in pixo.CORES.items()}
    for i, (t, c) in enumerate((("ZÓIO", "preto"), ("KBÇA", "preto"), ("GNOMO", "azul"), ("PRAGA", "preto"), ("KOISA RUIM", "vermelho"), ("XIRÚ", "preto"), ("MUDO 93", "prata"), ("LOKIM", "preto"), ("OS FEIO", "verde"), ("TRAÍRA", "vinho"), ("BICHO", "preto"), ("DUENDE", "branco"))): grava_pixo(f"tag_{i}", pixo.desenha(t, "reto", C[c], altura=400, semente=40 + i), 1.25, "tag")
    for i, (t, c) in enumerate((("cadê o Bira?", "preto"), ("Deus tá vendo", "branco"), ("Cleide volta", "vermelho"), ("AQUI NÃO É\nBANHEIRO", "preto"), ("fiado só ontem", "azul"), ("quem dorme\nnão paga", "preto"), ("CAROÇO MATA", "vermelho"), ("saudade é trem ruim", "branco"), ("NÃO SOBROU NADA", "preto"), ("chove que lava", "verde"))): im = pixo.desenha(t, "mao", C[c], altura=300 if "\n" not in t else 480, semente=70 + i); grava_pixo(f"frase_{i}", im, .62 if "\n" not in t else 1.0, "frase")
    for i, (t, d, f) in enumerate((("ZÓI", (116, 118, 122), (14, 13, 16)), ("KBÇ", (142, 135, 120), (110, 20, 20)), ("PRG", (70, 96, 120), (12, 14, 22)), ("GNO", (140, 116, 44), (24, 18, 14)))): grava_pixo(f"bomb_{i}", pixo.desenha(t, "bomb", d, altura=520, semente=90 + i, fora=f), 1.55, "bomb")
    for i, (t, c) in enumerate((("MUDO", "preto"), ("KBÇA", "branco"), ("PRAGA", "vinho"))): grava_pixo(f"rolo_{i}", pixo.desenha(t, "rolo", C[c], altura=560, semente=110 + i), 1.9, "rolo")

def apagados():
    """tinta de tapar pichacao: retangulo torto de rolinho, cor que nao bate com a parede"""
    for i, (w, h, c) in enumerate(((2.2, 1.1, (.55, .53, .47)), (1.5, 1.3, (.42, .44, .43)), (2.7, .9, (.60, .55, .44)), (1.8, 1.0, (.33, .36, .38)))):
        r = np.random.default_rng(130 + i); W, H = int((w + .3) * D * .7), int((h + .3) * D * .7); a = np.zeros((H, W), np.float32); pw = .23 * D * .7; n = int(h * D * .7 / (pw * .82))
        for k in range(n + 1):
            y = .15 * D * .7 + k * h * D * .7 / n; x0, x1 = .15 * D * .7 + r.normal(0, .05) * D, W - .15 * D * .7 + r.normal(0, .06) * D; a = np.maximum(a, pixo.rolinho([(np.array([[x0, y + r.normal(0, 3)], [(x0 + x1) / 2, y + r.normal(0, 4)], [x1, y + r.normal(0, 3)]]), 1)], W, H, r, pw))
        for k in range(3): x = r.uniform(.2, .8) * W; a = np.maximum(a, pixo.rolinho([(np.array([[x, .1 * H], [x + r.normal(0, 8), .9 * H]]), 1)], W, H, r, pw))
        t = onda(r, H, W, 50); grava(f"apagado_{i}", np.array(c, np.float32) * .66 * (.84 + .28 * t)[..., None], a * (.78 + .2 * t), W / (D * .7), H / (D * .7), "apagado")

def rebocos():
    tj, tn = ler(f"{A}/texturas/tijolo.jpg"), ler(f"{A}/texturas/tijolo_n.jpg"); m = tj.shape[0] / 2.4
    for i, (w, h) in enumerate(((1.7, 1.1), (1.0, 1.5), (2.3, .9), (.8, .7), (1.4, 1.7))):
        r = np.random.default_rng(150 + i); W, H = int(w * D), int(h * D); x, y = r.integers(0, 900, 2); q = lambda t: cv2.resize(np.tile(t, (2, 2, 1))[y:y + int(h * m), x:x + int(w * m)], (W, H), interpolation=cv2.INTER_AREA); T, N = q(tj), q(tn) * 2 - 1; v, u = np.mgrid[0:H, 0:W].astype(np.float32); v, u = v / H * 2 - 1, u / W * 2 - 1
        rr = (np.abs(u) ** 2.4 + np.abs(v) ** 2.4) ** (1 / 2.4); f = 1 - rr * 1.06 + (onda(r, H, W, 95, 5) - .5) * 1.30 * np.clip((1.0 - np.maximum(np.abs(u), np.abs(v))) * 3.2, 0, 1) - .12 * rr ** 4; f = cv2.GaussianBlur(f, (0, 0), 1.); bu = np.clip((f - .30) * 26, 0, 1); em = np.clip((f - .15) * 26, 0, 1)      # em = massa grossa cinza, bu = tijolo
        gr = onda(r, H, W, 6, 2); massa = np.array([.43, .405, .37], np.float32) * (.72 + .45 * gr * onda(r, H, W, 40))[..., None]; alt = 1 - .5 * em - .5 * bu; hs = cv2.GaussianBlur(alt, (0, 0), 2.); gx, gy = cv2.Sobel(hs, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(hs, cv2.CV_32F, 0, 1, ksize=3); som = np.clip(1 - (cv2.GaussianBlur(alt, (0, 0), 5) - alt) * 1.9, .35, 1.12); lim = np.array([.50, .47, .42], np.float32)
        rgb = massa * (1 - bu[..., None]) + T * .92 * (.75 + .35 * onda(r, H, W, 60))[..., None] * bu[..., None]; bor = np.clip(1 - np.abs(f - .155) * 34, 0, 1)[..., None]; rgb = rgb * som[..., None]; rgb = rgb * (1 - bor * .7) + lim * bor * .7 * som[..., None]
        n = np.dstack([-gx * 1.6 + N[..., 0] * bu * 1.2 + (gr - .5) * .25 * (1 - bu), gy * 1.6 + N[..., 1] * bu * 1.2, np.ones((H, W), np.float32)]); a = em.copy(); grava(f"reboco_{i}", rgb, a, w, h, "reboco", n)

def trincas():
    for i, (w, h) in enumerate(((1.1, 1.8), (1.9, 1.0), (.8, 1.4))):
        r = np.random.default_rng(170 + i); W, H = int(w * D), int(h * D); m = np.zeros((H, W), np.float32)
        def anda(p, an, g, n, viva):
            alvo = an
            for k in range(n):
                an += r.normal(0, .42) + .22 * (alvo - an); q = p + np.array([math.cos(an), math.sin(an)]) * r.uniform(5, 13); e = max(.6, g * (1 - k / n) ** .7); cv2.line(m, (int(p[0] * 16), int(p[1] * 16)), (int(q[0] * 16), int(q[1] * 16)), 1., max(1, int(round(e))), cv2.LINE_AA, 4); p = q
                if viva and r.random() < .08: anda(p, an + r.choice([-1, 1]) * r.uniform(.5, 1.1), e * .6, int(n * .35), viva - 1)
        base = math.pi / 2 if h > w else .25; anda(np.array([W * (.5 if h > w else .06), H * (.03 if h > w else .3)]), base, 3.6, int(max(W, H) / 8.8), 2); fio = np.clip(cv2.GaussianBlur(m, (0, 0), .7) * 1.3, 0, 1); suj = cv2.GaussianBlur(m, (0, 0), 9) * (.5 + onda(r, H, W, 40)); hs = cv2.GaussianBlur(-m, (0, 0), 1.2); gx, gy = cv2.Sobel(hs, cv2.CV_32F, 1, 0), cv2.Sobel(hs, cv2.CV_32F, 0, 1)
        grava(f"trinca_{i}", np.full((H, W, 3), (.075, .066, .056), np.float32), np.maximum(fio * .95, np.clip(suj * .8, 0, .28)), w, h, "trinca", np.dstack([-gx * 1.2, gy * 1.2, np.ones_like(gx)]))

def aguas():
    for i, (w, h) in enumerate(((1.6, 2.2), (.9, 1.6), (2.4, 1.8), (.5, 1.9))):
        r = np.random.default_rng(190 + i); W, H = int(w * D * .55), int(h * D * .55); v = np.linspace(0, 1, H, dtype=np.float32)[:, None]; fx = cv2.resize(r.random((1, max(6, int(w * 26)))).astype(np.float32), (W, 1), interpolation=cv2.INTER_CUBIC) * .55 + cv2.resize(r.random((1, max(4, int(w * 7)))).astype(np.float32), (W, 1), interpolation=cv2.INTER_CUBIC) * .45; comp = np.clip(cv2.resize(r.random((1, max(5, int(w * 14)))).astype(np.float32), (W, 1), interpolation=cv2.INTER_CUBIC), 0, 1) * .75 + .25
        a = np.clip((fx - .34) * 2.4, 0, 1) * np.clip((comp - v) * 2.6, 0, 1) * (.55 + .6 * onda(r, H, W, 20)); a += .55 * np.clip(1 - v * 7, 0, 1) * onda(r, H, W, 30); bx = np.clip(np.minimum(np.linspace(0, 1, W), np.linspace(1, 0, W)) * 7, 0, 1)[None]; a *= bx * np.clip(v * 60, 0, 1); lim = np.clip((onda(r, H, W, 70) - .5) * 4, 0, 1) * np.clip(1 - v * 1.6, 0, 1); rgb = np.array([.105, .092, .072], np.float32) * (1 - lim[..., None]) + np.array([.085, .105, .055], np.float32) * lim[..., None]; grava(f"agua_{i}", rgb, a * .80, w, h, "agua")
    for i, (w, h) in enumerate(((.35, 1.1), (.22, .8))):       # ferrugem descendo de um parafuso
        r = np.random.default_rng(210 + i); W, H = int(w * D), int(h * D); v = np.linspace(0, 1, H, dtype=np.float32)[:, None]; u = np.linspace(-1, 1, W, dtype=np.float32)[None]; lg = .16 + .5 * v ** .6; f = np.exp(-(u / lg) ** 2) * (.4 + .8 * cv2.resize(r.random((1, 14)).astype(np.float32), (W, 1), interpolation=cv2.INTER_CUBIC)) * np.clip(1.05 - v, 0, 1) ** 1.2 * np.clip(v * 40, 0, 1); rgb = np.array([.30, .125, .045], np.float32) * (.6 + .6 * onda(r, H, W, 18))[..., None]; grava(f"ferrugem_{i}", rgb, f * .85, w, h, "ferrugem")

def umidades():
    for i, (w, h) in enumerate(((2.8, .85), (2.0, .6), (3.4, 1.15))):
        r = np.random.default_rng(230 + i); W, H = int(w * D * .5), int(h * D * .5); v = np.linspace(1, 0, H, dtype=np.float32)[:, None]; topo = .42 + .5 * cv2.resize(r.random((1, 12)).astype(np.float32), (W, 1), interpolation=cv2.INTER_CUBIC); bx = np.clip(np.minimum(np.linspace(0, 1, W), np.linspace(1, 0, W)) * 5, 0, 1)[None]; d = topo * bx ** .5 - v + (onda(r, H, W, 34) - .5) * .30; a = np.clip(d * 3.2, 0, 1); sal = np.clip(1 - np.abs(d - .02) * 24, 0, 1) * (onda(r, H, W, 12) > .45); musgo = np.clip((onda(r, H, W, 40) - .42) * 4, 0, 1) * np.clip(1 - v * 2.6, 0, 1); rgb = np.array([.135, .118, .090], np.float32) * (1 - musgo[..., None]) + np.array([.080, .115, .045], np.float32) * musgo[..., None]; rgb = rgb * (1 - sal[..., None] * .8) + np.array([.62, .60, .54], np.float32) * sal[..., None] * .8; grava(f"umidade_{i}", rgb, np.maximum(a * (.45 + .4 * onda(r, H, W, 26)), sal * .45), w, h, "umidade")
    for i, (w, h) in enumerate(((1.5, .8), (1.0, 1.0), (2.2, .7))):       # mofo no alto
        r = np.random.default_rng(250 + i); W, H = int(w * D * .7), int(h * D * .7); v = np.linspace(0, 1, H, dtype=np.float32)[:, None]; u = np.linspace(-1, 1, W, dtype=np.float32)[None]; f = np.clip(1.05 - v * 1.15 - u * u * .9, 0, 1); g = onda(r, H, W, 16, 3); p = np.clip((onda(r, H, W, 5, 2) * .5 + g * .5 + f * .42 - .80) * 9, 0, 1); a = p * .75 + np.clip(f * g * 1.1 - .28, 0, .32); grava(f"mofo_{i}", np.array([.050, .058, .042], np.float32) * (.7 + .8 * g)[..., None], a, w, h, "mofo")

def cartazes():
    """lambe-lambe: o mesmo cartaz colado em fila, com bolha, dobra, rasgo e resto do que tinha embaixo"""
    F = [ler(f"{A}/cenario/tex/cartaz_{n}.jpg") for n in ("baile", "circo", "ouro")]
    for i, (n, cols, lin) in enumerate(((0, 4, 1), (1, 3, 2), (2, 5, 1), (1, 2, 1))):
        r = np.random.default_rng(270 + i); ph = .62; pw = ph * F[n].shape[1] / F[n].shape[0]; w, h = cols * pw * 1.02 + .24, lin * ph * 1.03 + .24; W, H = int(w * D), int(h * D); rgb = np.full((H, W, 3), (.55, .52, .45), np.float32); a = np.zeros((H, W), np.float32); alt = np.zeros((H, W), np.float32)
        for l in range(lin):
            for c in range(cols):
                g = F[(n + 1) % 3] if r.random() < .15 else F[n]; pH, pW = int(ph * D), int(pw * D); im = cv2.resize(g, (pW, pH), interpolation=cv2.INTER_AREA); ru = onda(r, pH, pW, 90, 5); de = onda(r, pH, pW, 7, 2); yy, xx = np.mgrid[0:pH, 0:pW].astype(np.float32); canto = min(1, r.random() * 1.7); lado = r.integers(4); dist = {0: xx / pW + yy / pH, 1: 1 - xx / pW + yy / pH, 2: xx / pW + 1 - yy / pH, 3: 2 - xx / pW - yy / pH}[int(lado)]; ras = dist * .85 + (ru - .5) * 1.1 - (.62 * canto if r.random() < .75 else .05); m = np.clip(ras * 40, 0, 1); fibra = np.clip(1 - np.abs(ras - .012) * 42, 0, 1)[..., None]; im = im * (.74 + .26 * onda(r, pH, pW, 60))[..., None]; im = im * np.array([.92, .88, .78], np.float32); im = im * (1 - fibra * .8) + np.array([.80, .77, .69], np.float32) * fibra * .8; an = r.normal(0, 1.3); M = cv2.getRotationMatrix2D((pW / 2, pH / 2), an, 1); M[:, 2] += [int(.12 * D + c * pw * 1.02 * D + r.normal(0, 4)), int(.12 * D + l * ph * 1.03 * D + r.normal(0, 5))]; J = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); borda = np.zeros((pH, pW), np.float32); borda[2:-2, 2:-2] = 1; k = cv2.warpAffine(m * borda, M, (W, H)); velho = cv2.warpAffine(np.clip((ru - .40) * 9, 0, 1) * borda * .75, M, (W, H)); suj = np.array([.50, .47, .40], np.float32) * (.75 + .4 * cv2.warpAffine(de, M, (W, H)))[..., None]; rgb = rgb * (1 - velho[..., None]) + suj * velho[..., None]; a = np.maximum(a, velho); rgb = rgb * (1 - k[..., None]) + J * k[..., None]; a = np.maximum(a, k); alt = np.maximum(alt * (1 - k), k * (.8 + .5 * cv2.warpAffine(onda(r, pH, pW, 26), M, (W, H))))
        v = np.linspace(0, 1, H, dtype=np.float32)[:, None]; es = cv2.resize(r.random((1, W // 9)).astype(np.float32), (W, 1), interpolation=cv2.INTER_CUBIC); rgb *= (1 - .35 * np.clip(es - .5, 0, 1) * 2 * v)[..., None]; hs = cv2.GaussianBlur(alt, (0, 0), 1.6); grava(f"cartaz_{i}", rgb, a, w, h, "cartaz", np.dstack([-cv2.Sobel(hs, cv2.CV_32F, 1, 0) * .7, cv2.Sobel(hs, cv2.CV_32F, 0, 1) * .7, np.ones_like(hs)]))

def moldes():
    """letra de molde vazado, tinta batida com pincel seco"""
    for i, (t, alt, c) in enumerate((("PROIBIDO COLAR\nCARTAZES", .52, (.10, .13, .24)), ("NÃO URINE\nAQUI", .55, (.34, .05, .04)), ("NÃO ESTACIONE\nGARAGEM", .60, (.12, .11, .11)), ("CUIDADO\nCÃO BRAVO", .50, (.30, .05, .04)))):
        r = np.random.default_rng(290 + i); H = int(alt * D); f = ImageFont.truetype(f"{AQUI}/fontes/bebas.ttf", int(H * .44)); b = ImageDraw.Draw(Image.new("L", (9, 9))).multiline_textbbox((0, 0), t, font=f, spacing=4, align="center"); W = int(b[2] - b[0] + 60); im = Image.new("L", (W, H), 0); ImageDraw.Draw(im).multiline_text((30 - b[0], (H - b[3] + b[1]) / 2 - b[1]), t, font=f, fill=255, spacing=4, align="center"); m = np.array(im, np.float32) / 255
        for x in range(12, W, int(H * .115)): m[:, x:x + 3] *= .0 if r.random() < .5 else 1      # ponte do molde
        g = onda(r, H, W, 14, 3); a = np.clip(m * (1.5 - g * 1.15), 0, 1) * np.clip(1.4 - onda(r, H, W, 50) * .9, 0, 1); a = np.maximum(a, cv2.GaussianBlur(m, (0, 0), 7) * .10); grava(f"molde_{i}", np.array(c, np.float32) * (.85 + .3 * g)[..., None], a, W / D, alt, "molde")

def chao():
    for i, w in enumerate((1.3, .8, 1.9)):       # oleo
        r = np.random.default_rng(310 + i); N = int(w * D * .7); v, u = np.mgrid[0:N, 0:N].astype(np.float32) / N * 2 - 1; f = 1 - np.hypot(u, v) * 1.15 + (onda(r, N, N, 90, 5) - .5) * .9; a = np.clip(f * 2.4, 0, 1) * .55 + np.clip(f * 6 - 2.2, 0, 1) * .33; go = (r.random((N, N)) < .0006 * np.clip(1.2 - np.hypot(u, v), 0, 1)).astype(np.float32); a = np.maximum(a, np.clip(cv2.GaussianBlur(cv2.dilate(go, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), (0, 0), 1.2), 0, 1) * .8); grava(f"oleo_{i}", np.full((N, N, 3), (.022, .020, .019), np.float32), a, w, w, "oleo")
    for i, (w, qt) in enumerate(((1.6, 70), (2.2, 120), (1.2, 40))):       # folha seca, bituca, papel
        r = np.random.default_rng(330 + i); N = int(w * D); rgb = np.zeros((N, N, 3), np.float32) + .1; a = np.zeros((N, N), np.float32); alt = np.zeros((N, N), np.float32); C = [(.24, .145, .06), (.32, .20, .08), (.17, .11, .05), (.36, .27, .11), (.13, .10, .055)]
        def poe(P, cor, z, f=1.):
            m = np.zeros((N, N), np.float32); cv2.fillPoly(m, [np.int32(P * 16)], 1., cv2.LINE_AA, 4); so = np.clip(cv2.GaussianBlur(np.roll(m, (3, 3), (0, 1)), (0, 0), 3) - m, 0, 1) * .55; rgb[:] = rgb * (1 - so[..., None]) + .02 * so[..., None]; a[:] = np.maximum(a, so * .8); rgb[:] = rgb * (1 - m[..., None]) + np.array(cor, np.float32) * f * m[..., None]; a[:] = np.maximum(a, m); alt[:] = alt * (1 - m) + z * m
        for _ in range(qt):
            c = np.clip(r.normal(.5, .19, 2), .05, .95) * N; an = r.uniform(0, 6.3); R = np.array([[math.cos(an), -math.sin(an)], [math.sin(an), math.cos(an)]]); k = r.random()
            if k < .84: L_, l_ = r.uniform(12, 25), r.uniform(4.5, 9); t = np.linspace(0, math.pi, 12); s = np.stack([-np.cos(t) * L_, np.sin(t) ** 1.4 * l_ * r.uniform(.6, 1)], 1); P = np.vstack([s, s[::-1] * [1, -1]]); P[:, 1] += r.normal(0, .08) * P[:, 0] ** 2 / L_; Q = P @ R.T + c; cor = np.array(C[r.integers(5)]) * r.uniform(.7, 1.25); poe(Q, cor, r.uniform(.4, 1)); ne = np.array([[-L_ * 1.25, 0], [L_, 0]]) @ R.T + c; cv2.line(rgb, tuple(int(v) for v in ne[0] * 16), tuple(int(v) for v in ne[1] * 16), tuple(float(v) for v in cor * .6), 1, cv2.LINE_AA, 4)
            elif k < .95: P = np.array([[-11, -1.4], [11, -1.4], [11, 1.4], [-11, 1.4]]) @ R.T + c; poe(P, (.60, .57, .50), .5); poe(np.array([[4, -1.5], [11.2, -1.5], [11.2, 1.5], [4, 1.5]]) @ R.T + c, (.48, .27, .10), .5)
            else: s = r.uniform(9, 20); P = np.array([[-s, -s * .7], [s * r.uniform(.6, 1), -s * .8], [s, s * .6], [-s * .8, s * .7]]) @ R.T + c; poe(P, np.array((.50, .48, .42)) * r.uniform(.7, 1.1), .3)
        hs = cv2.GaussianBlur(alt, (0, 0), 1.2); grava(f"folhas_{i}", rgb, a, w, w, "folhas", np.dstack([-cv2.Sobel(hs, cv2.CV_32F, 1, 0) * .5, cv2.Sobel(hs, cv2.CV_32F, 0, 1) * .5, np.ones_like(hs)]))

for f in (pichacoes, apagados, rebocos, trincas, aguas, umidades, cartazes, moldes, chao): f()
json.dump(LISTA, open(f"{SAI}/marcas.json", "w"), indent=0, sort_keys=True); print(len(LISTA), "marcas", round(sum(os.path.getsize(f"{SAI}/{x}") for x in os.listdir(SAI) if x.endswith("png")) / 1e6, 1), "MB")
if "folha" in sys.argv:
    f = np.full((2700, 2600, 3), (.60, .57, .50), np.float32); x = y = 10; al = 0
    for n, d in LISTA.items():
        i = cv2.imread(f"{SAI}/{n}.png", -1).astype(np.float32) / 255; s = 165 * d["a"] / i.shape[0]; i = cv2.resize(i, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        if x + i.shape[1] > 2590: x = 10; y += al + 10; al = 0
        h = min(i.shape[0], f.shape[0] - y); 
        if h <= 0: break
        q = i[:h, :, 3:]; f[y:y + h, x:x + i.shape[1]] = f[y:y + h, x:x + i.shape[1]] * (1 - q) + i[:h, :, 2::-1] * q; x += i.shape[1] + 12; al = max(al, h)
    cv2.imwrite("/tmp/marcas.png", (f[:y + al + 10, :, ::-1] * 255).astype(np.uint8))
