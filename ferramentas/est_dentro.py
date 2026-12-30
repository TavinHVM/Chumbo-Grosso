# ---------------------------------------------------------------- moveis e lixo da Estacao
def loc(x, z, ry, y=0): return lambda a, b, c: tuple(np.array((x, y, z)) + rot(0, ry, 0) @ np.array((a, b, c)))
def banco(x, z, ry, L=2.6, mat="madeira", tomb=False):
    """banco de estacao, ripado, de dois lados, com pe de ferro"""
    q = loc(x, z, ry); perfil = [(-.0, .92), (-.06, .78), (-.09, .6), (-.1, .46), (-.2, .43), (-.33, .44), (-.42, .45), (-.47, .42)]
    for l in (-1, 1):
        for (a, b), (c, d) in zip(perfil[:-1], perfil[1:]): por(mat, caixa(L, .02, math.hypot(c - a, d - b) - .012, .004), q(0, (b + d) / 2, l * (a + c) / 2), (math.degrees(math.atan2(d - b, -(c - a))) * l if True else 0, ry, 0))
    for u in (-L / 2 + .1, 0, L / 2 - .1):
        for l in (-1, 1): por("ferro", cano([q(u, .9, 0), q(u, .5, l * .1), q(u, .4, l * .4), q(u, .02, l * .44)], .018, 6)); por("ferro", cano([q(u, .4, l * .12), q(u, .02, l * .1)], .018, 6))
    por(mat, cano([q(-L / 2, .93, 0), q(L / 2, .93, 0)], .028, 8)); sol((x, .45, z), (L, .9, .8), ry)
for x, z, ry in ((-1.9, -5.4, 90), (1.9, -5.6, 90), (5.4, -6.2, 0), (5.95, -1.7, 4), (-5.6, -6.4, 88)): banco(x, z, ry)
# balcao dos guiches, visto dos dois lados
for a, b in G:
    c = (a + b) / 2; cx("madeira_escura", (-7.15, 1.03, c), (.62, .05, 1.16), .015, seg=2); moldura_g = [(-6.98, y, z) for z, y in [(a - .04, 1.05), (a - .04, 1.95)] + [(c - .54 * math.cos(t), 1.95 + .34 * math.sin(t)) for t in np.linspace(0, pi, 14)] + [(b + .04, 1.95), (b + .04, 1.05)]]; por("madeira_escura", cano(moldura_g, .045, 7))
    for l in (-1, 1): c_ = [(0, 0)] + [(.5 - .5 * math.cos(t), -.3 + .3 * math.sin(t)) for t in np.linspace(pi / 2, 0, 8)]; por("desc_creme", dois_lados(*[(np.array([[-6.996, 2.25 + q[1], (a if l < 0 else b) - l * q[0]] for q in c_]), [list(range(len(c_)))])][0])); por("desc_verde", dois_lados(*[(np.array([[-7.305, 2.25 + q[1], (a if l < 0 else b) - l * q[0]] for q in c_]), [list(range(len(c_)))])][0]))
    for i in range(1, 9): tubo("latao", [(-7.15, 1.05 + (.16 if 3 < i < 6 else 0), a + i / 9), (-7.15, 2.25, a + i / 9)], .008, 6)
    tubo("latao", [(-7.15, 1.7, a), (-7.15, 1.7, b)], .01, 6); por("latao", cano([(-7.15, 1.05, a + .36), (-7.15, 1.2, a + .4), (-7.15, 1.22, a + .5), (-7.15, 1.2, a + .6), (-7.15, 1.05, a + .64)], .01, 6)); sol((-7.15, 1.7, c), (.1, 1.2, 1))
for (a, b), t in zip(G, ("INFORMAÇÕES", "2ª CLASSE", "1ª CLASSE")): cx("madeira_escura", (-6.97, 2.56, (a + b) / 2), (.03, .24, 1.06), .008); por("creme", texto(t, "bebas", .17, .006, 0), (-6.95, 2.56, (a + b) / 2), (0, 90, 0))
cx("creme", (-6.97, 3.0, -2.45), (.05, .34, 4.3), .015, seg=2); por("ferro", texto("BILHETERIA", "bebas", .3, .02, .003), (-6.93, 3.0, -2.45), (0, 90, 0))
# quadro de partidas: estrada de ferro que ia ate Araguari
cx("madeira_escura", (6.96, 2.75, -2.0), (.07, 1.7, 2.4), .02, seg=2); cx("preto", (6.915, 2.75, -2.0), (.02, 1.54, 2.24), .004); por("creme", texto("PARTIDAS", "bebas", .24, .004, 0), (6.9, 3.36, -2.0), (0, -90, 0))
for i, (a, b, c) in enumerate((("BONFINÓPOLIS", "05:40", "SUPRIMIDO"), ("LEOPOLDO DE BULHÕES", "05:40", "SUPRIMIDO"), ("VIANÓPOLIS", "07:15", "SUPRIMIDO"), ("PIRES DO RIO", "07:15", "SUPRIMIDO"), ("IPAMERI", "16:30", "SUPRIMIDO"), ("ARAGUARI", "16:30", "SUPR MIDO"))):
    y = 3.1 - i * .17
    for t, z, al, m_ in ((a, -3.05, 'LEFT', "creme"), (b, -1.93, 'LEFT', "creme"), (c, -1.55, 'LEFT', "vermelho")): por(m_, texto(t, "bebas", .115, .003, 0, alinha='LEFT'), (6.9, y, z * -1 - 4.0 if False else -4.0 - z), (0, -90, 0)) if False else por(m_, texto(t, "bebas", .115, .003, 0, alinha='LEFT'), (6.9, y, -4.0 - z + 0), (0, -90, 0)) if False else por(m_, texto(t, "bebas", .115, .003, 0, alinha='LEFT'), (6.9, y, z), (0, -90, 0)) if False else None
    for t, u, m_ in ((a, -1.05, "creme"), (b, .06, "creme"), (c, .46, "vermelho")): por(m_, texto(t, "bebas", .115, .003, 0, alinha='LEFT'), (6.9, y, -2.0 + u), (0, -90, 0)) if False else por(m_, aplica(texto(t, "bebas", .115, .003, 0, alinha='LEFT'), (u, 0, 0)), (6.9, y, -2.0), (0, -90, 0))
