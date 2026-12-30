"""Letra de placa pintada a mao, no lugar da letra recortada em 3D que parecia plastico.
faz(texto, fonte, cor, jeito, largura/altura em metros, fontes) grava assets/cenario/tex/pixo_letra_<nome>.png e devolve o nome.
jeitos: "pincel" (letrista: cada letra sai um pouco diferente, tinta mais rala no fim da pincelada) e "molde" (estencil de servico: corte da ponte, borda soprada de spray)."""
import os, re, zlib, unicodedata
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cenario", "tex")
SOBRA = .16      # quanto a folha passa da letra, em alturas de linha, pro escorrido e a borda gasta caberem
def ruido(r, h, w, passo): return cv2.resize(r.random((max(2, int(h / passo) + 2), max(2, int(w / passo) + 2))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)

def mascara(texto, arq, larg, alt, r, jeito):
    """as letras, uma por uma, encaixadas na mesma caixa que a letra 3D ocupava (larg x alt em pixel)"""
    f = ImageFont.truetype(arq, 200); linhas = texto.split("\n"); passo = 200 * 1.0
    # mede como o Blender mede: caixa justa da tinta
    base = Image.new("L", (int(max(f.getlength(l) for l in linhas)) + 400, int(passo * len(linhas)) + 500), 0); W0, H0 = base.size; d = ImageDraw.Draw(base); cx = W0 / 2
    cursiva = "yellowtail" in arq or "shrikhand" in arq
    for i, l in enumerate(linhas):
        x = cx - f.getlength(l) / 2; y = 150 + i * passo
        if cursiva: d.text((x, y), l, font=f, fill=255); continue
        for k, c in enumerate(l):
            av = f.getlength(l[:k + 1]) - f.getlength(l[:k])
            if c != " ":
                t = Image.new("L", (int(av) + 160, 400), 0); ImageDraw.Draw(t).text((80, 90), c, font=f, fill=255); g = r.normal(0, .42); e = 1 + r.normal(0, .012)
                t = t.rotate(g, resample=Image.BICUBIC, center=(80 + av / 2, 200)); t = t.resize((int(t.width * e), int(t.height * e)), Image.BICUBIC); base.paste(255, (int(x - 80 * e + r.normal(0, 1.2)), int(y - 90 * e + r.normal(0, 2.2))), t)
            x += av
    a = np.asarray(base, np.float32) / 255; ys, xs = np.where(a > .4); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; return cv2.resize(a, (larg, alt), interpolation=cv2.INTER_AREA)

def desenha(texto, arq, cor, jeito, prop, semente=None):
    r = np.random.default_rng(zlib.crc32((texto + jeito + str(cor)).encode()) if semente is None else semente); nl = texto.count("\n") + 1
    alt = int(np.clip(150 * nl, 110, 420)); larg = int(alt * prop)
    if larg > 1500: alt = int(alt * 1500 / larg); larg = 1500
    linha = alt / nl; s = int(linha * SOBRA); W, H = larg + 2 * s, alt + 2 * s; m = np.zeros((H, W), np.float32); m[s:s + alt, s:s + larg] = mascara(texto, arq, larg, alt, r, jeito)
    # mao que treme: a borda ondula, e o pincel arredonda a quina
    dx = (ruido(r, H, W, linha * .22) - .5) * linha * .015 + (ruido(r, H, W, linha * .06) - .5) * linha * .008; dy = (ruido(r, H, W, linha * .22) - .5) * linha * .015 + (ruido(r, H, W, linha * .06) - .5) * linha * .008
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); m = cv2.remap(m, xx + dx, yy + dy, cv2.INTER_LINEAR); m = cv2.GaussianBlur(m, (0, 0), max(.6, linha * .012))
    if jeito == "molde":
        # a ponte do molde: um corte em pe no meio de cada letra larga
        c = (m > .5).any(0); ini = None
        for x in range(W + 1):
            on = x < W and c[x]
            if on and ini is None: ini = x
            if not on and ini is not None:
                if x - ini > linha * .26: k = (ini + x) // 2 + int(r.normal(0, linha * .01)); e = max(2, int(linha * .032)); m[:, k - e // 2:k - e // 2 + e] = 0
                ini = None
        nev = cv2.GaussianBlur(m, (0, 0), linha * .05) * .35; m = np.clip((m - .42) / .3, 0, 1); gr = (r.random((H, W)).astype(np.float32) < nev * .5).astype(np.float32); a = np.maximum(m * (.80 + .3 * ruido(r, H, W, linha * .4)), cv2.GaussianBlur(gr, (0, 0), .8) * .9 * nev / .35)
    else:
        a = np.clip((m - .40) / .24, 0, 1); cerda = cv2.resize(r.random((max(4, H // 2), max(2, W // 46))).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); a *= np.clip(.80 + .42 * ruido(r, H, W, linha * .5) - .30 * np.clip(cerda - .55, 0, 1) * 2, 0, 1)
        ys, xs = np.where((a > .8) & (cv2.erode(a, np.ones((3, 3), np.uint8)) > .7))
        for _ in range(int(r.integers(0, 2 + larg // 420))):      # um escorrido ou outro
            if not len(ys): break
            j = r.integers(len(ys)); y0, x0 = int(ys[j]), int(xs[j]); L = int(linha * r.uniform(.12, .5)); w = max(1, int(linha * .014)); cv2.line(a, (x0, y0), (x0 + int(r.normal(0, 1)), min(H - 2, y0 + L)), .85, w, cv2.LINE_AA)
    # trinta anos de sol e agua: descasca em ilha, rala por baixo, risco
    g = ruido(r, H, W, linha * .30) * .45 + ruido(r, H, W, linha * .09) * .35 + ruido(r, H, W, 3) * .20; lim = .665 - .05 * np.linspace(0, 1, H)[:, None]; a = a * np.clip(1 - (g - lim) * 13, .10, 1)
    for _ in range(int(3 + larg // 160)):
        x0, y0 = r.random() * W, r.random() * H; t = r.normal(0, .5) + (np.pi / 2 if r.random() < .3 else 0); L = linha * r.uniform(.15, .8); cv2.line(a, (int(x0), int(y0)), (int(x0 + L * np.cos(t)), int(y0 + L * np.sin(t))), .12, 1, cv2.LINE_AA)
    c = np.array(cor[::-1], np.float32) * (.80 + .34 * ruido(r, H, W, linha * .35))[..., None]; c = c * (1 - .22 * ruido(r, H, W, linha * .12)[..., None])
    im = np.zeros((H, W, 4), np.uint8); im[..., :3] = np.clip(c, 0, 255); im[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8); return im, W / larg, H / alt

def faz(texto, fonte, cor, jeito, prop, fontes):
    nome = "pixo_letra_" + re.sub(r"[^a-z0-9]+", "_", unicodedata.normalize("NFD", texto.lower()).encode("ascii", "ignore").decode()).strip("_")[:22] + "_%04x" % (zlib.crc32(f"{texto}|{fonte}|{cor}|{jeito}|{round(prop, 1)}".encode()) % 65536)
    im, kx, ky = desenha(texto, f"{fontes}/{fonte}.ttf", cor, jeito, prop); arq = f"{TEX}/{nome}.png"
    if not os.path.exists(arq) or (cv2.imread(arq, -1).shape != im.shape): cv2.imwrite(arq, im)
    return nome, kx, ky

if __name__ == "__main__":
    F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fontes"); f = np.random.default_rng(1).normal(0, 1, (1500, 1700, 3)).astype(np.float32); f = cv2.GaussianBlur(f, (0, 0), 1.2) * 10 + np.array([120, 138, 150], np.float32); f[:, 850:] *= .35; y = 12
    for t, fo, c, j, p in (("SEGURANÇA", "bebas", (214, 208, 192), "pincel", 4.1), ("FUNCIONÁRIOS", "bebas", (30, 30, 34), "pincel", 5), ("CÂMARA 1", "bebas", (214, 208, 192), "molde", 3.6), ("NÃO FUME PERTO DA ÁGUA", "bebas", (150, 26, 20), "molde", 9), ("Alfaiataria Rezende", "yellowtail", (206, 160, 70), "pincel", 6.4), ("Tamanduá", "shrikhand", (150, 26, 20), "pincel", 4.6), ("PROIBIDO BRIGAR\nAQUI DENTRO", "bebas", (214, 208, 192), "pincel", 2.8), ("4471", "yellowtail", (20, 20, 24), "pincel", 1.9)):
        im, _, _ = desenha(t, f"{F}/{fo}.ttf", c, j, p); e = 165 / im.shape[0] if "\n" not in t else 260 / im.shape[0]; im = cv2.resize(im.astype(np.float32), None, fx=e, fy=e, interpolation=cv2.INTER_AREA)
        for x in (12, 862): h, w = im.shape[:2]; w = min(w, 830); al = im[:, :w, 3:] / 255; f[y:y + h, x:x + w] = f[y:y + h, x:x + w] * (1 - al) + im[:, :w, :3] * al
        y += im.shape[0] + 8
    cv2.imwrite("/tmp/letra.png", f.clip(0, 255).astype(np.uint8)[:y])
