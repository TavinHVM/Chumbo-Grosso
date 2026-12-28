"""Placas, papeis e panos do Frigorifico Boi Sereno (desenho proprio). Uso: python fri_figuras.py <pasta das fontes>"""
import sys, os, ast, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = sys.argv[1]; AQUI = os.path.dirname(os.path.abspath(__file__)); S = AQUI + "/../assets/cenario/tex"; rng = np.random.default_rng(44)
for no in ast.parse(open(AQUI + "/gerar_placas.py").read()).body:
    if isinstance(no, ast.FunctionDef) and no.name in ("fonte", "h", "nuvem", "velho", "salvar", "centro"): exec(compile(ast.Module([no], []), "p", "exec"))
def tela(w, h_, c): im = Image.new("RGB", (w, h_), h(c)); return im, ImageDraw.Draw(im)
def boi(d, x, y, s, corpo, linha, claro):
    """cabeca de boi de frente, olho fechado, sorrindo"""
    e = lambda a, b, r1, r2, c, **k: d.ellipse([x + (a - r1) * s, y + (b - r2) * s, x + (a + r1) * s, y + (b + r2) * s], fill=c, **k); L = max(2, int(.035 * s))
    for l in (-1, 1):
        p = [(x + l * s * (.42 + .5 * math.sin(t * 1.5)), y - s * (.52 + .62 * (1 - math.cos(t * 1.5)))) for t in np.linspace(0, 1, 12)]
        for i in range(11): d.line([p[i], p[i + 1]], fill=claro, width=int(s * (.17 - .012 * i))); d.ellipse([p[i][0] - s * (.085 - .006 * i), p[i][1] - s * (.085 - .006 * i), p[i][0] + s * (.085 - .006 * i), p[i][1] + s * (.085 - .006 * i)], fill=claro)
        q = [(x + l * s * a, y + s * b) for a, b in ((.45, -.42), (.98, -.5), (1.08, -.28), (.78, -.12), (.46, -.18))]; d.polygon(q, fill=corpo); d.line(q + q[:1], fill=linha, width=L)
    d.polygon([(x - .52 * s, y - .5 * s), (x + .52 * s, y - .5 * s), (x + .4 * s, y + .45 * s), (x - .4 * s, y + .45 * s)], fill=corpo); e(0, -.5, .52, .26, corpo)
    d.polygon([(x - .13 * s, y - .74 * s), (x + .13 * s, y - .74 * s), (x + .1 * s, y + .2 * s), (x - .1 * s, y + .2 * s)], fill=claro)
    e(0, .52, .5, .3, claro)
    for l in (-1, 1):
        d.arc([x + (l * .28 - .15) * s, y - .28 * s, x + (l * .28 + .15) * s, y - .02 * s], 10, 170, fill=linha, width=L + 2); e(l * .2, .43, .06, .045, linha)
    d.arc([x - .3 * s, y + .38 * s, x + .3 * s, y + .74 * s], 15, 165, fill=linha, width=L + 1)