# painel pintado grande na parede leste, desbotado
cx("creme", (6.97, 3.1, -9.6), (.05, 2.2, 2.5), .02, seg=2); fig("mural", (6.935, 3.1, -9.6), 2.3, 2.0, (0, -90, 0)); cx("creme", (6.97, 4.95, -4.4), (.05, 1.75, 6.2), .02, seg=2); fig("mural", (6.935, 4.95, -4.4), 6.0, 1.6, (0, -90, 0))
# lustre de globos, um apagado; e a gambiarra de quem ocupou o lugar
def globos(x, z, y, alto, acesos):
    tubo("latao", [(x, y, z), (x, alto, z)], .016, 8); gira("latao", [(0, -.05), (.03, -.04), (.07, 0), (.05, .06), (.02, .1), (0, .1)], (x, y, z), 16); gira("latao", [(0, 0), (.09, 0), (.05, .07), (0, .08)], (x, alto - .08, z), 16)
    for i in range(5): a = i * 2 * pi / 5; p = (x + .52 * math.cos(a), y + .03, z + .52 * math.sin(a)); tubo("latao", [(x, y, z), (x + .28 * math.cos(a), y - .1, z + .28 * math.sin(a)), p], .011, 6, suaviza=4); gira("latao", [(.02, 0), (.06, .02), (.07, .05), (0, .05)], p, 12); por("luz_globo" if i in acesos else "branco", esfera(.11, 14, 9), (p[0], p[1] + .15, p[2]))
globos(0, -5.6, 4.7, HH, (0, 2)); globos(-5.3, -5.6, 5.0, HH, ()); globos(5.3, -5.6, 5.0, HH, (3,))
c = catenaria((-7, 3.3, -8.4), (-3.6, 3.1, -3.0), .3, 20) + catenaria((-3.6, 3.1, -3.0), (3.6, 3.2, -3.0), .45, 30)[1:] + catenaria((3.6, 3.2, -3.0), (7, 3.3, -8.4), .3, 20)[1:]; tubo("preto", c, .006, 4)
for i, p in enumerate(c[2:-2:6]): por("ferro", torno([(0, 0), (.02, 0), (.02, .05), (0, .05)], 8), (p[0], p[1] - .05, p[2])); por("luz_lampada" if i % 3 != 1 else "branco", esfera(.032, 9, 6, 1.2), (p[0], p[1] - .085, p[2]))
# chao do saguao: jornal, lata, garrafa, colchao, papelao, entulho do teto
for i in range(26): jornal(sorte() * 12.6 - 6.3, -.6 - sorte() * 9.8, sorte() * 360)
for i in range(22): lata_bebida(sorte() * 12.4 - 6.2, -.6 - sorte() * 9.6, deitada=sorte() < .7)
def colchao(x, z, ry, mat="papel"): sol((x, .08, z), (.88, .16, 1.88), ry); V, F, _ = grade(placa(arred(-.44, -.94, .44, .94, .08, 5), .13, ch=.045, seg=3), .16); V = V.copy(); V[:, 2] += .012 * np.sin(V[:, 1] * 9) * (V[:, 2] > 0) + .01 * np.sin(V[:, 0] * 14) * (V[:, 2] > 0); por(mat, (V, F, None), (x, .07, z), (-90, ry, 0)); V2, F2, _ = grade(placa(arred(-.5, -.5, .5, .4, .1, 4), .03, ch=.01), .1); V2 = V2.copy(); V2[:, 2] += .05 * np.sin(V2[:, 0] * 8 + V2[:, 1] * 6) * .6 + .03; por("couro_verde", (V2, F2, None), (x + .05, .15, z + .1), (-90, ry + 14, 0))
colchao(-6.3, -9.9, 4); colchao(6.2, -10.0, 172, "papelao"); colchao(-4.7, -1.0, 86, "papelao")
for x, z, w, d, ry in ((-2.6, -9.9, 1.0, .8, 12), (3.4, -9.8, 1.2, .7, -20), (6.2, -4.2, .8, 1.1, 5)): cx("papelao", (x, .012, z), (w, .018, d), .002, (0, ry, 0))
entulho(-2.4, -7.4, 1.6, 1.4, 46, .3); entulho(4.6, -8.6, 1.0, 1.0, 26, .2); entulho(6.4, -.7, .8, .6, 18, .2)
tambor(.25, -8.0, "lata_v", fogo=True); tambor(3.3, -10.2, "lata_azul"); tambor(6.5, -7.3, "lata_a")
caixote(-3.3, 0, -10.2, (1.0, .8, .8), 6); caixote(-3.2, .8, -10.15, (.7, .5, .6), -8); caixote(-4.9, 0, -10.2, (.9, .7, .9), 14)
for p, r in (((4.2, .16, -10.3), 10), ((4.65, .16, -10.2), -12), ((4.4, .47, -10.25), 30)): cx("papelao", p, (.42, .32, .36), .006, (0, r, 0))
for i, (x, y, t, m_, s_, r) in enumerate(((-6.985, 1.95, "deus viu", "preto", .42, 90), (6.985, 2.0, "caroço cobra juros", "vermelho", .34, -90))): por(m_, texto(t, "yellowtail", s_, .003, 0), (x, y + .5 * (i == 0), -10.0 if i == 0 else -7.0), (0, r, 3))

