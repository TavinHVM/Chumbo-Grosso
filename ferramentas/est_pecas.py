# ---------------------------------------------------------------- o que se mexe na Estacao: portas que o jogo abre (dobradica na origem, folha pra +x)
def porta_solta(g, w, h_, mat):
    por(mat, caixa(w, h_, .05, .008), (w / 2, h_ / 2 + .01, 0), grupo=g)
    for s_ in (-1, 1):
        for y, hh in ((h_ * .27, h_ * .38), (h_ * .72, h_ * .42)): por(mat, placa(arred(-w * .36, -hh / 2, w * .36, hh / 2, .02, 2), .02, [arred(-w * .29, -hh / 2 + .06, w * .29, hh / 2 - .06, .02, 2)], ch=.005), (w / 2, y, s_ * .03), grupo=g)
        por("latao", esfera(.03, 10, 6), (w - .09, 1.02, s_ * .06), grupo=g)
porta_solta("porta_verde", 1.12, 2.18, "tabua_verde"); porta_solta("porta_clara", 1.12, 2.18, "tabua_branca")
g = "portao"
por("tabua_azul", caixa(3.3, 3.5, .06, .008), (0, 1.8, 0), grupo=g); [por("tabua_azul", caixa(3.3, .18, .03, .006), (0, y, l * .045), grupo=g) for y in (.25, 1.8, 3.4) for l in (-1, 1)]; [por("tabua_azul", caixa(.16, 1.55, .03, .006), (a, 1.8 + s_ * .78, l * .045), grupo=g) for a in (-1.55, 1.55) for s_ in (-1, 1) for l in (-1, 1)]; [por("ferro", caixa(.05, .4, .05, .01), (1.3, 1.25, l * .08), grupo=g) for l in (-1, 1)]
g = "mala"; por("couro", caixa(.62, .42, .18, .03, 2), (0, .22, 0), grupo=g); por("latao", cano([(-.08, .43, 0), (-.07, .48, 0), (.07, .48, 0), (.08, .43, 0)], .012, 6), grupo=g)
g = "termica"; gira("vermelho", [(0, 0), (.055, 0), (.06, .02), (.06, .2), (.05, .23), (0, .23)], (0, 0, 0), 18, g=g); gira("branco", [(0, .23), (.045, .23), (.045, .3), (0, .305)], (0, 0, 0), 16, g=g); tubo("vermelho", [(.055, .19, 0), (.1, .18, 0), (.1, .07, 0), (.055, .06, 0)], .009, 6, g=g)