# letreiro da fachada, aceso por dentro
W, H = 2048, 560; im, d = tela(W, H, "d9ccac"); d.rectangle([0, 0, W, H], fill=h("d9ccac")); d.rectangle([18, 18, W - 18, H - 18], outline=h("7a1812"), width=14)
boi(d, 260, 300, 185, h("5a3524"), h("20100a"), h("efe4cc")); d.text((520, 60), "FRIGORÍFICO", font=fonte("bebas", 150), fill=h("7a1812")); d.text((505, 215), "Boi Sereno", font=fonte("shrikhand", 240), fill=h("7a1812"))
a = np.asarray(im).astype(np.float32); g = nuvem(W, H, 5, 4)[..., None]; a *= .62 + .62 * g; a[:, 1500:1780] *= .34 + .1 * rng.random((1, 280, 1)); im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); salvar("fri_placa", im)
# lateral do bau
W, H = 1536, 640; im, d = tela(W, H, "c4c0b2"); d.rectangle([0, 470, W, 520], fill=h("7a1812")); d.rectangle([0, 534, W, 546], fill=h("7a1812"))
boi(d, 250, 260, 150, h("5a3524"), h("20100a"), h("efe4cc")); d.text((470, 40), "FRIGORÍFICO", font=fonte("bebas", 120), fill=h("3a1a14")); d.text((458, 160), "Boi Sereno", font=fonte("shrikhand", 168), fill=h("7a1812")); d.text((474, 400), "TRINDADE  GOIÁS     CARNE QUE DESCANSOU", font=fonte("bebas", 48), fill=h("3a1a14"))
salvar("fri_bau", velho(im, .5, .45, 0, .4))
# caixa de papelao impressa
W, H = 768, 512; im, d = tela(W, H, "a07a4c"); boi(d, 150, 250, 92, h("6b3a26"), h("2a140c"), h("c9a878")); d.text((290, 90), "BOI SERENO", font=fonte("bebas", 116), fill=h("6a1a12")); d.text((292, 215), "CARNE BOVINA CONGELADA", font=fonte("bebas", 48), fill=h("3a1a10")); d.text((292, 280), "MANTER A 25 GRAUS NEGATIVOS\n27 KG LÍQUIDO", font=fonte("maquina", 25), fill=h("3a1a10"), spacing=10); d.rectangle([30, 420, W - 30, 428], fill=h("6a1a12")); d.text((40, 440), "SIF 0471     ESTE LADO PRA CIMA", font=fonte("bebas", 40), fill=h("3a1a10")); salvar("fri_caixa", velho(im, .35, .4, 0, .2))
# placa do degelo
W, H = 900, 1100; im, d = tela(W, H, "d9d4c2"); d.rectangle([16, 16, W - 16, H - 16], outline=h("1c1a18"), width=8); d.rectangle([16, 16, W - 16, 210], fill=h("1c1a18")); centro(d, (W / 2, 115), "DEGELO  CÂMARA 3", fonte("bebas", 130), h("e8dfc6"))
for i, (c, t, s) in enumerate((("1f4f8a", "FECHAR LÍQUIDO", "registro azul"), ("3a7a4a", "ESPERAR O PONTEIRO ZERAR", "verde fica aberto. Não mexer"), ("9a1a14", "ABRIR GÁS QUENTE", "registro vermelho"))):
    y = 250 + i * 235; d.ellipse([50, y, 220, y + 170], fill=h(c)); centro(d, (135, y + 85), str(i + 1), fonte("bebas", 150), h("efe8d4")); f = 84
    while d.textlength(t, font=fonte("bebas", f)) > W - 290: f -= 2
    d.text((250, y + 22), t, font=fonte("bebas", f), fill=h("1c1a18")); d.text((252, y + 118), s, font=fonte("maquina", 32), fill=h("4a443a"))
centro(d, (W / 2, 985), "FORA DE ORDEM TOCA A SIRENE", fonte("bebas", 62), h("9a1a14")); centro(d, (W / 2, 1045), "e o Valdívio desce", fonte("yellowtail", 42), h("1f3f7a")); salvar("fri_degelo", velho(im, .3, .35, .1, .3))
# quadro de avisos do vestiario
W, H = 1536, 900; im, d = tela(W, H, "7d5f3e"); a = np.asarray(im).astype(np.float32); a *= (.75 + .5 * nuvem(W, H, 220, 3))[..., None]; im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
def papel(x, y, w, hh, g, faz, c="ddd5bd"):
    global im, d
    p = Image.new("RGB", (w, hh), h(c)); faz(ImageDraw.Draw(p), w, hh); p = p.convert("RGBA").rotate(g, expand=True, resample=Image.BICUBIC); s = Image.new("RGBA", p.size, (0, 0, 0, 0)); s.putalpha(p.getchannel("A").point(lambda v: int(v * .5)).filter(ImageFilter.GaussianBlur(6))); im.paste(s, (x + 7, y + 9), s); im.paste(p, (x, y), p); d = ImageDraw.Draw(im); d.ellipse([x + p.width / 2 - 9, y + 12, x + p.width / 2 + 9, y + 30], fill=h("a3160f"))
