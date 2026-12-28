# ---------------------------------------------------------------- subsolo: vestiario, piscina vazia, casa de maquinas, garagem e rampa
YS, YF = NV["S"]; BX0, BX1, BZ0_, BZ1_, YR, YD = 2.5, 12.5, -19.0, -6.0, -6.2, -7.8      # bacia: raso perto da porta, fundo debaixo do trampolim
def chao_s(x0, x1, z0, z1, mat, esp=.3): chapa(x0, x1, z0, z1, YS, mat); sol(((x0 + x1) / 2, YS - esp / 2, (z0 + z1) / 2), (x1 - x0, esp, z1 - z0))
def teto_s(x0, x1, z0, z1, mat="teto"): chapa(x0, x1, z0, z1, YF, mat, False)
# ------------------------------- vestiario
px(-10.1, -8.2, -1.1, "S", [(-7.0, -4.5, 0, 2.6)], "pis", None); pz(-8.1, -10.2, -2.3, "S", (), None, "pis"); px(-2.4, -8.2, 16, "S", (), None, "pis"); VP = [(-7.4, -5.4, 0, 2.5), (-4.4, -3.2, 0, 2.3)]
pz(-1.1, -23.7, -2.3, "S", [(-22.4, -21.28, 0, 2.15)] + VP, None, "pis"); pz(-1.12, -10.2, -2.3, "S", VP, "pis", None, .16, False); chao_s(-8, -1.0, -10.6, -2.4, "granilite"); teto_s(-8, -1.2, -10.2, -2.4)
batente((-5.75, -10.1), 2.5, 2.6, y=YS, mat="lata_azul"); batente((-6.4, -1.1), 2.0, 2.5, "z", YS, mat="lata_azul"); batente((-3.8, -1.1), 1.2, 2.3, "z", YS, mat="lata_azul")
for i in range(7): x = -7.6 + i * .5; por("lata_azul" if i != 4 else "lata_cinza", caixa(.47, 1.85, .45, .012), (x, YS + 1.02, -2.76)); [cx("preto", (x, YS + 1.55 + j * .05, -2.995), (.26, .012, .01), 0) for j in range(4)]; cx("inox", (x + .16, YS + 1.05, -3.0), (.025, .1, .02), .005); por("branco", texto(str(i + 1).zfill(2), "bebas", .1, .003, 0, 1), (x, YS + 1.75, -2.992), (0, 180, 0))
sol((-6.1, YS + 1, -2.75), (3.6, 2, .5)); cx("lata_azul", (-5.36, YS + 1.02, -3.15), (.03, 1.85, .44), .006, (0, 0, 0)) if False else None
for z in (-5.0, -7.4): [cx("tabua_azul", (-6.4, YS + .46, z + b), (2.2, .035, .13), .006) for b in (-.15, 0, .15)]; [por("ferro", cano([(-6.4 + a, YS, z - .18), (-6.4 + a, YS + .43, z - .14), (-6.4 + a, YS + .43, z + .14), (-6.4 + a, YS, z + .18)], .016, 6)) for a in (-.95, .95)]; sol((-6.4, YS + .24, z), (2.2, .48, .44))
for x in (-3.6, -2.5): pz(x - .5, -10, -8.6, "S", (), "pis", "pis", .1, y1=YS + 2.1); tubo("inox", [(x, YS + .9, -9.95), (x, YS + 2.3, -9.95), (x, YS + 2.36, -9.7)], .014, 6, suaviza=3); gira("inox", [(0, .06), (.02, .05), (.07, 0), (0, 0)], (x, YS + 2.28, -9.68), 14); gira("latao", [(0, 0), (.035, 0), (.04, .02), (0, .03)], (x, YS + 1.1, -9.97), 10, (90, 0, 0))
cx("lata_azul", (-1.0, YS + 2.82, -6.4), (.05, .42, 2.0), .012, seg=2); por("creme", texto("PISCINA", "bebas", .36, .01, 0), (-1.24, YS + 2.8, -6.4), (0, -90, 0)); cx("lata_azul", (-1.23, YS + 2.8, -6.4), (.02, .42, 2.0), .004)
por("preto", texto("banho antes do mergulho", "yellowtail", .22, .004, 0), (-7.985, YS + 2.4, -7.2), (0, 90, 2)); [lata_bebida(-7.5 + 5 * sorte(), -9 + 5 * sorte(), YS, sorte() < .7) for _ in range(7)]; papeis(-7.6, -2, -8.5, -3.5, YS, 5)
gira("papel", [(.22, 0), (.27, .03), (.3, .06), (.27, .1), (.22, .12), (.18, .1), (.15, .06), (.18, .03), (.22, 0)], (-7.86, YS + 1.75, -8.8), 22, (0, 0, -90)); por("vermelho", texto("BEIRA-MAR", "bebas", .07, .003, 0, 1), (-7.72, YS + 1.98, -8.8), (0, 90, 0))
# ------------------------------- salao da piscina x -1..15.85, z -23.5..-2.5
px(-23.6, -16.2, 16, "S", (), "pis", None); pz(16.0, -23.7, -2.3, "S", (), "pis", None, .3); teto_s(-1, XE, -23.5, -2.5)
chao_s(-1.0, BX0, -23.5, -2.5, "azulejo_a"); chao_s(BX1, XE, -23.5, -2.5, "azulejo_a"); chao_s(BX0, BX1, BZ1_, -2.5, "azulejo_a"); chao_s(BX0, BX1, -23.5, BZ0_, "azulejo_a")
for a, b, c, d in ((-1, BX0, -23.5, -2.5), (BX1, 16, -23.5, -2.5), (BX0, BX1, BZ1_, -2.5), (BX0, BX1, -23.5, BZ0_)): sol(((a + b) / 2, YS - 1.8, (c + d) / 2), (b - a, 3.0, d - c))
# bacia: paredes, raso, rampa e fundo
def par_b(q, mat="pastilha_a"): por(mat, (np.array(q, float), [list(range(len(q)))], None), divide=PASSO if len(q) == 4 else 0)
ZR, ZF = -10.0, -14.0
par_b([(BX0, YR, BZ1_), (BX1, YR, BZ1_), (BX1, YR, ZR), (BX0, YR, ZR)]); par_b([(BX0, YR, ZR), (BX1, YR, ZR), (BX1, YD, ZF), (BX0, YD, ZF)]); par_b([(BX0, YD, ZF), (BX1, YD, ZF), (BX1, YD, BZ0_), (BX0, YD, BZ0_)])
def tira(z0, z1, ya0, ya1, x, l): q = [(x, ya0, z0), (x, ya1, z1), (x, YS, z1), (x, YS, z0)]; par_b(q if l < 0 else q[::-1])
for x, l in ((BX0, -1), (BX1, 1)): tira(BZ1_, ZR, YR, YR, x, l); tira(ZR, ZF, YR, YD, x, l); tira(ZF, BZ0_, YD, YD, x, l)
par_b([(BX0, YD, BZ0_), (BX1, YD, BZ0_), (BX1, YS, BZ0_), (BX0, YS, BZ0_)]); par_b([(BX1, YR, BZ1_), (BX0, YR, BZ1_), (BX0, YS, BZ1_), (BX1, YS, BZ1_)])
sol((7.5, YR - .2, -8), (10, .4, 4)); sol((7.5, YD - .2, -16.5), (10, .4, 5)); RAMPAS.append([BX0, BX1, ZR, YR, ZF, YD])
por("creme", varre(denso([(BX0, BZ0_), (BX0, BZ1_), (BX1, BZ1_), (BX1, BZ0_), (BX0, BZ0_)], PASSO), [(.02, YS - .04), (.05, YS - .02), (.05, YS + .05), (.0, YS + .075), (-.3, YS + .06), (-.32, YS)], False)) if False else None
for a, b in (((BX0 - .16, -12.5), (.36, 13.3)), ((BX1 + .16, -12.5), (.36, 13.3))): cx("creme", (a[0], YS + .02, a[1]), (b[0], .07, b[1]), .025, seg=2, div=PASSO)
for z in (BZ0_ - .16, BZ1_ + .16): cx("creme", (7.5, YS + .02, z), (10.6, .07, .36), .025, seg=2, div=PASSO)
for x in np.arange(4.17, 12, 1.667): chapa(x - .09, x + .09, -9.95, -6.05, YR + .006, "azul"); chapa(x - .09, x + .09, -18.95, -14.05, YD + .006, "azul")
for z, t in ((-8.0, "1,20 m"), (-16.5, "2,80 m")):
    for x, r in ((BX0 - .17, 90), (BX1 + .17, -90)): por("azul", aplica(texto(t, "bebas", .22, .004, 0, 1), r=(-90, 0, 0)), (x, YS + .06, z), (0, r, 0))
    por("azul", texto(t, "bebas", .34, .004, 0, 1), (BX0 + .01, YS - .3, z), (0, 90, 0)); por("azul", texto(t, "bebas", .34, .004, 0, 1), (BX1 - .01, YS - .3, z), (0, -90, 0))
