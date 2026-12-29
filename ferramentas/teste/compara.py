"""Antes e depois lado a lado. Uso: python compara.py <pasta antes> <pasta depois> <saida.jpg> <largura> nome=Legenda ...   (corta a borda lisa quando a foto e de arma)"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageChops
A, D, S, L = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3], int(sys.argv[4]); itens = [a.split("=", 1) for a in sys.argv[5:]]
F = str(pathlib.Path(__file__).resolve().parents[1] / "fontes")
fonte = lambda t: ImageFont.truetype(next(str(f) for f in pathlib.Path(F).glob("*") if "bebas" in f.name.lower()), t)
def pega(p, n):
    im = Image.open(p / f"{n}.png").convert("RGB")
    if n.endswith("_lado"):
        f = Image.new("RGB", im.size, im.getpixel((3, 3))); b = ImageChops.difference(im, f).convert("L").point(lambda v: 255 if v > 12 else 0).getbbox(); m = 24; b = (max(0, b[0] - m), max(0, b[1] - m), min(im.width, b[2] + m), min(im.height, b[3] + m)); im = im.crop(b)
    return im
linhas = []
for n, leg in itens:
    a, d = pega(A, n), pega(D, n); w = L // 2 - 12
    if n.endswith("_lado"): h = 250; q = [Image.new("RGB", (w, h), (133, 140, 152)) for _ in "ab"]; e = min((w - 20) / max(a.width, d.width), (h - 16) / max(a.height, d.height)); [c.paste(z.resize((int(z.width * e), int(z.height * e)), Image.LANCZOS), ((w - int(z.width * e)) // 2, (h - int(z.height * e)) // 2)) for c, z in zip(q, (a, d))]; a, d = q
    else: h = w * a.height // a.width; a, d = (z.resize((w, h), Image.LANCZOS) for z in (a, d))
    linhas.append((leg, a, d))
H = 70 + sum(l[1].height + 44 for l in linhas); o = Image.new("RGB", (L, H), (18, 17, 18)); g = ImageDraw.Draw(o); g.text((12, 14), "ANTES", font=fonte(44), fill=(150, 145, 138)); g.text((L // 2 + 6, 14), "AGORA", font=fonte(44), fill=(214, 40, 34)); y = 66
for leg, a, d in linhas: o.paste(a, (6, y)); o.paste(d, (L // 2 + 6, y)); y += a.height + 6; g.text((12, y), leg, font=fonte(26), fill=(205, 198, 186)); y += 38
o.save(S, quality=90); print(S, o.size)