# ------------------------------- bilheteria
cx("madeira", (-7.75, .78, -2.4), (.6, .05, 4.4), .015, seg=2); cx("madeira_escura", (-7.6, .4, -2.4), (.3, .74, 4.3), .01); sol((-7.7, .5, -2.4), (.7, .8, 4.4))
for z in (-3.9, -2.4, -.9): cx("lata_verde", (-7.86, .92, z + .2), (.3, .22, .34), .03, seg=2); [cx("branco", (-7.98, .98, z + .08 + k * .06), (.05, .02, .03), .004) for k in range(5)]
def estante(x, z, ry, w=1.4, h_=2.1, d=.4, mat="madeira_escura", livros=True):
    q = loc(x, z, ry)
    for a in (-w / 2, w / 2): por(mat, caixa(.04, h_, d, .006), q(a, h_ / 2, 0), (0, ry, 0))
    por(mat, caixa(w, h_, .02, 0), q(0, h_ / 2, -d / 2 + .01), (0, ry, 0))
    for k in range(6):
        y = .06 + k * (h_ - .1) / 5; por(mat, caixa(w, .03, d, .005), q(0, y, 0), (0, ry, 0))
        if livros and k < 5:
            a = -w / 2 + .05
            while a < w / 2 - .1:
                e = .03 + .05 * sorte(); hh = .2 + .1 * sorte()
                if sorte() < .82: por(("couro", "couro_verde", "papel", "azul", "papelao")[int(sorte() * 5)], caixa(round(e, 2), round(hh, 2), .24, .004), q(a + e / 2, y + .015 + hh / 2, -.02 + sorte() * .04), (0, ry, sorte() * 6 - 3 if sorte() < .3 else 0))
                a += e + .006
    sol((x, h_ / 2, z), (w, h_, d), ry)
estante(-13.75, -3.3, 90); estante(-13.75, -1.7, 90); estante(-11.6, -4.75, 0, 1.6)
cx("madeira", (-11.2, .74, -1.6), (1.6, .05, .8), .015, seg=2); [cx("madeira", (-11.2 + a, .36, -1.6 + b), (.07, .72, .07), .008) for a in (-.7, .7) for b in (-.32, .32)]; sol((-11.2, .4, -1.6), (1.6, .8, .8))
for i in range(12): jornal(-13 + sorte() * 5, -.6 - sorte() * 4, sorte() * 360)
for i in range(5): cx("papel", (-11.6 + sorte() * .8, .775 + i * .004, -1.7 + sorte() * .3), (.22, .003, .3), 0, (0, sorte() * 90, 0))
pendente(-10.6, -2.5, HW, 2.5); entulho(-9.0, -4.0, .8, .6, 16, .15)

# ------------------------------- sala da chefia
def mesa_esc(x, z, ry):
    q = loc(x, z, ry); por("madeira", caixa(1.7, .05, .85, .015, 2), q(0, .77, 0), (0, ry, 0))
    for l in (-1, 1):
        por("madeira_escura", caixa(.45, .72, .75, .01), q(l * .58, .38, 0), (0, ry, 0))
        for k in range(3): por("madeira", caixa(.39, .2, .02, .006), q(l * .58, .15 + k * .23, -.385), (0, ry, 0)); por("latao", caixa(.1, .016, .025, .005), q(l * .58, .15 + k * .23, -.405), (0, ry, 0))
    por("madeira_escura", caixa(.72, .5, .02, .004), q(0, .5, .34), (0, ry, 0)); sol((x, .4, z), (1.7, .8, .85), ry)