# escadinhas de azulejo nos dois cantos rasos
for x0 in (2.55, 10.45):
    n = 7
    for i in range(n): yt = YS - (i + .5) * 1.2 / n; z = BZ1_ - (i + .5) * 2.4 / n; cx("pastilha_a", (x0 + 1, (yt + YR) / 2, z), (2.0, yt - YR + .001, 2.4 / n + .01), .008, div=PASSO)
    RAMPAS.append([x0, x0 + 2.0, BZ1_, YS, BZ1_ - 2.4, YR])
    for a in (x0 + .05, x0 + 1.95): por("inox", cano(suave([(a, YS, -5.6), (a, YS + .85, -5.7), (a, YS + .75, -6.6), (a, YR + .75, -8.3), (a, YR, -8.6)], 5), .022, 8))
for x in (4.2, 10.8):    # escada de marinheiro no fundo
    [por("inox", cano(suave([(x + l * .24, YS + .02, -19.5), (x + l * .24, YS + .7, -19.35), (x + l * .24, YS + .6, -18.95), (x + l * .24, YS - .3, -18.9), (x + l * .24, YS - 1.9, -18.9)], 5), .02, 8)) for l in (-1, 1)]; [cx("inox", (x, YS - .4 - i * .32, -18.9), (.48, .03, .08), .008) for i in range(5)]
