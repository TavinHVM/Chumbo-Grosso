"""Painel pintado e mapa da linha da Estacao (desenho proprio). Uso: python gerar_placas_2.py <pasta das fontes>"""
import sys, os, ast
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = sys.argv[1]; AQUI = os.path.dirname(os.path.abspath(__file__)); S = AQUI + "/../assets/cenario/tex"; rng = np.random.default_rng(17)
for no in ast.parse(open(AQUI + "/gerar_placas.py").read()).body:
    if isinstance(no, ast.FunctionDef) and no.name in ("fonte", "h", "nuvem", "velho", "salvar", "centro"): exec(compile(ast.Module([no], []), "p", "exec"))
# painel: cerrado, trem e gente chegando, em planos chapados de tinta gasta
W, H = 2048, 640; im = Image.new("RGB", (W, H), h("b59a6a")); d = ImageDraw.Draw(im)
for i in range(9): d.rectangle([0, i * 34, W, i * 34 + 34], fill=tuple(int(a + (b - a) * i / 8) for a, b in zip(h("8c8a74"), h("cfa865"))))
d.ellipse([1380, 60, 1580, 260], fill=h("a9452a"))
for k, (c, y0, a) in enumerate((("7d7a5a", 300, 26), ("64664a", 350, 34), ("8a6a3e", 410, 18))): d.polygon([(0, H)] + [(x, y0 + a * np.sin(x / 190. + k * 2) + a * .5 * np.sin(x / 77. + k)) for x in range(0, W + 20, 20)] + [(W, H)], fill=h(c))
def pau(x, y, s, cor):   # arvore torta do cerrado
    p = [(x, y)]; a = -1.57
    for i in range(7): a += rng.normal(0, .5); a = np.clip(a, -2.4, -.7); p.append((p[-1][0] + s * .16 * np.cos(a), p[-1][1] + s * .16 * np.sin(a)))
    for i in range(6): d.line([p[i], p[i + 1]], fill=cor, width=max(3, int(s * .07 * (1 - i / 8))))
    for i in (3, 5, 6):
        for _ in range(3): q = (p[i][0] + rng.normal(0, s * .22), p[i][1] - s * .1 + rng.normal(0, s * .12)); d.line([p[i], q], fill=cor, width=3); d.ellipse([q[0] - s * .2, q[1] - s * .1, q[0] + s * .2, q[1] + s * .1], fill=h("4d5638"))