mesa_esc(-9.2, -7.2, 180)
q = loc(-9.2, -7.2, 180)
# maquina de escrever, telefone de disco, luminaria, caderno, cinzeiro, caneca
por("ferro", placa([(-.17, 0), (.17, 0), (.17, .05), (.02, .14), (-.17, .16)], .36, ch=.015, seg=2), q(.35, .8, -.02), (0, 90, 0)); por("preto", torno([(0, -.2), (.022, -.2), (.022, .2), (0, .2)], 12), q(.35, .985, .09), (0, 180, 90)); cx("papel", (-9.55, 1.09, -7.3), (.22, .24, .003), 0, (-14, 0, 0))
for i in range(4): [por("branco", torno([(0, 0), (.009, 0), (.008, .008), (0, .009)], 8), q(.35 - .14 + k * .031, .86 + i * .014, -.15 + i * .03)) for k in range(10)]
por("vermelho", placa(arred(-.11, 0, .11, .07, .03, 4), .2, ch=.02, seg=2), q(-.42, .8, -.1), (0, 180, 0)); por("branco", torno([(0, 0), (.05, 0), (.05, .008), (0, .01)], 16), q(-.42, .87, -.14), (40, 180, 0)); tubo("vermelho", [q(-.53, .93, -.06), q(-.42, .95, -.06), q(-.31, .93, -.06)], [.03, .016, .03], 8, suaviza=4)
gira("lata_verde", [(0, 0), (.1, 0), (.1, .015), (.02, .03), (0, .03)], q(-.7, .8, .1), 18); tubo("latao", [q(-.7, .82, .1), q(-.7, 1.12, .12), q(-.62, 1.24, .02)], .009, 6, suaviza=5); por("lata_verde", torno([(.02, .1), (.05, .09), (.12, .0), (.115, -.005), (.045, .08), (.02, .09)][::-1], 18), q(-.6, 1.17, 0), (20, 0, 20)); por("luz_lampada", esfera(.03, 8, 6), q(-.6, 1.19, 0))
cx("couro", (-9.1, .81, -7.35), (.24, .025, .32), .005, (0, 12, 0)); cx("papel", (-9.1, .824, -7.35), (.21, .006, .29), 0, (0, 12, 0)); gira("inox", [(0, 0), (.05, 0), (.06, .025), (.05, .025), (.045, .008), (0, .008)], q(.0, .797, .2), 14); [tubo("branco", [q(-.02 + .02 * i, .81, .19), q(.0 + .03 * i, .822, .24)], .004, 5) for i in range(3)]
# cadeira giratoria, arquivos de aco, cofre, mapa da linha, estante
gira("madeira_escura", [(0, .44), (.22, .44), (.23, .47), (.2, .49), (0, .485)], (-9.1, 0, -8.15), 20); tubo("ferro", [(-9.1, .12, -8.15), (-9.1, .44, -8.15)], .025, 8); [tubo("ferro", [(-9.1, .14, -8.15), (-9.1 + .28 * math.cos(a), .04, -8.15 + .28 * math.sin(a))], .018, 6) for a in (0, pi / 2, pi, 3 * pi / 2)]; por("madeira_escura", placa(arred(-.2, 0, .2, .34, .08, 5), .03, ch=.01), (-9.12, .62, -8.4), (-8, 6, 0)); cil((-9.1, .3, -8.15), .2, .6)
def arquivo(x, z, ry, mat="lata_verde", aberta=-1):
    q = loc(x, z, ry); por(mat, caixa(.46, 1.32, .62, .012), q(0, .67, 0), (0, ry, 0))
    for k in range(4): f = .3 if k == aberta else 0; por(mat, caixa(.42, .29, .03 + f, .008), q(0, .2 + k * .315, .32 + f / 2), (0, ry, 0)); por("inox", caixa(.12, .02, .03, .005), q(0, .22 + k * .315, .345 + f), (0, ry, 0)); por("papel", caixa(.09, .045, .004, 0), q(0, .28 + k * .315, .337 + f), (0, ry, 0))
    sol((x, .67, z), (.46, 1.34, .66), ry)
for i, z in enumerate((-10.87, -10.39, -9.91)): arquivo(-7.62, z, -90, ("lata_verde", "lata_cinza", "lata_verde")[i], (2, -1, 0)[i])
por("lata_verde", caixa(.8, 1.05, .7, .04, 3), (-13.55, .56, -10.5), (0, 90, 0)); por("latao", torno([(0, 0), (.06, 0), (.06, .03), (0, .035)], 18), (-13.19, .7, -10.4), (0, 0, -90)); por("inox", cano([(-13.14, .55 + .09 * math.cos(a), -10.62 + .09 * math.sin(a)) for a in np.linspace(0, 2 * pi, 14, endpoint=False)], .009, 6, True)); sol((-13.55, .56, -10.5), (.7, 1.1, .8))
cx("madeira_escura", (-13.985, 2.15, -9.4), (.03, 1.3, 1.9), .008); fig("mapa", (-13.965, 2.15, -9.4), 1.8, 1.2, (0, 90, 0)); estante(-11.9, -5.6, 180, 1.5, 2.2)
banco(-13.4, -6.9, 90, 1.5); pendente(-10.4, -8.2, HW, 2.45); fig("folhinha", (-8.1, 1.95, -5.31), .4, .6, (0, 180, 1))
for i in range(16): jornal(-13 + sorte() * 5, -5.9 - sorte() * 4.6, sorte() * 360)
for i in range(3): copo_lagoinha(-9.6 + i * .16, -6.95 - i * .06, .797, "cafe" if i else None)