# baleia, trampolim, colunas, cadeira de salva-vidas
fig("baleia", (7.5, YS + 2.25, -23.485), 12.4, 3.72, borda="creme")
def trampolim(x, z, h_, L):
    [tubo("lata_azul", [(x + l * .3, YS, z - 1.6 + d), (x + l * .3, YS + h_, z - 1.6)], .035, 8) for l in (-1, 1) for d in (-.5, .5)]; [tubo("lata_azul", [(x + l * .3, YS, z - .35), (x + l * .3, YS + h_ - .02, z - .35)], .035, 8) for l in (-1, 1)]; tubo("lata_azul", [(x - .34, YS + h_, z - .35), (x + .34, YS + h_, z - .35)], .045, 9)
    V = [(x + l * .24, YS + h_ + .06 - .07 * (k / 10) ** 2 + dy, z - 2.0 + L * k / 10) for k in range(11) for l in (-1, 1) for dy in (0,)]; F = [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] for k in range(10)]; M = dois_lados(np.array(V), F); por("tabua_branca", M); por("tabua_branca", aplica(M, (0, -.045, 0))); [tubo("lata_v", [V[2 * k + j] - np.array([0, .022, 0]) for k in range(11)], .026, 6) for j in (0, 1)]
    [tubo("lata_azul", [(x + l * .42, YS + h_, z - 1.6), (x + l * .42, YS + h_ + .9, z - 1.7), (x + l * .42, YS + h_ + .9, z - .5), (x + l * .42, YS + h_, z - .35)], .022, 7, suaviza=4) for l in (-1, 1)]; sol((x, YS + h_ / 2, z - 1.0), (.9, h_, 1.9))
trampolim(7.5, -19.1, 1.25, 4.4)
for x, z in ((.6, -20.6), (.6, -15.2), (.6, -9.8), (14.3, -20.6), (14.3, -15.2), (14.3, -9.8), (5.0, -4.0), (10.0, -4.0)):
    cx("pastilha", (x, YS + 1.05, z), (.5, 2.1, .5), .03, seg=2, div=PASSO); cx("desc_verde", (x, YS + 3.1, z), (.42, 2.9, .42), .03, seg=2, div=PASSO); cx("creme", (x, YF - .16, z), (.7, .32, .7), .05, seg=2); sol((x, YS + 2.2, z), (.5, 4.5, .5))