for x, y, s in ((120, 470, 170), (330, 440, 120), (1760, 470, 190), (1960, 450, 130), (1250, 430, 110)): pau(x, y, s, h("3a2a1c"))
d.rectangle([0, 498, W, 506], fill=h("3a2f28")); [d.rectangle([x, 506, x + 26, 514], fill=h("3a2f28")) for x in range(0, W, 48)]
d.rectangle([560, 380, 780, 470], fill=h("2c2a2c")); d.rectangle([780, 350, 880, 480], fill=h("6e2a1c")); d.rectangle([800, 366, 860, 410], fill=h("d9b56a")); d.rectangle([590, 336, 620, 384], fill=h("2c2a2c")); d.rectangle([690, 356, 720, 384], fill=h("2c2a2c")); d.polygon([(520, 498), (560, 440), (560, 498)], fill=h("2c2a2c"))
[d.ellipse([x, 440, x + 58, 498], fill=h("1c1a1c"), outline=h("a9452a"), width=5) for x in (566, 636, 706, 806)]
for i in range(9): d.ellipse([600 + i * 46 - 30 - i * 8, 300 - i * 20 - 26 - i * 5, 600 + i * 46 + 34 + i * 10, 300 - i * 20 + 30 + i * 5], fill=h("cfc7b2") if i % 2 else h("bdb49c"))
for k in range(3): x = 900 + k * 330; d.rectangle([x, 380, x + 300, 480], fill=h(("6e2a1c", "7d5a34", "6e2a1c")[k])); [d.rectangle([x + 18 + j * 56, 398, x + 54 + j * 56, 436], fill=h("d9b56a")) for j in range(5)]; [d.ellipse([x + q, 456, x + q + 42, 498], fill=h("1c1a1c")) for q in (24, 72, 190, 236)]
for i in range(15):     # os que chegam, de chapeu, com enxada e trouxa
    x = 60 + i * 136 + rng.integers(-24, 24); s = 1 + .12 * rng.random(); c = h(("4a3526", "38424a", "6e4a2c", "2e2c2e")[i % 4]); y = 628
    d.polygon([(x - 26 * s, y), (x - 20 * s, y - 88 * s), (x + 20 * s, y - 88 * s), (x + 26 * s, y)], fill=c); d.ellipse([x - 13 * s, y - 116 * s, x + 13 * s, y - 86 * s], fill=h("7a5236")); d.ellipse([x - 27 * s, y - 116 * s, x + 27 * s, y - 104 * s], fill=h("c9a868")); d.ellipse([x - 14 * s, y - 126 * s, x + 14 * s, y - 104 * s], fill=h("c9a868"))
    if i % 3 == 0: d.line([(x + 22 * s, y - 20), (x + 48 * s, y - 150 * s)], fill=h("3a2a1c"), width=6); d.rectangle([x + 40 * s, y - 158 * s, x + 74 * s, y - 146 * s], fill=h("4a4a4a"))
    if i % 4 == 1: d.ellipse([x + 14 * s, y - 88 * s, x + 56 * s, y - 50 * s], fill=h("b7ab90"))
a = np.asarray(velho(im, .55, .5, .0, .2)).astype(np.float32); m = nuvem(W, H, 7); m = np.clip((m - .66) * 26, 0, 1)[..., None]; a = a * (1 - m) + np.array(h("9d9482")) * (.7 + .4 * nuvem(W, H, 60, 3)[..., None]) * m
im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); salvar("mural", im)
# mapa da linha
W, H = 1200, 800; im = Image.new("RGB", (W, H), h("d8caa2")); d = ImageDraw.Draw(im); d.rectangle([24, 24, W - 24, H - 24], outline=h("4a3a28"), width=5); d.rectangle([36, 36, W - 36, H - 36], outline=h("4a3a28"), width=2)
for k in range(7): d.line([(40 + x, 120 + k * 95 + 26 * np.sin(x / 90. + k * 1.3) + 12 * np.sin(x / 37. + k)) for x in range(0, W - 80, 12)], fill=h("9fb0a4"), width=3)
E_ = [("GOIÂNIA", 190, 170), ("SENADOR CANEDO", 290, 215), ("BONFINÓPOLIS", 390, 225), ("LEOPOLDO DE BULHÕES", 510, 290), ("VIANÓPOLIS", 610, 370), ("PIRES DO RIO", 740, 450), ("IPAMERI", 850, 530), ("GOIANDIRA", 930, 610), ("ARAGUARI", 1030, 700)]
d.line([(x, y) for _, x, y in E_], fill=h("8c1a14"), width=9, joint="curve"); d.line([(510, 290), (470, 190), (520, 100)], fill=h("8c1a14"), width=5); d.text((534, 84), "ANÁPOLIS", font=fonte("bebas", 30), fill=h("2a2018"))
for t, x, y in E_: d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=h("efe6cc"), outline=h("2a2018"), width=4); d.text((x + 20, y - 34 if t != "BONFINÓPOLIS" else y + 6), t, font=fonte("bebas", 32), fill=h("2a2018"))
centro(d, (260, 640), "REDE FERROVIÁRIA\nLINHA TRONCO", fonte("bebas", 54), h("4a3a28")); centro(d, (260, 725), "1958", fonte("bebas", 38), h("8c1a14")); d.line([(960, 90), (1010, 130)], fill=h("c02018"), width=7); d.line([(1010, 90), (960, 130)], fill=h("c02018"), width=7); d.ellipse([155, 135, 225, 205], outline=h("c02018"), width=7)
salvar("mapa", velho(im, .4, .5, .0, .35))
# carimbo de caixote: tinta vermelha gasta, com fundo transparente
W, H = 768, 384; m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
d.rounded_rectangle([14, 14, W - 14, H - 14], 26, outline=255, width=9); d.text((W / 2, 128), "Tamanduá", font=fonte("shrikhand", 128), fill=255, anchor="mm"); d.text((W / 2, 236), "CERVEJARIA  GOIÂNIA", font=fonte("bebas", 62), fill=255, anchor="mm"); d.text((W / 2, 310), "24 GARRAFAS   ESTE LADO PRA CIMA", font=fonte("bebas", 46), fill=255, anchor="mm")
a = np.asarray(m).astype(np.float32) / 255; g = nuvem(W, H, 40, 4) * .6 + nuvem(W, H, 9, 3) * .5; a *= np.clip((.72 - g) * 9 + .5, 0, 1)
c = np.zeros((H, W, 4), np.uint8); c[..., :3] = (np.array([120, 22, 16]) * (.7 + .5 * nuvem(W, H, 30, 3)[..., None])).clip(0, 255); c[..., 3] = (a * 255).astype(np.uint8); Image.fromarray(c).save(f"{S}/carimbo.png")