# ------------------------------- sala de espera (onde os travados ficam, e o Professor)
banco(8.3, -2.6, 90, 2.2); banco(10.1, -6.7, 2, 2.4); banco(12.6, -3.4, 90, 2.4); colchao(8.2, -6.9, 8); colchao(9.6, -1.0, 88); colchao(12.4, -.95, 95, "papelao")
for i in range(16): jornal(7.9 + sorte() * 5, -.7 - sorte() * 6.8, sorte() * 360)
for i in range(14): lata_bebida(7.9 + sorte() * 5, -.7 - sorte() * 6.6, deitada=sorte() < .6)
caixote(10.4, 0, -3.9, (.8, .55, .6), 20, marca=False); gira("luz_quente", [(0, 0), (.012, .0), (.008, .025), (0, .045)], (10.3, .66, -3.95), 8); gira("branco", [(0, 0), (.022, 0), (.02, .1), (0, .1)], (10.3, .555, -3.95), 10); gira("inox", [(0, 0), (.06, 0), (.065, .17), (.05, .2), (.03, .22), (.03, .27), (0, .275)], (10.6, .555, -3.85), 16); cx("couro", (10.35, .57, -3.72), (.2, .03, .27), .005, (0, 30, 0)); pendente(10.4, -4.0, HW, 2.7, "lata_cinza", False)
por("branco", texto("AQUI SE ESPERA", "bebas", .3, .004, 0), (10.4, 3.05, -7.99)); fig("cartaz_circo", (13.485, 2.0, -5.5), .6, .86, (0, -90, 3)); fig("cartaz_baile", (13.485, 2.05, -6.4), .6, .86, (0, -90, -2))

# ------------------------------- plataforma
for x, ry in ((-10.2, 2), (-1.8, -3), (7.4, 1), (25.0, 0)): banco(x, -12.1, ry, 2.4)
for x, t in ((-6.6, "GOIÂNIA"), (11.0, "GOIÂNIA"), (27.2, "GOIÂNIA")):
    for d in (-.9, .9): tubo("ferro", [(x + d, HP, -14.4), (x + d, 3.35, -14.4)], .012, 5)
    cx("lata_azul", (x, 3.1, -14.4), (2.4, .52, .06), .015, seg=2); [por("branco", texto(t, "bebas", .36, .004, 0), (x, 3.13, -14.4 + l * .033), (0, 0 if l > 0 else 180, 0)) for l in (-1, 1)]; [por("branco", texto("ALT. 749 M    KM 0", "bebas", .1, .003, 0), (x, 2.91, -14.4 + l * .033), (0, 0 if l > 0 else 180, 0)) for l in (-1, 1)]
# barricada que obriga a passar por dentro do vagao
for x, y, z, t, ry in ((-8.3, 0, -11.95, (1.2, 1.0, 1.1), 4), (-8.2, 1.0, -11.9, (1.0, .8, .9), -10), (-8.4, 0, -13.2, (1.3, 1.1, 1.1), -6), (-8.2, 1.1, -13.1, (1.1, .9, 1.0), 8), (-8.35, 0, -14.5, (1.2, 1.0, 1.2), 10), (-8.3, 1.0, -14.45, (1.2, 1.0, 1.0), -4), (-8.3, 0, -15.75, (1.2, 1.1, 1.1), 3), (-8.25, 1.1, -15.7, (1.0, .7, 1.0), 14), (-8.3, 0, -16.7, (1.1, 1.0, .6), 0), (-8.3, 2.0, -14.4, (.8, .6, .8), 24), (-8.2, 1.8, -12.0, (.7, .6, .7), 9)): caixote(x, y, z, t, ry)
sol((-8.3, 1.4, -14.2), (1.1, 2.8, 6.2))
def carrinho(x, z, ry):
    q = loc(x, z, ry); por("tabua_crua", caixa(1.5, .06, .8, .01), q(0, .42, 0), (0, ry, 0)); [por("tabua_crua", caixa(.2, .012, .82, .003), q(-.62 + i * .25, .455, 0), (0, ry, 0)) for i in range(6)]
    for a in (-.5, .5):
        for b in (-.42, .42): por("aco_velho", torno([(.13, -.02), (.18, -.025), (.18, .025), (.13, .02)], 20), q(a, .18, b), (90, ry, 0)); [por("aco_velho", cano([q(a, .18, b), q(a + .15 * math.cos(t), .18 + .15 * math.sin(t), b)], .01, 5)) for t in np.arange(0, 6.2, 1.05)]
    por("ferro", cano([q(-.75, .42, -.3), q(-.85, 1.0, -.3), q(-.85, 1.0, .3), q(-.75, .42, .3)], .016, 6)); sol((x, .3, z), (1.5, .6, .85), ry)
