# ---------------------------------------------------------------- coisas que se mexem: cada grupo vira uma peca
def mesa(g, mat):
    por(mat, placa(arred(-.36, -.36, .36, .36, .07, 6), .022, ch=.009, seg=2), (0, .725, 0), (-90, 0, 0), grupo=g); por(mat, varre([(x, z) for x, z in arred(-.35, -.35, .35, .35, .07, 6)][::-1], [(0, .69), (.006, .69), (.006, .72), (0, .72)], True), grupo=g); por("fig_tamandua", quadro(.5, .5), (0, .7375, 0), (-90, 0, 0), grupo=g)
    for x in (-.31, .31):
        tubo(mat, [(x, .71, -.27), (x, .02, .28)], .012, 7, g=g); tubo(mat, [(x * .94, .71, .27), (x * .94, .02, -.28)], .012, 7, g=g); por("latao", torno([(0, 0), (.016, 0), (0, .006)], 8), (x * 1.04, .365, 0), (0, 0, 90 if x < 0 else -90), grupo=g)
    for z in (-.28, .28): tubo(mat, [(-.31, .03, z), (.31, .03, z)], .011, 7, g=g)
    for x in (-.31, .31):
        for z in (-.28, .28): por("borracha", torno([(0, 0), (.017, 0), (.017, .035), (0, .035)], 8), (x, 0, z), grupo=g)
def cadeira(g, mat):
    ass = suave([(-.2, -.18), (.2, -.18), (.215, .05), (.19, .2), (-.19, .2), (-.215, .05)], 4, True); V, F, _ = grade(placa(ass, .014, ch=.005), .09); V = V.copy(); V[:, 2] += .05 * (V[:, 0] ** 2 + (V[:, 1]) ** 2) / .04 - .02; por(mat, (V, F, None), (0, .45, 0), (-90, 0, 0), grupo=g)
    enc = arred(-.2, 0, .2, .2, .07, 6); V, F, _ = grade(placa(enc, .012, [arred(-.12, .05, .12, .075, .012, 3), arred(-.12, .12, .12, .145, .012, 3)], ch=.004), .06); V = V.copy(); V[:, 2] -= .05 * (V[:, 0] / .2) ** 2 * -1; por(mat, (V, F, None), (0, .66, -.27), (-9, 0, 0), grupo=g)
    for x in (-.205, .205): tubo(mat, [(x, .87, -.255), (x, .66, -.225), (x, .42, -.08), (x, .015, .23)], .0115, 7, g=g, suaviza=4); tubo(mat, [(x * .93, .44, .15), (x * .93, .015, -.27)], .0115, 7, g=g); [por("borracha", torno([(0, 0), (.017, 0), (.017, .03), (0, .03)], 8), (x * (1 if z > 0 else .93), 0, z), grupo=g) for z in (.235, -.275)]
    for z in (.2, -.24): tubo(mat, [(-.2, .06, z), (.2, .06, z)], .009, 6, g=g)
