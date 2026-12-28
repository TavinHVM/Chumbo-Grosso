"""Logotipo: tipo de cartaz gasto, com um tiro no O. Uso: python gerar_titulo.py <pasta das fontes ttf>"""
import sys, os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
F = sys.argv[1]; S = os.path.dirname(os.path.abspath(__file__)) + "/../assets/interface/"; r = np.random.default_rng(12)
def nuvem(w, h, f, o=5):
    a = np.zeros((h, w), np.float32); s = 1.
    for _ in range(o): a += s * cv2.resize(r.random((max(2, f * h // w + 1), f + 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); s *= .55; f *= 2
    return (a - a.min()) / np.ptp(a)
W, H = 1500, 900; im = Image.new("L", (W, H), 0); furos = []
for t, y, alt in (("CHUMBO", 40, 350), ("GROSSO", 430, 400)):
    f = ImageFont.truetype(f"{F}/bebas.ttf", 700); l = Image.new("L", (3200, 800), 0); d = ImageDraw.Draw(l); x = 40; caixas = []
    for c in t: d.text((x, 0), c, font=f, fill=255); w = d.textlength(c, font=f); caixas.append((x, x + w)); x += w + 10
    b = l.getbbox(); k = (W - 80) / (b[2] - b[0]); im.paste(l.crop(b).resize((W - 80, alt), Image.LANCZOS), (40, y))
    for c, (a, z) in zip(t, caixas):
        if c == "O": furos.append((40 + ((a + z) / 2 - b[0]) * k, y + alt / 2))
a = np.asarray(im).astype(np.float32) / 255
# borda comida e tinta falhada, como cartaz lambe-lambe
dist = cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5); n1, n2, n3 = nuvem(W, H, 160, 3), nuvem(W, H, 14), nuvem(W, H, 420, 2)
a = np.clip((dist - 1.5 - 5.5 * np.clip(n1 * 1.5 - .55, 0, 1)) / 1.3, 0, 1); falha = np.clip((n2 * .72 + n3 * .42 - .67) * 12, 0, 1); a *= 1 - .92 * falha
risc = np.zeros((H, W), np.uint8)
for _ in range(60): x, y, g, L = r.integers(W), r.integers(H), r.normal(.2, .35), r.integers(60, 420); cv2.line(risc, (int(x), int(y)), (int(x + L * math.cos(g)), int(y + L * math.sin(g))), int(r.integers(90, 255)), 1, cv2.LINE_AA)
a *= 1 - .8 * risc / 255.
cor = np.ones((H, W, 3), np.float32) * np.array([.80, .87, .90]) * (.80 + .26 * nuvem(W, H, 8))[..., None]
# tiro no O do meio
cx, cy = furos[0]; yy, xx = np.mgrid[0:H, 0:W]; ang = np.arctan2(yy - cy, xx - cx); rd = np.hypot(xx - cx, yy - cy); 
for (cx, cy), R in ((furos[1][:2], 1.0),): pass
# chumbo amassado dentro do O de CHUMBO
R = 74; q = rd / (R * (1 + .05 * np.sin(ang * 5 + 1) + .035 * np.sin(ang * 9) + .02 * np.sin(ang * 17))); disco = np.clip((1 - q) * R / 1.5, 0, 1); h_ = np.sqrt(np.clip(1 - q ** 2.6, 0, 1)) * 22 + 7 * nuvem(W, H, 60, 4) * (q < 1); h_ -= 10 * np.exp(-((q - .5) / .06) ** 2); gx, gy = cv2.Sobel(h_.astype(np.float32), 5, 1, 0) / 4, cv2.Sobel(h_.astype(np.float32), 5, 0, 1) / 4; nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); L = np.clip((gx * .55 + gy * .65 + .55) * nz, 0, 1); met = .08 + .62 * L ** 1.5 + .5 * np.clip(L - .82, 0, 1) * 3
cor = cor * (1 - disco[..., None]) + np.stack([met * 1.02, met, met * .97], -1) * disco[..., None]; al = np.maximum(a, disco)
cv2.imwrite(S + "titulo.png", np.dstack([np.clip(cor, 0, 1) * 255, al * 255]).astype(np.uint8))