carrinho(4.0, -12.6, 14); carrinho(17.0, -15.9, -4)
for x, z, y, w, ry in ((3.8, -12.6, .45, .6, 20), (4.3, -12.55, .45, .55, 8)): cx("papelao", (x, y + .2, z), (w, .4, .5), .008, (0, ry, 0))
for x, z in ((12.6, -12.1), (13.2, -12.3), (12.9, -11.8), (28.9, -12.2)): tambor(x, z, ("lata_azul", "lata_v", "lata_a")[int(x * 3) % 3])
caixote(6.8, 0, -13.2, (1.2, 1.0, 1.0), 8); caixote(7.9, 0, -13.4, (.9, .7, .9), -14); caixote(7.0, 1.0, -13.15, (.8, .6, .8), -12); caixote(15.2, 0, -12.2, (1.3, 1.0, 1.0), 2); caixote(26.4, 0, -15.6, (1.2, 1.1, 1.1), 12); caixote(10.8, 0, -16.0, (1.1, 1.0, .9), -8)
for i in range(26): jornal(-13 + sorte() * 42, -11.8 - sorte() * 4.8, sorte() * 360)
for i in range(18): lata_bebida(-13 + sorte() * 42, -11.8 - sorte() * 4.8, deitada=sorte() < .7)
for x in (-11.2, 1.5, 9.5, 19.6, 27.6): por("lata_branca", placa([(-.075, .03), (.075, .03), (.04, .075), (-.04, .075)], 1.34, ch=.004), (x, HP - .3, -15.6), (0, 90, 0)); [tubo("ferro", [(x + d, HP - .22, -15.6), (x + d, HP, -15.6)], .006, 4) for d in (-.5, .5)]
tubo("lata_cinza", [(-14.2, HP - .06, -15.6), (30.8, HP - .06, -15.6)], .012, 5); relogio(-13.0 + 13, 3.3, -11.36, .34, 180, (2, 47))
por("branco", texto("CUIDADO COM O TREM", "bebas", .34, .004, 0), (5.0, 2.6, -11.32) if False else (-10.0, 2.95, -11.31), (0, 180, 0)); pixo("que trem", .44, "preto", (-8.9, 2.5, -11.312), (0, 180, -4))

# ------------------------------- armazem
ES = [(16.0, -8.6, 1.6, 1.5, 1.4, 3), (17.7, -8.3, 1.4, 1.2, 1.4, -5), (16.1, -6.9, 1.4, 1.1, 1.3, 8), (15.2, -3.6, 1.5, 1.5, 1.5, 2), (15.3, -2.0, 1.4, 1.2, 1.3, -4), (19.8, -4.6, 1.6, 1.4, 1.3, 6), (21.4, -4.4, 1.3, 1.1, 1.3, -6), (25.8, -8.4, 1.6, 1.4, 1.5, 0), (27.5, -8.6, 1.5, 1.3, 1.4, 7), (29.4, -5.6, 1.5, 1.5, 1.6, 3), (25.2, -3.2, 1.6, 1.3, 1.3, -9), (18.4, .6, 1.5, 1.4, 1.4, 4), (29.6, -9.6, 1.3, 1.2, 1.3, -3)]
for i, (x, z, w, h_, d, ry) in enumerate(ES):
    caixote(x, 0, z, (w, h_, d), ry)
    if i % 5 != 2: caixote(x + sorte() * .2 - .1, h_, z + sorte() * .2 - .1, (w * .8, h_ * .7, d * .8), ry + sorte() * 24 - 12)
    if i in (0, 3, 7, 9): caixote(x, h_ * 1.7, z, (w * .6, h_ * .5, d * .6), ry + 20, marca=False)
