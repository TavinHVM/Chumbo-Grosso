# ---------------------------------------------------------------- objetos de perto, pros quadrinhos e pro que se pega na mao
SOLTOS = "objetos"; e = 10.   # tudo dez vezes maior: o chanfro e a letra ficam certos, o jogo encolhe
g = "lacre"
gira("aco_velho", [(0, 0), (.105, 0), (.118, .008), (.12, .03), (.112, .044), (.1, .05), (.094, .044), (0, .042)], (0, 0, 0), 40, g=g)
por("aco_velho", texto("4471", "bebas", .085, .012, .002), (0, .044, .004), (-90, 0, 0), grupo=g); por("aco_velho", texto("GO", "bebas", .04, .01, .002), (0, .044, -.055), (-90, 0, 0), grupo=g)
for l in (-1, 1): tubo("ferro", [(l * .1, .022, -.02), (l * .19, .03, -.07), (l * .22, .05, -.2), (l * .1, .09, -.31), (l * .02, .05, -.36)], .0055, 7, g=g, suaviza=8); tubo("ferro", [(l * .1 + .012, .026, -.02), (l * .19 + .012, .034, -.07), (l * .22 + .01, .056, -.2), (l * .1 + .012, .094, -.31), (l * .02, .056, -.37)], .0055, 7, g=g, suaviza=8)
g = "canhoto"; V, F, _ = grade(placa(arred(-.55, -.32, .55, .32, .01, 1), .004, ch=0), .12); V = V.copy(); V[:, 2] += .02 * np.sin(V[:, 0] * 5) * np.sin(V[:, 1] * 4 + 1); por("papel", (V, F, None), (0, .02, 0), (-90, 0, 0), grupo=g)
for t, f, s_, y, m_ in (("REDE FERROVIÁRIA", "bebas", .085, -.24, "preto"), ("CANHOTO DE CARGA", "bebas", .055, -.17, "preto"), ("ESTAÇÃO", "bebas", .15, -.03, "vermelho"), ("ARMAZÉM 2", "bebas", .15, .11, "vermelho"), ("24 vol.   lacre 4471", "maquina", .05, .23, "preto")): por(m_, texto(t, f, s_, .002, 0, 3), (0, .045, y), (-90, 0, 0), grupo=g)
CHAO = [(-1, 1, -1, 1, -5, (.1, .1, .1))]; OLHOS = []