for n, mt in (("a", "lata_a"), ("v", "lata_v")): mesa("mesa_" + n, mt); cadeira("cadeira_" + n, mt)
g = "banqueta"
gira("couro", [(0, .7), (.15, .7), (.17, .715), (.175, .74), (.165, .765), (.13, .78), (0, .775)], (0, 0, 0), 24, g=g); gira("inox", [(.17, .7), (.18, .705), (.18, .725), (.17, .73)], (0, 0, 0), 24, g=g); gira("inox", [(0, 0), (.19, 0), (.19, .012), (.1, .035), (.03, .06), (.026, .7), (0, .7)], (0, 0, 0), 20, g=g)
tubo("inox", [(.13 * math.cos(a), .27, .13 * math.sin(a)) for a in np.linspace(0, 2 * pi, 20, endpoint=False)], .01, 6, g=g, fechado=True); [tubo("inox", [(0, .27, 0), (.13 * math.cos(a), .27, .13 * math.sin(a))], .007, 5, g=g) for a in (0, 2.1, 4.2)]
# garrafas: cerveja, cachaça, licor quadrado, garrafao, conhaque
FORMAS = {"cerveja": [(0, .004), (.036, .0), (.038, .01), (.038, .15), (.034, .175), (.016, .215), (.014, .26), (.017, .262), (.017, .275), (0, .277)], "cachaca": [(0, .004), (.04, 0), (.042, .01), (.042, .2), (.036, .225), (.015, .255), (.014, .3), (.018, .302), (.018, .325), (0, .327)], "bojuda": [(0, .004), (.045, 0), (.056, .03), (.058, .08), (.045, .13), (.018, .165), (.015, .23), (.02, .232), (.02, .255), (0, .257)], "conhaque": [(0, .004), (.048, 0), (.05, .01), (.05, .12), (.046, .15), (.02, .18), (.016, .23), (.02, .232), (.02, .26), (0, .262)], "garrafao": [(0, .004), (.075, 0), (.085, .02), (.088, .15), (.07, .22), (.022, .27), (.018, .31), (.024, .312), (.024, .335), (0, .337)]}
for n, pf in FORMAS.items(): gira("garrafa", pf, (0, 0, 0), 12, g="garrafa_" + n); r_ = max(q[0] for q in pf[2:5]); y0 = pf[2][1] + .025; por("rotulo", torno([(r_ + .0012, y0), (r_ + .0012, y0 + .075)] if n != "bojuda" else [(.0575, .045), (.0592, .08)], 12, tampa=False), grupo="garrafa_" + n)
# estufa de salgado (a parte que nao quebra) com vidro curvo separado
g = "estufa"; cx("inox", (0, .02, 0), (1.2, .04, .5), .012, seg=2, g=g); cx("inox", (0, .5, -.06), (1.2, .035, .38), .012, seg=2, g=g)
for x in (-.585, .585): por("inox", placa([(-.24, 0), (.24, 0), (.24, .12)] + [(.24 - .13 * (1 - math.cos(a)), .12 + .37 * math.sin(a)) for a in np.linspace(0, pi / 2, 7)][1:] + [(-.24, .49)], .016, [[(-.2, .06), (.19, .06), (.19, .14), (.1, .43), (-.2, .44)]], ch=.004), (x, .03, 0), (0, -90, 0), grupo=g)
cx("inox", (0, .27, -.03), (1.15, .012, .38), .003, g=g)
for i in range(22):
    x, y, z = -.5 + (i % 11) * .1, .045 if i < 11 else .278, -.06 + sorte() * .14
    if i % 3 == 0: gira("massa", [(0, 0), (.036, .004), (.042, .025), (.03, .055), (.01, .085), (0, .092)], (x, y, z), 10, g=g)
    elif i % 3 == 1: por("massa", placa(suave([(-.055, 0), (-.03, -.03), (.03, -.03), (.055, 0), (.03, .03), (-.03, .03)], 3, True), .026, ch=.011, seg=2), (x, y + .014, z), (-90, sorte() * 90, 0), grupo=g)
    else: por("massa", esfera(.03, 9, 6), (x, y + .028, z), grupo=g)
n = 9; V = [];
for x in (-.575, .575): V += [(x, .03 + .06, .235), (x, .15, .235)] + [(x, .15 + .36 * math.sin(a), .235 - .12 * (1 - math.cos(a))) for a in np.linspace(0, pi / 2, 7)]
por("vidro", (np.array(V), [[i, n + i, n + i + 1, i + 1] for i in range(n - 1)], None), grupo="estufa_vidro")
# pa do ventilador
g = "ventilador"; gira("ferro", [(0, -.09), (.05, -.09), (.1, -.06), (.12, 0), (.1, .06), (.03, .08), (0, .08)], (0, 0, 0), 20, g=g)
for i in range(4): a = i * 90; R_ = rot(0, a, 0); por("ferro", caixa(.05, .012, .2, .003), tuple(R_ @ np.array([0, -.02, .17])), (0, a, 0), grupo=g); por("madeira_escura", placa(arred(-.075, 0, .075, .62, .06, 5), .012, ch=.004), tuple(R_ @ np.array([0, -.02, .22])), (90, a, 10), grupo=g)
g = "fluorescente"; por("luz_fria", torno([(0, -.61), (.017, -.61), (.017, .61), (0, .61)], 9), (0, 0, 0), (0, 0, 90), grupo=g); [por("branco", torno([(0, 0), (.02, 0), (.02, .03), (0, .03)], 9), (d * .61, 0, 0), (0, 0, -90 * d), grupo=g) for d in (-1, 1)]