for z in (-20.6, -15.2, -9.8): cx("desc_creme", (7.45, YF - .18, z), (16.8, .36, .3), .02, div=PASSO)
def cadeirao(x, z, ry):
    q = loc(x, z, ry, YS); [tubo("tabua_branca", [q(a, 0, b), q(a * .7, 1.7, b * .6)], .035, 6) for a in (-.45, .45) for b in (-.5, .5)]; por("tabua_branca", caixa(.7, .05, .6, .01), q(0, 1.7, 0), (0, ry, 0)); por("tabua_branca", caixa(.7, .7, .04, .01), q(0, 2.1, -.3), (-8, ry, 0)); [por("tabua_branca", caixa(.05, .05, .62, .008), q(a, 1.98, 0), (0, ry, 0)) for a in (-.34, .34)]; [tubo("tabua_branca", [q(-.42 + .04 * i, .35 + i * .38, .47 - i * .05), q(.42 - .04 * i, .35 + i * .38, .47 - i * .05)], .024, 6) for i in range(4)]; sol(q(0, .9, 0), (.9, 1.8, 1.0), ry)
cadeirao(1.3, -12.4, 90); 
def espreg(x, z, ry, ang=35, quebra=False):
    q = loc(x, z, ry, YS); [por("tabua_branca", caixa(.62, .02, .075, .004), q(0, .32, .75 - i * .1), (0, ry, 0)) for i in range(12) if not (quebra and i in (3, 4, 7))]; c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang)); [por("tabua_branca", caixa(.62, .02, .075, .004), q(0, .33 + (i * .1 + .05) * s_, -.42 - (i * .1 + .05) * c), (ang, ry, 0)) for i in range(7)]; [tubo("tabua_branca", [q(a, .3, .8), q(a, .3, -.45), q(a, .3 + .7 * s_, -.45 - .7 * c)], .02, 6) for a in (-.3, .3)]; [tubo("tabua_branca", [q(a, .3, b), q(a, 0, b)], .02, 6) for a in (-.3, .3) for b in (.7, -.4)]; sol((x, YS + .2, z), (.65, .45, 1.5), ry)