def acidente(q, w, hh):
    q.rectangle([0, 0, w, 90], fill=h("2f5a3a")); centro(q, (w / 2, 45), "ESTAMOS HÁ", fonte("bebas", 74), h("efe8d4")); q.text((w / 2 - 120, 96), "11", font=fonte("bebas", 260), fill=h("6a665c")); centro(q, (w / 2, 215), "4", fonte("yellowtail", 290), h("a3160f")); centro(q, (w / 2, 385), "DIAS SEM ACIDENTE", fonte("bebas", 74), h("1c1a18"))
def amigo(q, w, hh):
    centro(q, (w / 2, 46), "Amigo secreto", fonte("yellowtail", 62), h("a3160f")); [q.text((26, 100 + i * 43), t, font=fonte("maquina", 25), fill=h("1f2f6a")) for i, t in enumerate(("Moacir: qualquer coisa", "Garapa: não quer panetone", "Boleto: aceita", "Tia Zefa: pano de prato", "Dr. Valdívio: já tem"))]
def escala(q, w, hh):
    q.text((20, 14), "ESCALA  TURNO DA NOITE  DEZ/94", font=fonte("bebas", 40), fill=h("1c1a18"))
    for i in range(9): q.line([(20, 70 + i * 36), (w - 20, 70 + i * 36)], fill=h("6a6250"), width=2)
    for i in range(8): q.line([(20 + i * (w - 40) / 7, 70), (20 + i * (w - 40) / 7, 358)], fill=h("6a6250"), width=2)
    for i in range(8):
        for j in range(7):
            if rng.random() < .6: q.text((30 + j * (w - 40) / 7, 76 + i * 36), rng.choice(["A", "B", "F", "22h"]), font=fonte("maquina", 22), fill=h("2a2f5a"))