for i, x in enumerate((21.0, 22.7, 24.4)): freezer(x, 1.95, 180, aberto=(i == 1))
freezer(27.9, 1.2, 270); freezer(27.9, -.5, 270)
# mesa de embalar: balanca, saquinhos, pedra amarela
cx("tabua_crua", (22.6, .8, -1.2), (3.0, .06, 1.1), .01, seg=2); [cx("tabua_crua", (22.6 + a, .4, -1.2 + b), (.09, .78, .09), .006) for a in (-1.35, 1.35) for b in (-.44, .44)]; sol((22.6, .42, -1.2), (3.0, .84, 1.1))
gira("lata_v", [(0, 0), (.16, 0), (.16, .03), (.1, .06), (.1, .3), (.17, .34), (.17, .52), (0, .54)], (22.0, .83, -1.3), 20); gira("branco", [(0, 0), (.14, 0), (0, .002)], (22.0, 1.27, -1.128), 24, (90, 0, 0)); cx("vermelho", (22.03, 1.3, -1.12), (.008, .1, .004), 0, (0, 0, -40)); gira("inox", [(0, .56), (.18, .56), (.24, .6), (.23, .6), (.17, .57), (0, .57)], (22.0, .83, -1.3), 24)
for i in range(60): por("caroco", esfera(.02 + .014 * sorte(), 6, 4, .85), (22.0 + r_ent.normal(0, .07), 1.41 + sorte() * .03, -1.3 + r_ent.normal(0, .07)))
for i in range(90): por("caroco", esfera(.018 + .014 * sorte(), 6, 4, .85), (23.1 + r_ent.normal(0, .16), .845 + sorte() * .03, -1.1 + r_ent.normal(0, .14)))
for i in range(16): cx("plastico", (23.7 + sorte() * .3, .84 + (i % 4) * .03, -1.5 + sorte() * .6), (.1, .03, .14), .01, (0, sorte() * 90, 0))
for x, z in ((19.5, -7.2), (23.0, -6.4), (28.0, -3.0), (17.0, -.8), (22.6, -1.2)): pendente(x, z, AH + .1, 3.3, "lata_verde" if x != 28.0 else "lata_cinza", x != 28.0, .42)
tambor(24.6, -5.8); tambor(25.2, -5.6, "lata_v"); tambor(29.9, .2, "lata_a"); tambor(14.7, 2.3, "lata_v"); carrinho(19.4, -9.6, 80)
def balanca_plataforma(x, z): cx("aco_velho", (x, .06, z), (.8, .12, 1.0), .02, seg=2); cx("ferro", (x, .65, z - .5), (.1, 1.2, .1), .015); cx("lata_verde", (x, 1.3, z - .5), (.7, .1, .12), .02, seg=2); gira("latao", [(0, 0), (.05, 0), (.05, .08), (0, .1)], (x + .2, 1.12, z - .5), 12); sol((x, .5, z - .5), (.7, 1.3, .2))
balanca_plataforma(24.6, -9.9)
for i in range(16): jornal(14.6 + sorte() * 15.6, -10.4 + sorte() * 12.6, sorte() * 360)
por("branco", texto("CARGA E DESCARGA", "bebas", .5, .004, 0), (22.5, 4.4, -10.98)); por("vermelho", texto("PROIBIDO FUMAR", "bebas", .3, .004, 0), (30.68, 2.7, -8.0), (0, -90, 0)); fig("tamandua", (14.0, 2.6, -8.2) if False else (15.8, 3.0, -10.985), 1.3, 1.3)

# ------------------------------- praca: feira desmontada, arvores, onibus parado
CAL = [(-14.4 + i * 1.0, 3.1 + (i % 2) * .02) for i in range(28)]
for i in range(28): cx("concreto", (-14 + i, .05 - .035, 10.4), (.985, .12, .18), .02, seg=2)
def barraca(x, z, ry, mat, caida=False):
    q = loc(x, z, ry); W, D = 2.6, 2.0
    for a in (-W / 2, W / 2):
        for b in (-D / 2, D / 2): tubo("aco_velho", [q(a, 0, b), q(a, 2.1, b)], .018, 6); cil(q(a, 1, b), .05, 2)
        tubo("aco_velho", [q(a, 2.1, -D / 2), q(a, 2.55, 0), q(a, 2.1, D / 2)], .018, 6)
    for b, y in ((-D / 2, 2.1), (0, 2.55), (D / 2, 2.1), (-D / 2, .8), (D / 2, .8)): tubo("aco_velho", [q(-W / 2, y, b), q(W / 2, y, b)], .016, 6)
    if not caida:
        nx, nz = 12, 12; V = []
        for i in range(nx + 1):
            for j in range(nz + 1): a, b = i / nx * 2 - 1, j / nz * 2 - 1; y = 2.55 - .45 * abs(b) - .07 * math.cos(a * pi / 2) * math.sin(abs(b) * pi) + .012 * math.sin(a * 13 + b * 7); V.append(q(a * W * .53, y + .025, b * D * .54))
        F = [[i * (nz + 1) + j, i * (nz + 1) + j + 1, (i + 1) * (nz + 1) + j + 1, (i + 1) * (nz + 1) + j] for i in range(nx) for j in range(nz) if (i * 7 + j * 3) % 23 != 0]; por(mat, dois_lados(np.array(V), F))
    cx("tabua_crua", q(0, .82, 0), (W, .03, D * .9), .004, (0, ry, 0)); sol((x, .42, z), (W, .84, D * .9), ry)
