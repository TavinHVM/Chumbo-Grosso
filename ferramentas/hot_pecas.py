# ---------------------------------------------------------------- o que se mexe no hotel
porta_solta("porta_quarto", 1.12, 2.13, "tinta_porta"); porta_solta("porta_servico", 1.12, 2.13, "lata_cinza")
g = "cabine"; CH = 2.5
por("taco_g", caixa(2.5, .06, 2.5, 0), (0, -.03, 0), grupo=g); por("ferro", caixa(2.56, .14, 2.56, .01), (0, -.13, 0), grupo=g); por("madeira", caixa(2.5, .08, 2.5, .01), (0, CH + .06, 0), grupo=g); por("creme", caixa(1.9, .03, 1.9, .01), (0, CH + .005, 0), grupo=g); por("luz_globo", torno([(0, -.09), (.12, -.075), (.19, -.02), (.2, 0)], 20), (0, CH - .01, 0), grupo=g); por("latao", torno([(.19, -.02), (.23, -.02), (.23, .0), (.19, .0)], 22), (0, CH - .01, 0), grupo=g)
for x in (-1.22, 1.22):
    por("madeira", caixa(.05, .95, 2.44, .008), (x, .48, 0), grupo=g); por("madeira_escura", caixa(.07, .06, 2.46, .012), (x, .98, 0), grupo=g); [por("madeira_escura", placa(arred(-.35, .14, .35, .84, .02, 2), .02, [arred(-.28, .21, .28, .77, .02, 2)], ch=.005), (x - math.copysign(.03, x), 0, -.8 + i * .8), (0, -90 if x > 0 else 90, 0), grupo=g) for i in range(3)]
    for i in range(12): tubo("latao", [(x, 1.0, -1.18 + i * .2145), (x, CH, -1.18 + i * .2145)], .011, 6, g=g)
    tubo("latao", [(x, 1.75, -1.2), (x, 1.75, 1.2)], .012, 6, g=g); [por("latao", cano([(x, 1.36 + .13 * math.cos(a), -1.07 + i * .43 + .1 * math.sin(a)) for a in np.linspace(0, 2 * pi, 12, endpoint=False)], .007, 5, True), grupo=g) for i in range(6)]
for x in (-1.22, 1.22):
    for z in (-1.22, 1.22): por("madeira_escura", caixa(.08, CH + .1, .08, .012), (x, (CH) / 2, z), grupo=g)
# o fundo fica aberto no meio: a camera olha por ali durante a subida
for i in (0, 1, 2, 9, 10, 11): tubo("latao", [(-1.18 + i * .2145, 0, -1.22), (-1.18 + i * .2145, CH, -1.22)], .009, 5, g=g)
por("madeira_escura", caixa(2.44, .06, .05, .01), (0, .98, -1.22), grupo=g); por("madeira_escura", caixa(2.44, .1, .06, .01), (0, .05, -1.22), grupo=g)
por("latao", placa(arred(-.09, -.24, .09, .24, .03, 4), .02, ch=.005), (-1.185, 1.42, .82), (0, 90, 0), grupo=g)
for i, t in enumerate(("3", "2", "1", "P")): por("branco", aplica(torno([(0, 0), (.026, 0), (.024, .012), (0, .014)], 14), r=(90, 0, 0)), (-1.172, 1.58 - i * .1, .82), (0, 90, 0), grupo=g); por("preto", texto(t, "bebas", .035, .002, 0, 1), (-1.156, 1.58 - i * .1, .82), (0, 90, 0), grupo=g)
por("latao", caixa(.5, .2, .012, .004), (-1.18, 2.2, -.1), (0, 90, 0), grupo=g); por("preto", texto("6 PESSOAS\nOU 1 PIANO", "bebas", .075, .003, 0, 1), (-1.17, 2.2, -.1), (0, 90, 0), grupo=g)
# grade pantografica: 2 m de vao, estica e encolhe no x, presa na origem
g = "grade"
for i in range(9): por("latao" if i in (0, 8) else "ferro", caixa(.028, 2.34, .02, .004), (.02 + i * .245, 1.18, 0), grupo=g)
for k in range(3):
    for i in range(8):
        for s_ in (-1, 1): por("ferro", cano([(.02 + i * .245, .5 + k * .72 - s_ * .16, s_ * .008), (.02 + (i + 1) * .245, .5 + k * .72 + s_ * .16, s_ * .008)], .007, 5), grupo=g)