papel(60, 70, 470, 440, 2, acidente); papel(620, 50, 440, 340, -3, amigo); papel(570, 470, 640, 380, 1, escala, "cfc7ae"); papel(1110, 90, 340, 260, -4, lambda q, w, hh: (centro(q, (w / 2, 60), "VENDO CONSÓRCIO", fonte("bebas", 48), h("1c1a18")), centro(q, (w / 2, 150), "17 parcelas pagas\nnunca sorteou\nfalar c/ Boleto", fonte("maquina", 26), h("2a2f5a"))), "d9c48a"); papel(90, 580, 400, 230, -2, lambda q, w, hh: (centro(q, (w / 2, 60), "QUEM PEGOU MINHA", fonte("bebas", 46), h("1c1a18")), centro(q, (w / 2, 120), "MARMITA", fonte("bebas", 80), h("a3160f")), centro(q, (w / 2, 190), "eu sei quem foi", fonte("yellowtail", 38), h("1f2f6a"))))
papel(1260, 420, 200, 400, 3, lambda q, w, hh: [q.text((20, 20 + i * 40), f"{i + 1}. ____", font=fonte("maquina", 24), fill=h("4a443a")) for i in range(9)], "c9c0a6"); salvar("fri_avisos", velho(im, .2, .1, 0, .2))
# diploma sem faculdade
W, H = 1000, 720; im, d = tela(W, H, "e2d6b4"); [d.rectangle([k, k, W - k, H - k], outline=h("7a5a24"), width=3) for k in (22, 34, 40)]; centro(d, (W / 2, 120), "DIPLOMA", fonte("chango", 96), h("5a1a12")); centro(d, (W / 2, 220), "A Faculdade de", fonte("maquina", 32), h("2a221a")); d.line([(220, 300), (780, 300)], fill=h("2a221a"), width=3); centro(d, (W / 2, 360), "confere a", fonte("maquina", 30), h("2a221a")); centro(d, (W / 2, 430), "Valdívio Peixoto", fonte("yellowtail", 88), h("1f2f5a")); centro(d, (W / 2, 520), "o título de", fonte("maquina", 30), h("2a221a")); centro(d, (W / 2, 580), "DOUTOR", fonte("bebas", 96), h("5a1a12")); d.ellipse([790, 540, 910, 660], fill=h("9a7a2a"), outline=h("5a4414"), width=5); d.line([(140, 640), (400, 640)], fill=h("2a221a"), width=2); salvar("fri_diploma", velho(im, .25, .3, 0, .2))
# cartaz dos cortes do boi
W, H = 1100, 760; im, d = tela(W, H, "d6c9a4"); centro(d, (W / 2, 62), "CONHEÇA O SEU BOI", fonte("bowlby-one", 62), h("6a1a12"))
corpo = [(150, 250), (240, 215), (420, 200), (640, 205), (850, 195), (930, 240), (950, 380), (925, 440), (915, 640), (860, 640), (850, 470), (760, 440), (520, 470), (360, 450), (345, 640), (290, 640), (285, 440), (215, 400), (165, 350), (90, 360), (70, 310), (110, 270)]
d.polygon(corpo, fill=h("8a4a34")); d.line(corpo + corpo[:1], fill=h("2a140c"), width=7, joint="curve"); d.line([(150, 250), (120, 190)], fill=h("2a140c"), width=9); d.line([(945, 250), (985, 420)], fill=h("2a140c"), width=8)
for x0, y0, x1, y1 in ((250, 214, 285, 440), (400, 202, 380, 455), (560, 203, 560, 465), (720, 200, 740, 440), (285, 330, 740, 320), (740, 330, 945, 330), (850, 200, 850, 460)): d.line([(x0, y0), (x1, y1)], fill=h("e8dcbc"), width=5)
for t, x, y in (("PESCOÇO", 205, 300), ("ACÉM", 335, 265), ("PEITO", 325, 385), ("COSTELA", 470, 390), ("CONTRA", 480, 262), ("FILÉ", 640, 262), ("FRALDA", 640, 385), ("ALCATRA", 790, 265), ("PATINHO", 790, 385), ("LAGARTO", 900, 285), ("MÚSCULO", 315, 545)): centro(d, (x, y), t, fonte("bebas", 30), h("f0e6c8"))
centro(d, (W / 2, 705), "do boi só se perde o berro", fonte("yellowtail", 52), h("1f3f2f")); salvar("fri_cortes", velho(im, .5, .5, .05, .5))
# aviso de higiene
W, H = 1200, 420; im, d = tela(W, H, "d9d9cc"); d.rectangle([0, 0, W, 118], fill=h("1f4f6a")); centro(d, (W / 2, 66), "ÁREA LIMPA", fonte("bebas", 92), h("e8e4d4")); centro(d, (W / 2, 185), "BOTA   TOUCA   AVENTAL", fonte("bebas", 92), h("1c1a18")); centro(d, (W / 2, 285), "LAVE A MÃO ATÉ O COTOVELO", fonte("bebas", 78), h("1f4f6a")); centro(d, (W / 2, 370), "quem pisa sujo limpa o frigorífico inteiro. Ass: Gerência", fonte("maquina", 28), h("4a443a")); salvar("fri_higiene", velho(im, .35, .4, .05, .3))
# lousa de producao
W, H = 1024, 700; im, d = tela(W, H, "1a211d"); d.text((50, 30), "PRODUÇÃO  15/12", font=fonte("bebas", 78), fill=h("e6e0cf"))
for i, (a, b, c) in enumerate((("DIANTEIRO", "212", "ok"), ("TRASEIRO", "208", "ok"), ("MIÚDO", "96 cx", "ok"), ("CÂMARA 3", "44", "não perguntar"), ("CAMINHÃO 7", "1 volume", "vivo"))): y = 150 + i * 98; d.text((50, y), a, font=fonte("bebas", 62), fill=h("d9d2bd")); d.text((420, y), b, font=fonte("maquina", 50), fill=h("e7c14e")); d.text((680, y + 6), c, font=fonte("yellowtail", 58), fill=h("d8d4c4" if i < 3 else "e08a7a"))
salvar("fri_lousa", velho(im, .3, .7, 0, .3))
# mostradores: pressao (verde a vermelho) e termometro da camara
def mostrador(nome, titulo, marcas, zonas):
    W = 512; im, d = tela(W, W, "101010"); d.ellipse([6, 6, W - 6, W - 6], fill=h("e4ddc8"), outline=h("2a2a2a"), width=10)
    for a0, a1, c in zonas: d.arc([46, 46, W - 46, W - 46], a0, a1, fill=h(c), width=26)
    for i, t in enumerate(marcas):
        a = math.radians(135 + 270 * i / (len(marcas) - 1)); c, s = math.cos(a), math.sin(a); d.line([(256 + 176 * c, 256 + 176 * s), (256 + 214 * c, 256 + 214 * s)], fill=h("141414"), width=8); centro(d, (256 + 136 * c, 256 + 136 * s), t, fonte("bebas", 50), h("141414"))
    for i in range(41): a = math.radians(135 + 270 * i / 40); c, s = math.cos(a), math.sin(a); d.line([(256 + 194 * c, 256 + 194 * s), (256 + 212 * c, 256 + 212 * s)], fill=h("141414"), width=3)
    centro(d, (256, 330), titulo, fonte("bebas", 38), h("5a1a12")); salvar(nome, im)