for x, z, r, a, b in ((14.9, -18.2, -80, 35, 0), (14.9, -16.9, -96, 0, 1), (15.0, -12.6, -88, 50, 0), (15.0, -7.4, -70, 35, 1), (-.2, -17.6, 84, 35, 0), (3.6, -3.2, 180, 40, 0), (12.0, -3.3, 170, 20, 1)): espreg(x, z, r, a, b)
def guarda_sol(x, z, y, ry=0, fechado=False, tomb=False):
    V = [(0, 2.15, 0)] + [(1.1 * math.cos(a), 1.75 + (.04 if i % 2 else 0), 1.1 * math.sin(a)) for i, a in enumerate(np.linspace(0, 2 * pi, 16, endpoint=False))]; M = rot(70, ry, 0) if tomb else rot(4, ry, 0)
    for k, mt in enumerate(("lencol", "lata_v")): F = [[0, 1 + (i + 1) % 16, 1 + i] for i in range(16) if (i // 2) % 2 == k]; por(mt, dois_lados(np.array(V) @ M.T, F), (x, y + (.5 if tomb else 0), z))
    tubo("tabua_branca", [np.array((x, y + (.5 if tomb else 0), z)) + M @ np.array((0, h_, 0)) for h_ in (0, 2.2)], .02, 7); gira("concreto", [(0, 0), (.24, 0), (.24, .1), (.05, .14), (0, .14)], (x, y, z), 16) if not tomb else None
guarda_sol(15.0, -14.8, YS, 20); guarda_sol(9.2, -16.6, YD, 60, tomb=True); guarda_sol(5.2, -21.2, YS, 0) if False else None
# o que foi parar la dentro: geladeira, colchao, bicicleta, engradado, folha seca, poca
por("lata_branca", caixa(1.4, .62, .62, .05, 3), (4.6, YD + .32, -17.4), (0, 24, 0)); sol((4.6, YD + .32, -17.4), (1.4, .64, .64), 24); por("papelao", caixa(1.3, .18, 1.9, .06, 3), (10.6, YD + .1, -17.8), (0, 30, 0)); caixote(10.2, YD, -15.2, (1.1, .95, .95), 12, colide=True); caixote(10.35, YD + .95, -15.25, (.8, .6, .7), 30); caixote(6.0, YR, -7.2, (1.1, .9, .9), -8); caixote(8.6, YR, -8.8, (1.2, 1.0, 1.0), 16); caixote(8.5, YR + 1.0, -8.85, (.8, .6, .7), -10)
tambor(3.4, -15.0, "lata_azul", YD); tambor(11.7, -13.2, "lata_v", YD + .35) if False else None; tambor(9.3, -8.2, "lata_a", YR); [jornal(3 + 9 * sorte(), -18.6 + 4.2 * sorte(), sorte() * 360, YD + .01) for _ in range(9)]; [lata_bebida(3 + 9 * sorte(), -18.6 + 4.2 * sorte(), YD, sorte() < .8) for _ in range(9)]; [por(("folha_a", "terra")[i % 2], (np.array([(-.04, 0, 0), (0, .01, -.03), (.04, 0, 0), (0, .01, .03)]), [[0, 1, 2, 3], [3, 2, 1, 0]], None), (7.5 + r_ent.normal(0, 2.4), YD + .012, -16.6 + r_ent.normal(0, 1.1)), (0, sorte() * 360, 0)) for i in range(150)]
chapa(5.0, 9.8, -18.0, -14.6, YD + .003, "cafe") if False else None
# placa da piscina e balcaozinho de bar tropical
cx("tabua_branca", (2.2, YS + 1.25, -5.1), (.06, 1.0, 1.5), .012) if False else None; q = loc(1.9, -5.0, 60, YS); [tubo("tabua_branca", [q(a, 0, 0), q(a, 1.7, 0)], .03, 6) for a in (-.6, .6)]; por("tabua_branca", caixa(1.5, .8, .04, .008), q(0, 1.35, .03), (0, 60, 0)); [por(m_, texto(t, "bebas", s_, .004, 0, 1), q(0, h_, .056), (0, 60, 0)) for t, s_, h_, m_ in (("PROIBIDO MERGULHAR", .19, 1.58, "vermelho"), ("EM MANUTENÇÃO", .16, 1.34, "preto"), ("DESDE 1979", .16, 1.14, "preto"))]; sol((1.9, YS + .9, -5.0), (1.3, 1.8, .1), 60)
cx("tabua_azul", (13.4, YS + .55, -3.4), (.5, 1.1, 1.7), .012) if False else None
for x, z in ((3.4, -21.5), (11.6, -21.7), (15.1, -3.2)): palmeira(x, z, 2.0, YS, int(x * 3))
tubo("lata_cinza", [(1.6, YF - .5, -23.4), (1.6, YF - .5, -2.6)], .09, 9); tubo("lata_cinza", [(1.85, YF - .42, -23.4), (1.85, YF - .42, -2.6)], .05, 7); tubo("aco_velho", [(13.4, YF - .5, -23.4), (13.4, YF - .5, -2.6)], .07, 8); [cx("ferro", (x, YF - .24, z), (.03, .5, .03), 0) for x in (1.6, 13.4) for z in np.arange(-22, -3, 3.2)]
for z in (-20.6, -9.8, -4.2) : [tubo("ferro", [(7.5 + d, YF, z + 1.8), (7.5 + d, YF - .5, z + 1.8)], .008, 4) for d in (-.5, .5)]; por("lata_branca", placa([(-.075, .03), (.075, .03), (.04, .075), (-.04, .075)], 1.34, ch=.004), (7.5, YF - .56, z + 1.8), (0, 90, 0))
# ------------------------------- casa de maquinas x -8..-1.2, z -23.5..-17
px(-16.9, -8.2, -1.1, "S", (), None, "maq"); pz(-8.1, -23.7, -16.8, "S", [(-21.6, -20.48, 0, 2.15)], "gar", "maq"); pz(-1.18, -23.7, -16.8, "S", [(-22.4, -21.28, 0, 2.15)], "maq", None, .04, False); px(-23.52, -8.2, -1.1, "S", (), "maq", None, .04, False); chao_s(-8.2, -1.0, -23.5, -17, "concreto"); teto_s(-8, -1.2, -23.5, -17, "concreto"); batente((-21.84, -1.1), 1.12, 2.15, "z", YS, mat="lata_cinza"); batente((-21.04, -8.1), 1.12, 2.15, "z", YS, mat="lata_cinza")
for x in (-6.6, -4.9): gira("lata_verde", [(0, .25), (.5, .25), (.55, .3), (.55, 1.7), (.45, 1.95), (.2, 2.1), (0, 2.1)], (x, YS, -17.9), 26); gira("ferro", [(.56, .6), (.6, .62), (.6, .68), (.56, .7)], (x, YS, -17.9), 26); [cx("ferro", (x + a, YS + .14, -17.9 + b), (.08, .28, .08), .008) for a in (-.35, .35) for b in (-.3, .3)]; cil((x, YS + 1, -17.9), .58, 2.1); gira("branco", [(0, 0), (.09, 0), (.09, .03), (0, .035)], (x, YS + 1.5, -17.34), 18, (90, 0, 0)); cx("vermelho", (x + .02, YS + 1.52, -17.298), (.008, .07, .003), 0, (0, 0, -30)); tubo("aco_velho", [(x, YS + 2.1, -17.9), (x, YF - .5, -17.9), (x, YF - .5, -22.6)], .06, 8)
gira("lata_v", [(0, -1.0), (.6, -1.0), (.62, -.96), (.62, .96), (.6, 1.0), (0, 1.0)], (-3.0, YS + .85, -18.2), 26, (0, 0, 90)); gira("ferro", [(0, 0), (.24, 0), (.26, .03), (.24, .06), (0, .07)], (-3.0, YS + .7, -17.56), 18, (90, 0, 0)); [cx("luz_quente", (-3.0 + d, YS + .7, -17.488), (.04, .22, .004), 0) for d in (-.09, 0, .09)]; [cx("ferro", (-3 + a, YS + .16, -18.2), (.12, .32, .9), .01) for a in (-.6, .6)]; sol((-3.0, YS + .8, -18.2), (2.1, 1.6, 1.3)); tubo("lata_cinza", [(-3.6, YS + 1.4, -18.2), (-3.6, YF, -18.2)], .12, 10)
for i, z in enumerate((-19.4, -20.2)): cx("concreto", (-6.4, YS + .12, z - .4), (1.2, .24, .5), .02); gira("lata_azul", [(0, -.35), (.16, -.35), (.18, -.3), (.18, .2), (.1, .24), (.1, .4), (.2, .42), (.2, .56), (0, .58)], (-6.45, YS + .42, z - .4), 16, (0, 0, 90)) if i == 0 else None
sol((-6.4, YS + .3, -19.8), (1.2, .6, .5)); gira("vermelho", [(.12, -.012), (.15, -.012), (.16, 0), (.15, .012), (.12, .012)], (-1.9, YS + 1.3, -23.2), 20, (90, 0, 0)); [tubo("vermelho", [(-1.9, YS + 1.3, -23.2), (-1.9 + .14 * math.cos(a), YS + 1.3 + .14 * math.sin(a), -23.2)], .009, 5) for a in (.5, 2.6, 4.7)]; tubo("aco_velho", [(-1.9, YS, -23.3), (-1.9, YF, -23.3)], .06, 8); tubo("aco_velho", [(-8, YS + .5, -23.2), (-1.9, YS + .5, -23.2)], .06, 8)
cx("lata_cinza", (-5.2, YS + 1.5, -23.42), (1.0, 1.3, .14), .012); [cx("ferro", (-5.5 + i * .2, YS + 1.75, -23.34), (.05, .16, .05), .006) for i in range(4)]; por("vermelho", texto("PERIGO", "bebas", .14, .004, 0, 1), (-5.2, YS + 1.2, -23.345)); tubo("preto", [(-5.4, YS + 2.15, -23.4), (-5.4, YF, -23.4)], .025, 6)
pendente(-4.6, -20.4, YF, YS + 2.7, "lata_verde"); [cx("papelao", (-7.4, YS + .2 + i * .36, -22.6), (.55, .36, .45), .008, (0, i * 14, 0)) for i in range(2)]
# ------------------------------- garagem x -15.85..-8.2 e rampa pra rua
pz(-16.0, -23.7, 0, "S", (), None, "gar", .3, True, y1=4.3); chao_s(-16, -8.2, -23.6, -16, "concreto"); chao_s(-10.9, -8.0, -16, -11.9, "concreto"); teto_s(-16, -8.2, -23.6, -11.9, "concreto"); teto_s(-16, -10.8, -11.9, -9, "concreto"); pz(-8.1, -16.8, -11.9, "S", (), "gar", None); px(-12.0, -10.9, -8.0, "S", (), None, "gar")
pz(-10.9, -16.0, 0, "S", (), "gar", None, .2, True, y0=-5.0, y1=4.3) if False else None; muro((-10.8, -12.0), (-10.8, 0), -5.0, 4.2, .2, (), [(None, "desc_azul")], ()); px(-9.0, -16, -10.8, "T", (), "gar", None, y0=-.45, y1=4.2); chapa(-16, -10.8, -9, FU, 4.2, "concreto", False)
chapa_r = [(-15.85, YS, -16.0), (-10.9, YS, -16.0), (-10.9, 0, .15), (-15.85, 0, .15)]; por("concreto", (np.array(chapa_r[::-1], float), [[0, 1, 2, 3]], None), divide=PASSO) if False else por("concreto", (np.array([chapa_r[3], chapa_r[2], chapa_r[1], chapa_r[0]], float), [[0, 1, 2, 3]], None), divide=PASSO); RAMPAS.append([-15.9, -10.8, .15, 0, -16.0, YS])
for i in range(22): t = (i + .5) / 22; cx("creme", (-13.4, YS + (0 - YS) * t + .012, -16 + 16 * t), (4.2, .014, .07), 0, (-17.2, 0, 0))
for l in (-15.75, -11.0): cx("amarelo", (l, YS + 2.5 + .12, -8), (.12, .16, 16.8), .01, (-17.36, 0, 0))
_c0 = {k_: len(b[0]) for k_, b in baldes.items()}; _s0 = len(SOL)
carro(-10.2, -21.6, 90, "lata_cinza"); carro(-13.6, -22.0, 84, "lata_v"); carretas = None
tambor(-15.3, -17.0, "lata_a"); tambor(-15.35, -17.7, "lata_azul"); [gira("borracha", [(.18, 0), (.3, 0), (.32, .04), (.32, .12), (.3, .16), (.18, .16)], (-9.0, .0 + i * .165, -13.0), 20) for i in range(5)]; cil((-9.0, .42, -13.0), .33, .84); caixote(-8.9, 0, -14.6, (1.0, .8, .8), 6); caixote(-10.0, 0, -12.7, (.9, .7, .8), -10)
sol((-10.2, .6, -21.6), (1.75, 1.3, 4.3)); sol((-13.6, .6, -22.0), (1.75, 1.3, 4.3), -6)
for k_, b in baldes.items():
    for i in range(_c0.get(k_, 0), len(b[0])): b[0][i] = b[0][i] + np.array([0, YS, 0])
for s_ in SOL[_s0:]: s_[1] += YS
for c_ in CIL[-3:]: c_[1] += YS
cx("lata_azul", (-12.0, YS + 2.9, -16.02), (2.4, .4, .06), .01) if False else None; por("amarelo", texto("SAÍDA", "bebas", .6, .01, 0), (-15.835, YS + 2.4, -17.2), (0, 90, 0)); por("amarelo", texto("BUZINE", "bebas", .4, .01, 0), (-13.4, .25, -8.985)); por("amarelo", texto("2,30 m", "bebas", .3, .01, 0), (-13.4, -.18, -8.985))
for z in (-14.2, -20.4): por("lata_branca", placa([(-.075, .03), (.075, .03), (.04, .075), (-.04, .075)], 1.34, ch=.004), (-12.6, YF - .12, z), (0, 90, 0))
papeis(-15, -9, -20, -14, YS, 8)