barraca(-10.6, 4.2, 4, "azul"); barraca(-7.2, 5.4, -8, "lona"); barraca(-11.0, 7.6, 2, "vermelho", True); barraca(8.4, 4.0, 5, "lona"); barraca(11.4, 5.2, -6, "azul"); barraca(8.0, 7.8, 10, "verde", True)
for x, y, z, t, ry in ((-9.0, 0, 3.0, (.8, .6, .6), 20), (-12.6, 0, 5.7, (1.0, .7, .7), -10), (6.3, 0, 5.8, (.8, .6, .7), 35), (12.6, 0, 3.0, (.9, .7, .7), 5)): caixote(x, y, z, t, ry, marca=False)
for x, z in ((-13.4, 9.2), (13.0, 9.3), (9.9, 10.0)): arvore(x, z, 6.2, int(abs(x) * 7), 2.7, 760); cil((x, 1.5, z), .25, 3); gira("concreto", [(.75, 0), (.75, .3), (.62, .3), (.62, .05)][::1], (x, 0, z), 20); gira("terra", [(0, .2), (.63, .2)], (x, 0, z), 18); cil((x, .15, z), .75, .3)
poste(-4.6, 9.4, -1); poste(12.0, 11.0, -1); fios((-4.6, 7.8, 9.4), (12.0, 7.8, 11.0)); fios((-4.6, 7.8, 9.4), (-24, 7.8, 8.0)); fios((12.0, 7.8, 11.0), (34, 7.8, 12.0))
for i in range(30): jornal(-14 + sorte() * 27, 1 + sorte() * 9, sorte() * 360)
for i in range(18): lata_bebida(-14 + sorte() * 27, 1 + sorte() * 9, deitada=True)
for x, z, s_ in ((-13.6, 1.2, 1), (-13.0, 1.5, .85), (-13.3, 1.9, .9), (12.9, 1.2, 1), (6.2, 1.1, .9), (-5.9, 1.0, .8)): saco(x, z, s_)
entulho(13.0, 7.4, 1.4, 1.0, 34, .35); tambor(-2.9, 6.2, "lata_v", fogo=True)
onibus(-2.0, 14.0, 0); carro(8.6, 13.6, 4, "lata_a"); sol((8.6, .7, 13.6), (4.3, 1.4, 1.7), 4); carro(-12.2, 13.9, 178, "lata_verde"); sol((-12.2, .7, 13.9), (4.3, 1.4, 1.7))
# muros que fecham a praca
muro((-15.6, 16), (-15.6, .2), 0, 3.4, .3, (), (), [(None, "tijolo")], topo="concreto") if False else muro((-15.6, .2), (-15.6, 17), 0, 3.4, .3, (), [(None, "tijolo")], [(None, "tijolo")], topo="concreto") if False else None
cx("tijolo", (-15.7, 1.7, 8.6), (.3, 3.4, 16.8), .02, div=PASSO); cx("concreto", (-15.7, 3.45, 8.6), (.44, .1, 16.8), .03); sol((-15.7, 2.5, 8.6), (.3, 5, 16.8)); cx("tijolo", (-15.0, 1.7, .4), (1.4, 3.4, .3), .02); sol((-15.0, 2.5, .4), (1.4, 5, .3))
cx("tijolo", (17.5, 1.7, 17.0), (.3, 3.4, 1), .02); cx("concreto", (1, 1.5, 17.2), (34, 3.0, .3), .02, div=PASSO); [cx("concreto", (x, 1.6, 17.1), (.34, 3.2, .5), .04, seg=2) for x in np.arange(-14, 18, 3.6)]; sol((1, 2.5, 17.2), (34, 5, .3)); sol((14.6, 2.5, 10.0), (.3, 5, 14.0)); cx("tijolo", (14.7, 1.7, 10.2), (.3, 3.4, 13.8), .02, div=PASSO); cx("concreto", (14.7, 3.45, 10.2), (.44, .1, 13.8), .03); sol((14.3, 2.5, 3.35), (.8, 5, .3))
for i in range(12): fig(("cartaz_baile", "cartaz_circo", "cartaz_ouro")[i % 3], (14.54 - i * .001, 1.7 + sorte() * .3, 6.0 + i * .55), .56, .82, (0, -90, sorte() * 7 - 3.5))
pixo("trem nenhum volta", .9, "preto", (-15.54, 1.9, 6.4), (0, 90, 3)); pixo("quem viu não fala", .7, "branco", (-6.5, 1.8, 17.03), (0, 180, -2))
predios(((-34, 62, 13, 12, 58, 0), (-17, 74, 11, 11, 78, 1), (-3, 66, 12, 10, 52, 2), (12, 80, 14, 12, 92, 0), (27, 63, 12, 12, 66, 1), (42, 72, 14, 12, 84, 2), (-50, 78, 15, 12, 80, 1), (4, 100, 13, 11, 110, 1), (-24, -62, 12, 11, 70, 1), (-6, -74, 13, 12, 88, 0), (13, -64, 12, 12, 62, 2), (30, -72, 13, 12, 95, 1), (-42, -66, 13, 12, 92, 2), (48, -60, 13, 12, 74, 0)))
for t_, x_, y_, tm_, c_ in (("ZÓIO 94", -12.4, 2.0, .6, "preto"), ("KBÇA", 1.2, 1.8, .7, "azul"), ("PINGO", 7.4, 2.1, .6, "preto")): pixo(t_, tm_, c_, (x_, y_, 17.032), (0, 180, float(rng.uniform(-4, 4))), "reto")