mostrador("fri_manometro", "KG/CM²", ("0", "4", "8", "12", "16"), ((135, 160, "2f7a3a"), (330, 405, "a3160f"))); mostrador("fri_termometro", "CÂMARA 3", ("-40", "-30", "-20", "-10", "0", "10"), ((135, 345, "3a6a9a"), (345, 405, "c07a2a")))
# pano de algodao da carcaca: trama, dobra e mancha
W, H = 1024, 1024; y, x = np.mgrid[0:H, 0:W].astype(np.float32); tr = .5 + .5 * np.sin(x * math.pi / 2.5) * np.sin(y * math.pi / 2.5); g = nuvem(W, H, 6, 5); a = np.ones((H, W, 3), np.float32) * np.array(h("cbbfa6"), np.float32); a *= (.80 + .1 * tr + .25 * g)[..., None]
dob = sum(np.exp(-((x - x0 + 26 * np.sin(y / 170 + i)) / 13) ** 2) for i, x0 in enumerate((90, 240, 420, 560, 730, 900))); a *= (1 - .2 * dob)[..., None]
m = np.clip((nuvem(W, H, 5, 5) + .55 * (y / H) ** 2 - .78) * 3.2, 0, 1); borda = np.clip(1 - np.abs(m - .32) * 5, 0, 1); a = a * (1 - .62 * m[..., None]) + np.array(h("6e4c38"), np.float32) * (.62 * m)[..., None]; a *= (1 - .22 * borda)[..., None]
for yy in (70, 330, 610, 880): a[yy:yy + 7] *= .62    # amarra de barbante
a *= np.array([.80, .77, .72]); salvar("fri_pano", Image.fromarray(a.clip(0, 255).astype(np.uint8)))
# porta de armario: nome em fita crepe
W, H = 768, 192; im, d = tela(W, H, "4a5a58")
for i, t in enumerate(("GARAPA", "BOLETO", "MOACIR", "TIA ZEFA")): d.rectangle([12 + i * 192, 50, 180 + i * 192, 130], fill=h("cfc39c")); centro(d, (96 + i * 192, 92), t, fonte("maquina", 32), h("1f2f5a"))
salvar("fri_nomes", velho(im, .3, .4, 0, .2))
