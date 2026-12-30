"""Refaz distribuicao/arte: o titulo do jogo no tamanho da janela, as letras em TTF (o Windows nao le woff2) e o fundo de chuva.
  python3.13 ferramentas/arte_instalador.py        precisa de pillow, numpy, fonttools e brotli"""
import pathlib, numpy as np
from PIL import Image, ImageFilter
from fontTools.ttLib import TTFont
R = pathlib.Path(__file__).resolve().parents[1]; D = R / "distribuicao" / "arte"; D.mkdir(parents=True, exist_ok=True)
t = Image.open(R / "assets/interface/titulo.png").convert("RGBA"); t = t.crop(t.getbbox()); t.resize((704, round(704 * t.height / t.width)), Image.LANCZOS).save(D / "titulo.png", optimize=True)
for n in ("maquina", "bebas"): f = TTFont(R / f"assets/fontes/{n}.woff2"); f.flavor = None; f.save(D / f"{n}.ttf")
L, A = 1520, 960; g = np.random.default_rng(1994); y, x = np.mgrid[0:A, 0:L].astype(np.float32); u, v = x / L, y / A
# um poste fora do quadro, em cima a direita, e o resto da rua no escuro
luz = 0.21 * np.exp(-((u - 1.02) ** 2 / 0.10 + (v + 0.05) ** 2 / 0.42)) + 0.012
# agua na calcada: ruido esticado de lado, que quebra o reflexo em tiras irregulares
tira = np.asarray(Image.fromarray((g.random((A // 7, 9)) * 255).astype(np.uint8)).resize((L, A), Image.BICUBIC), np.float32) / 255
reflexo = 0.16 * np.exp(-((u - 0.94) ** 2 / (0.006 + 0.02 * v))) * np.clip((v - 0.74) / 0.26, 0, 1) * np.clip(tira * 1.9 - 0.7, 0, 1)
def chuva(n, comp, forca, larg):
    c = np.zeros((A, L), np.float32)
    for a, b, k in zip(g.integers(-200, L, n), g.integers(-100, A, n), g.uniform(0.5, 1, n)):
        m = int(comp * k)
        for i in range(m):
            yy, xx = b + i, int(a - i * 0.16)
            if 0 <= yy < A and 0 <= xx < L - larg: c[yy, xx:xx + larg] = np.maximum(c[yy, xx:xx + larg], k * forca * np.sin(np.pi * i / m))
    return c
c = np.asarray(Image.fromarray((np.clip(chuva(900, 60, 0.5, 1) + chuva(140, 130, 0.9, 2), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9)), np.float32) / 255
i = luz + reflexo + c * (0.02 + luz * 1.5); i = i + g.normal(0, 0.006, i.shape); i = np.clip(i, 0, 1)[..., None] * np.array([1.0, 0.97, 0.92]) + np.array([0.012, 0.012, 0.014])
Image.fromarray((np.clip(i, 0, 1) * 255).astype(np.uint8)).save(D / "fundo.jpg", quality=90)