por("latao", caixa(.03, .3, .07, .01), (1.96, 1.1, 0), grupo=g)
# grade de ferro da escada
g = "grade_escada"
for i in range(12): por("ferro", caixa(.026, 2.5, .026, .004), (-1.2 + i * .218, 1.27, 0), grupo=g)
for y in (.12, 1.25, 2.48): por("ferro", caixa(2.46, .05, .04, .006), (0, y, 0), grupo=g)
for i in range(11): por("ferro", cano([(-1.09 + i * .218 + .08 * math.cos(a), 1.6 + .11 * math.sin(a), 0) for a in np.linspace(0, 2 * pi, 12, endpoint=False)], .008, 5, True), grupo=g)
por("aco", cano([(-.1 + .12 * math.cos(a), 1.12 + .16 * math.sin(a), .03) for a in np.linspace(0, 2 * pi, 14, endpoint=False)], .012, 6, True), grupo=g); por("latao", caixa(.08, .1, .04, .012), (-.1, .92, .05), grupo=g)
# portao da garagem, de enrolar
g = "portao_garagem"; n = 26; por("lata_azul", varre(denso([(2.14, 0), (-2.14, 0)], 1.0), [(.025 * abs(math.sin(i * pi / 3)), i * 3.3 / (n * 3)) for i in range(n * 3 + 1)]), grupo=g); por("lata_azul", varre(denso([(-2.14, 0), (2.14, 0)], 1.0), [(.025 * abs(math.sin(i * pi / 3)), i * 3.3 / (n * 3)) for i in range(n * 3 + 1)]), grupo=g); por("ferro", caixa(4.28, .1, .08, .01), (0, .05, 0), grupo=g)
# caminhao bau do frigorifico (frente em -x)
g = "caminhao"
por("lata_branca", caixa(6.2, 2.7, 2.45, .05, 2), (1.6, 2.35, 0), grupo=g, divide=1.2)
for l in (-1, 1): [por("lata_cinza", caixa(.05, 2.66, .03, .006), (-1.4 + i * .75, 2.35, l * 1.235), grupo=g) for i in range(9)]; por("vermelho", texto("BOI SERENO", "chango", .62, .012, 0, 2), (1.6, 2.6, l * 1.255), (0, 0 if l > 0 else 180, 0), grupo=g); por("preto", texto("FRIGORÍFICO", "bebas", .34, .012, 0, 1), (1.6, 3.2, l * 1.255), (0, 0 if l > 0 else 180, 0), grupo=g); por("preto", texto("CARNE DE QUEM CONFIA", "yellowtail", .3, .012, 0, 1), (1.6, 2.0, l * 1.255), (0, 0 if l > 0 else 180, 0), grupo=g)
por("ferro", caixa(8.6, .22, .9, .02), (.5, .82, 0), grupo=g); por("lata_v", placa([(-3.95, .55), (-1.75, .55), (-1.75, 2.75), (-3.0, 2.75), (-3.35, 1.75), (-3.9, 1.6)], 2.2, ch=.06, seg=2), (0, 0, 0), grupo=g)
for l in (-1, 1): por("preto", placa([(-2.95, 1.75), (-2.05, 1.75), (-2.05, 2.55), (-2.8, 2.55)], .02, ch=.004), (0, 0, l * 1.105), grupo=g); por("branco", torno([(0, 0), (.13, 0), (.13, .03), (.1, .05), (0, .06)], 16), (-3.95, 1.05, l * .78), (0, 0, 90), grupo=g); por("luz_vermelha", caixa(.04, .16, .3, .01), (4.72, 1.1, l * .95), grupo=g); por("ferro", caixa(.06, .4, .18, .02), (-3.1, 2.1, l * 1.3), grupo=g)
por("preto", aplica(quadro(1.9, .82), r=(0, 0, 0)), (-3.21, 2.2, 0), (-19, -90, 0), grupo=g); por("inox", caixa(.12, .22, 2.2, .04, 2), (-4.0, .62, 0), grupo=g); por("ferro", caixa(.04, .4, 1.1, .01), (-3.96, 1.1, 0), grupo=g)
for x in (-2.9, 2.2, 3.4):
    for l in (-1, 1): por("borracha", torno([(.24, 0), (.42, -.01), (.48, .03), (.48, .24), (.42, .28), (.24, .26)], 22), (x, .48, l * .82), (90 * l, 0, 0), grupo=g); por("lata_cinza", torno([(0, .16), (.08, .18), (.24, .22)], 16), (x, .48, l * .82), (90 * l, 0, 0), grupo=g)
for l in (-1, 1): por("ferro", caixa(.03, 2.4, .04, .004), (4.72, 2.3, l * .06), grupo=g); por("aco", torno([(0, -.5), (.018, -.5), (.018, .5), (0, .5)], 7), (4.75, 2.1, l * .35), grupo=g)
g = "fone"; por("preto", cano([(0, 0, 0), (.02, -.2, 0), (-.01, -.42, 0), (.01, -.6, 0)], .006, 5), grupo=g); por("preto", cano([(-.03, -.6, 0), (.03, -.63, 0), (.03, -.77, 0), (-.03, -.8, 0)], [.028, .018, .018, .028], 9), grupo=g)
g = "gancho"; por("preto", cano([(-.1, .12, 0), (-.07, .15, 0), (.07, .15, 0), (.1, .12, 0)], [.026, .017, .017, .026], 9), grupo=g)
g = "panetone"; por("vermelho", caixa(.24, .26, .24, .01), (0, .13, 0), grupo=g); por("amarelo", caixa(.245, .05, .245, .004), (0, .13, 0), grupo=g); por("creme", texto("Panetone", "yellowtail", .08, .004, 0, 1), (0, .19, .124), grupo=g); [por("amarelo", cano([(0, .26, 0), (l * .06, .31, .02), (l * .09, .27, .04), (0, .26, 0)], .006, 4), grupo=g) for l in (-1, 1)]
g = "chave"; por("latao", cano([(0, .02 * math.cos(a), .02 * math.sin(a)) for a in np.linspace(0, 2 * pi, 9, endpoint=False)], .004, 5, True), grupo=g); por("latao", caixa(.006, .07, .009, .001), (0, -.055, 0), grupo=g); por("vermelho", torno([(0, 0), (.02, .0), (.024, .015), (.024, .06), (.012, .08), (0, .082)], 9), (.012, -.12, -.022), grupo=g)
g = "livro"; por("couro", caixa(.24, .05, .32, .004), (0, .025, 0), grupo=g); por("papel", caixa(.226, .04, .326, 0), (.012, .025, 0), grupo=g)