# duas paginas de jornal: capa e classificados
W, H = 1024, 720; im = Image.new("RGB", (W, H), h("b9b19a")); d = ImageDraw.Draw(im); pt = h("26221e")
def coluna(x, y, w, y1, t=9):
    while y < y1: d.line([(x, y), (x + w * (1 if rng.random() > .14 else .3 + .6 * rng.random()), y)], fill=h(("4a453d", "5a544a")[rng.integers(2)]), width=3); y += t
def foto(x, y, w, hh): a = (nuvem(w, hh, 4, 5) * 150 + 30).astype(np.uint8); im.paste(Image.fromarray(a).convert("RGB"), (x, y)); d.rectangle([x, y, x + w, y + hh], outline=pt)
centro(d, (256, 42), "Folha do Cerrado", fonte("shrikhand", 54), pt); d.line([(16, 78), (496, 78)], fill=pt, width=3); d.text((18, 82), "GOIÂNIA, QUINTA, 15 DE DEZEMBRO DE 1994", font=fonte("bebas", 17), fill=pt); d.text((430, 82), "R$ 0,50", font=fonte("bebas", 17), fill=pt); d.line([(16, 104), (496, 104)], fill=pt, width=2)
d.multiline_text((18, 110), "CARGA SOME E\nNINGUÉM VIU", font=fonte("bebas", 84), fill=pt, spacing=2); foto(18, 296, 304, 200); coluna(336, 298, 156, 498); d.text((18, 506), "TREM NÃO VOLTA, DIZ REDE", font=fonte("bebas", 38), fill=pt); [coluna(18 + i * 162, 556, 150, 702) for i in range(3)]
x0 = 528; centro(d, (768, 34), "CLASSIFICADOS", fonte("bebas", 52), pt); d.line([(x0, 62), (1008, 62)], fill=pt, width=3)
for i in range(3):
    y = 72
    while y < 690: hh = int(50 + rng.random() * 90); d.rectangle([x0 + i * 162, y, x0 + i * 162 + 152, min(y + hh, 706)], outline=h("5a544a")); d.text((x0 + i * 162 + 6, y + 3), ("VENDO FREEZER", "COMPRO OURO", "ALUGA-SE QUARTO", "PROCURA-SE", "FRETES E CARRETOS", "VENDO SEDÃ 86", "CONSÓRCIO")[rng.integers(7)], font=fonte("bebas", 24), fill=pt); coluna(x0 + i * 162 + 7, y + 34, 136, min(y + hh - 6, 700), 8); y += hh + 8
im = velho(im, .5, .1, 0, .1); salvar("jornal", im)
