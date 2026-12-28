# ================================================================ o resto do quarteirao: rua a oeste, beco, quintal, banheiro e sobrado do Tonho
import ast
def _empresta(arq, nomes):
    t = ast.parse(open(f"{AQUI}/{arq}.py").read())
    for no in t.body:
        if isinstance(no, ast.FunctionDef) and no.name in nomes: exec(compile(ast.Module([no], []), arq, "exec"), globals())
_empresta("est_dentro", ("loc",)); _empresta("comum_rua", ("poste", "fios", "jornal", "lata_bebida", "caixote", "tambor", "pendente", "entulho", "predios")); _empresta("hot_andares", ("cama", "guarda_roupa", "pia", "lampada")); _empresta("hot_terreo", ("sofa_h", "fogao", "radio", "cadeira_m", "abajur", "panela", "mesinha")); _empresta("hot_rua", ("orelhao", "banco_c")); _empresta("fri_patio", ("caminhao",)); _empresta("hot_predio", ("chapa", "batente")); _empresta("est_predio", ("caixilho",))
r_ent = np.random.default_rng(12); r_f = np.random.default_rng(8); r_q = np.random.default_rng(21); NV = {}
_porq, _solq, _cilq = por, sol, cil
def acima(y, f, *a, **k):
    """chama uma peca pronta num andar de cima"""
    global por, sol, cil
    def p2(mat, M, pos=(0, 0, 0), r=(0, 0, 0), esc=1., **kk): _porq(mat, M, (pos[0], pos[1] + y, pos[2]), r, esc, **kk)
    por = p2; sol = lambda p, t, g=0: _solq((p[0], p[1] + y, p[2]), t, g); cil = lambda p, r, h: _cilq((p[0], p[1] + y, p[2]), r, h)
    try: f(*a, **k)
    finally: por, sol, cil = _porq, _solq, _cilq
def em_grupo(g, f, *a, **k):
    """a mesma peca, mas solta do cenario: o jogo poe e tira"""
    global por, sol, cil
    por = lambda mat, M, pos=(0, 0, 0), r=(0, 0, 0), esc=1., grupo="", **kk: _porq(mat, M, pos, r, esc, grupo=g, **kk); sol = lambda *a_, **k_: None; cil = lambda *a_, **k_: None
    try: f(*a, **k)
    finally: por, sol, cil = _porq, _solq, _cilq

# ---------------------------------------------------------------- rua a oeste: x -44 a -14
XO = -44.
for x in np.arange(XO, -13, 1.0):
    if abs(x + 28) > .6: cx("concreto", (x + .5, .012, 8.66), (.985, .1, .16), .018, seg=2)
cx("ferro", (-27.5, .012, 8.72), (.95, .03, .34), .01); [cx("preto", (-27.88 + i * .085, .03, 8.72), (.04, .012, .28), 0) for i in range(10)]
gira("preto", [(0, .0), (.32, 0), (.32, .012), (.3, .016), (.27, .01), (0, .012)], (-33, 0, 11.2), 28)
ZF = 6.15
def fach(x0, x1, alt, mat, vaos, barra=(.9, "concreto"), esp=.3, cornija="creme"):
    muro((x0, ZF), (x1, ZF), 0, alt, esp, [(a - x0, b - x0, c, d) for a, b, c, d in vaos], [barra, (None, mat)], (), reveste=cornija); por(cornija, varre(denso([(x1, ZF + .15), (x0, ZF + .15)], .8)[::1][::-1][::-1], [(0, alt - .42), (.05, alt - .4), (.08, alt - .3), (.2, alt - .22), (.24, alt - .1), (.24, alt), (0, alt)]))
    [por("preto", quadro(b - a, d - c), ((a + b) / 2, (c + d) / 2, ZF - .13)) for a, b, c, d in vaos]; por("concreto", caixa(x1 - x0, .12, 6, 0), ((x0 + x1) / 2, alt - .05, ZF - 3), divide=1.4)
def rolo(x0, x1, h_, mat, z=ZF + .02): n = 22; por(mat, varre([(x0, z), (x1, z)][::1], [(.02 * abs(math.sin(i * pi / 3)), i * h_ / (n * 3)) for i in range(n * 3 + 1)])); cx("ferro", ((x0 + x1) / 2, h_ + .08, z + .1), (x1 - x0 + .1, .2, .2), .015); cx("ferro", ((x0 + x1) / 2, .5, z + .06), (.16, .03, .05), .008)
def janela(x0, x1, y0, y1, mat="tabua_verde", acesa=False):
    c = (x0 + x1) / 2; w = x1 - x0; h_ = y1 - y0
    for l in (-1, 1):   # duas folhas de veneziana
        cx(mat, (c + l * w / 4, y0 + h_ / 2, ZF + .06), (w / 2 - .02, h_ - .02, .035), .006)
        for k in range(int(h_ / .11) - 1): cx(mat, (c + l * w / 4, y0 + .12 + k * .11, ZF + .085), (w / 2 - .14, .02, .05), .003, (35, 0, 0))
        if acesa: cx("luz_quente", (c + .012 * l, y0 + h_ / 2, ZF + .055), (.012, h_ - .1, .01), 0)
    cx("creme", (c, y0 - .05, ZF + .22), (w + .25, .09, .2), .025, seg=2); moldura("creme", [(x0 - .06, y0), (x0 - .06, y1 + .06), (x1 + .06, y1 + .06), (x1 + .06, y0)], ZF + .17, .045, True)
# alfaiataria, dois andares (e em cima dela que a Celine alugou quarto)
fach(-24.6, -16.4, 7.3, "desc_azul", [(-24.0, -21.2, 0, 2.9), (-20.2, -19.1, 0, 2.6), (-18.6, -16.9, .9, 2.6), (-23.6, -22.4, 4.1, 5.9), (-21.2, -20.0, 4.1, 5.9), (-18.6, -17.4, 4.1, 5.9)]); rolo(-24.0, -21.2, 2.9, "lata_verde"); rolo(-18.6, -16.9, 2.6, "lata_a"); cx("tabua_verde", (-19.65, 1.3, ZF + .02), (1.06, 2.56, .06), .008); [por("tabua_verde", placa(arred(-.38, a, .38, b, .03, 3), .03, [arred(-.28, a + .1, .28, b - .1, .02, 3)], ch=.006), (-19.65, 0, ZF + .06)) for a, b in ((.25, 1.1), (1.2, 2.4))]; gira("latao", [(0, 0), (.03, .02), (.035, .05), (0, .07)], (-19.25, 1.15, ZF + .08), 12, (90, 0, 0))
janela(-23.6, -22.4, 4.1, 5.9); janela(-21.2, -20.0, 4.1, 5.9, acesa=True); janela(-18.6, -17.4, 4.1, 5.9)
por("lata_branca", placa(arred(-2.0, -.42, 2.0, .42, .1, 4), .08, ch=.012), (-21.0, 3.45, ZF + .34)); por("preto", texto("Alfaiataria Rezende", "yellowtail", .5, .02, .002), (-21.0, 3.42, ZF + .39)); [tubo("ferro", [(-21 + d, 3.85, ZF + .3), (-21 + d, 4.02, ZF + .16)], .012, 5) for d in (-1.6, 1.6)]
cx("lata_branca", (-24.1, 3.9, ZF + .4), (.62, .42, .5), .03, seg=2); tubo("lata_cinza", [(-16.65, 7.2, ZF + .22), (-16.65, .3, ZF + .22), (-16.65, .12, ZF + .36)], .045, 8)
# terreno baldio com tapume e o ponto de onibus na frente
for i in range(17): x = -32.0 + i * .46; cx("tabua_crua" if i % 5 else "tabua_azul", (x, 1.12 + .03 * math.sin(i * 7), ZF + .05), (.43, 2.2 + r_q.random() * .18, .03), .005, (0, 0, r_q.normal(0, .8)))
[cx("viga", (-28.3, y, ZF), (7.9, .1, .06), .01) for y in (.45, 1.8)]; sol((-28.3, 1.6, ZF), (8.0, 3.2, .3))
por("vermelho", texto("VENDE-SE", "bebas", .62, .004, 0), (-30.2, 1.35, ZF + .075)); pixo("falar com ninguém", .3, "preto", (-30.1, .98, ZF + .075), (0, 0, 3)); [fig(n_, (x, 1.45, ZF + .078 + .001 * i), .56, .82, (0, 0, g_)) for i, (n_, x, g_) in enumerate((("cartaz_ouro", -27.6, 2), ("cartaz_ouro", -27.0, -3), ("cartaz_circo", -26.3, 1), ("cartaz_baile", -25.7, -2), ("cartaz_ouro", -25.1, 4)))]
arvore(-29.5, 3.4, 7.2, 61, 3.0, 620); arvore(-26.4, 1.0, 6.4, 62, 2.6, 480); entulho(-28, 3.5, 3, 2, 40, .6); por("terra", caixa(8.2, .1, 6.5, 0), (-28.3, -.03, 3.0), divide=1.4)
# galpao da esquina
fach(-44, -32.4, 5.6, "ocre", [(-43.0, -39.4, 0, 3.5), (-37.8, -34.2, 0, 3.5)]); rolo(-43.0, -39.4, 3.5, "lata_cinza"); rolo(-37.8, -34.2, 3.5, "lata_cinza"); por("branco", texto("FERRAGENS UNIÃO", "bebas", .82, .05, .006), (-38.4, 4.35, ZF + .17)); fig("muro_pintado", (-38.6, 1.6, ZF + .16), 1.3, .9) if False else None; por("telha", caixa(11.8, .08, 6.4, 0), (-38.2, 6.4, ZF - 3.0), (-14, 0, 0), divide=1.4)
for x0, x1, h_ in ((-44, -32.4, 5.6), (-24.6, -16.4, 7.3)): sol(((x0 + x1) / 2, h_ / 2, ZF - .3), (x1 - x0, h_, .7))
# ponta oeste: onibus velho atravessado e cavalete
def _onib(): pass
_empresta("comum_rua", ("onibus",)); onibus(-45.6, 11.6, 88, "GARAGEM", "vagao_c", "vagao_a"); sol((-44.4, 2, 7.0), (.5, 4, 2.4)); sol((-44.4, 2, 11.5), (.4, 4, 10)); cx("tijolo", (-44.4, 1.6, 7.3), (.3, 3.2, 2.6), .02, div=PASSO)
for z in (8.9, 12.6): q = loc(-42.6, z, 88 + z); [por("lata_a", caixa(1.5, .16, .03, .006), q(0, y, 0), (0, 88 + z, 0)) for y in (.95, .65)]; [tubo("ferro", [q(a, 0, b), q(a, 1.05, 0)], .016, 5) for a in (-.6, .6) for b in (-.25, .25)]; por("luz_vermelha", esfera(.05, 9, 6), q(-.6, 1.12, 0)); sol((-42.6, .5, z), (1.5, 1, .4), 88 + z)
# muro do lado de la, com portao e um predio baixo
cx("tijolo", (-18.2, 1.55, 15.9), (8.0, 3.1, .36), .02, div=PASSO); cx("concreto", (-18.2, 3.14, 15.9), (8, .1, .5), .04, seg=2); [cx("concreto", (x, 1.6, 15.84), (.34, 3.2, .5), .04, seg=2, div=PASSO) for x in (-18, -22)]
muro((-22.3, 15.9), (-33.0, 15.9), 0, 6.4, .3, [(1.2, 4.6, 0, 3.0), (6.2, 7.3, 0, 2.6), (8.2, 9.6, 1.0, 2.6), (1.8, 3.0, 3.9, 5.5), (5.0, 6.2, 3.9, 5.5), (8.2, 9.4, 3.9, 5.5)], [(.8, "granilite"), (None, "creme")], (), reveste="ocre")
[por("preto", quadro(b - a, d - c), (-22.3 - (a + b) / 2, (c + d) / 2, 16.02), (0, 180, 0)) for a, b, c, d in ((1.2, 4.6, 0, 3.0), (6.2, 7.3, 0, 2.6), (8.2, 9.6, 1.0, 2.6), (1.8, 3.0, 3.9, 5.5), (5.0, 6.2, 3.9, 5.5), (8.2, 9.4, 3.9, 5.5))]
n = 22; por("lata_a", varre([(-23.5, 15.86), (-26.9, 15.86)], [(.02 * abs(math.sin(i * pi / 3)), i * 3.0 / (n * 3)) for i in range(n * 3 + 1)])); cx("tabua_azul", (-29.05, 1.3, 15.86), (1.06, 2.56, .06), .008); [cx("tabua_azul", (-22.3 - c_, 4.7, 15.84), (1.18, 1.58, .05), .008) for c_ in (2.4, 5.6, 8.8)]; [cx("ferro", (-31.2 + d, 1.8, 15.78), (.025, 1.6, .025), .003) for d in np.arange(-.65, .66, .13)]; cx("creme", (-27.65, 6.45, 15.78), (10.9, .22, .5), .05, seg=2, div=PASSO); cx("creme", (-27.65, 3.45, 15.72), (10.8, .12, .2), .03, seg=2, div=PASSO)
por("vermelho", texto("FARMÁCIA", "bebas", .6, .05, .006), (-25.2, 3.72, 15.72), (0, 180, 0)); por("luz_vermelha", placa([(-.1, -.3), (.1, -.3), (.1, -.1), (.3, -.1), (.3, .1), (.1, .1), (.1, .3), (-.1, .3), (-.1, .1), (-.3, .1), (-.3, -.1), (-.1, -.1)], .1, ch=.01), (-28.05, 3.0, 15.3), (0, 90, 0)); tubo("ferro", [(-28.05, 3.0, 15.75), (-28.05, 3.0, 15.35)], .02, 6)
cx("tijolo", (-38.6, 1.35, 15.9), (11.2, 2.7, .36), .02, div=PASSO); cx("concreto", (-38.6, 2.74, 15.9), (11.2, .1, .5), .04, seg=2); pixo("volta logo, trem", .7, "branco", (-36.4, 1.4, 15.71), (0, 180, 3)); pixo("aqui jaz o ponto final", .45, "preto", (-40.6, 1.6, 15.71), (0, 180, -2))
arvore(-37.5, 18.0, 7.0, 63, 3.0, 640); arvore(-20.0, 18.2, 6.4, 64, 2.8, 560); sol((-29.2, 2, 15.88), (30, 4, .5))
# postes, fios, arvores de calcada
poste(-19.6, 8.25); poste(-33.4, 8.25); fios((-6.4, 7.6, 8.3), (-19.6, 7.65, 8.25)); fios((-19.6, 7.65, 8.25), (-33.4, 7.65, 8.25)); fios((-33.4, 7.65, 8.25), (-48, 7.8, 8.4)); arvore(-24.8, 7.9, 5.4, 65, 2.1, 460); arvore(-36.8, 7.9, 5.8, 66, 2.3, 480); cil((-24.8, 1, 7.9), .2, 2); cil((-36.8, 1, 7.9), .2, 2)
# orelhao sem fone, banca fechada, abrigo do ponto
orelhao(-22.6, 7.95, 0); tubo("inox", [(-22.77, 1.3, 7.86), (-22.8, 1.05, 7.95), (-22.74, .86, 7.98)], .009, 6, suaviza=5); [tubo("fio", [(-22.74, .86, 7.98), (-22.74 + d, .78, 8.0 + d)], .003, 4) for d in (-.02, .015, .03)]
BX, BZ = -17.8, 7.62
cx("lata_verde", (BX, 1.2, BZ), (2.7, 2.2, 1.5), .03, seg=2, div=PASSO); cx("lata_verde", (BX, 2.42, BZ + .05), (3.0, .16, 1.9), .05, seg=2); cx("ferro", (BX, .06, BZ), (2.74, .12, 1.54), .01); [cx("lata_cinza", (BX, .5 + i * .115, BZ + .765), (2.3, .1, .02), .004) for i in range(13)]; por("creme", texto("REVISTAS", "bebas", .3, .012, 0), (BX, 2.18, BZ + .79)); [fig(n_, (BX + d, 1.25, BZ + .785), .36, .52, (0, 0, g_)) for n_, d, g_ in (("cartaz_ouro", -.7, 2), ("cartaz_baile", .2, -2), ("cartaz_ouro", .75, 1))]; sol((BX, 1.25, BZ), (2.8, 2.5, 1.55)); [jornal(BX - 1.1 + i * .3, BZ + 1.0 + .1 * (i % 2), i * 40, .01 + i * .004) for i in range(4)]
PX, PZ = -30.6, 7.25
cx("concreto", (PX, 2.55, PZ), (4.6, .16, 1.7), .04, seg=2, div=PASSO); [cx("concreto", (PX + d, 1.25, PZ - .6), (.18, 2.5, .26), .03, seg=2) for d in (-1.9, 1.9)]; cx("concreto", (PX, .46, PZ - .5), (3.4, .08, .42), .02, seg=2); [cx("concreto", (PX + d, .22, PZ - .5), (.12, .44, .36), .02) for d in (-1.4, 0, 1.4)]; por("azul", placa(arred(-.22, -.3, .22, .3, .05, 3), .02, ch=.004), (PX + 2.6, 2.3, PZ + .5)); por("branco", texto("ÔNIBUS", "bebas", .15, .006, 0), (PX + 2.6, 2.3, PZ + .515)); tubo("lata_cinza", [(PX + 2.6, 0, PZ + .48), (PX + 2.6, 2.6, PZ + .48)], .025, 8); por("luz_fria", caixa(1.1, .04, .1, .01), (PX, 2.45, PZ)); sol((PX, .25, PZ - .5), (3.4, .5, .45)); [cil((PX + d, 1.25, PZ - .6), .14, 2.5) for d in (-1.9, 1.9)]; fig("cartaz_ouro", (PX, 1.55, PZ - .78), .9, 1.3) if False else None
for x, z, s in ((-24.0, 6.8, 1.1), (-23.5, 6.9, .9), (-34.0, 6.9, 1.0), (-15.0, 5.2, 1.1), (-15.5, 4.7, .9)): saco(x, z, s)
carro(-39.0, 14.3, 180, "preto"); sol((-39.0, .6, 14.3), (4.3, 1.3, 1.75)); carro(-24.6, 9.75, 3, "pint_g"); sol((-24.6, .6, 9.75), (4.3, 1.3, 1.75), 3); carro(-32.6, 14.5, 181, "pint_a"); sol((-32.6, .6, 14.5), (4.3, 1.3, 1.75)); carro(-16.8, 14.45, 0, "pint_b"); sol((-16.8, .6, 14.45), (4.3, 1.3, 1.75))
tambor(-20.9, 14.9, "lata_azul"); tambor(-20.3, 15.1, "lata_a"); caixote(-13.6, 0, 9.4, (1.1, .9, .8), 14); caixote(-12.9, 0, 10.4, (.8, .7, .7), -22)
for i in range(18): jornal(-42 + r_q.random() * 28, 7 + r_q.random() * 8, r_q.random() * 360)
for i in range(16): lata_bebida(-42 + r_q.random() * 28, 6.8 + r_q.random() * 8.4, deitada=i % 3 > 0)

# ---------------------------------------------------------------- beco entre a alfaiataria e o sobrado: x -16.2 a -14.05
muro((-14.05, 6.0), (-14.05, -10.0), 0, 6.3, .3, (), (), [(1.0, "concreto"), (None, "tijolo")]); muro((-16.25, -10.0), (-16.25, 6.0), 0, 6.3, .3, (), (), [(1.4, "concreto"), (None, "tijolo")]) 
muro((-16.3, -4.6), (-14.0, -4.6), 0, 3.4, .25, (), [(None, "tijolo")], ()); tubo("lata_cinza", [(-16.0, 6.2, 1.0), (-16.0, .4, 1.0), (-15.85, .15, 1.0)], .05, 8); tubo("fio", [(-14.22, 4.6, 3.4), (-14.24, 3.0, 3.3), (-14.22, 1.75, 3.42)], .008, 5, suaviza=4); tubo("fio", [(-14.22, 1.2, 3.42), (-14.3, .7, 3.5), (-14.5, .03, 3.7), (-14.8, .012, 3.6)], .008, 5, suaviza=5); [tubo("cobre", [(-14.22, 1.75, 3.42), (-14.24 + d, 1.68, 3.44 + d)], .002, 3) for d in (-.012, .012)]
por("lata_cinza", caixa(.3, .4, .14, .02, 2), (-14.28, 1.95, 3.4), (0, 90, 0)); tambor(-15.7, -3.6, "lata_v"); caixote(-14.9, 0, -3.7, (.9, .8, .8), 9); [saco(-15.7 + .5 * i, -2.4 + .2 * (i % 2), .9) for i in range(3)]; por("luz_quente", esfera(.06, 10, 7), (-15.9, 3.1, 2.6)); gira("ferro", [(.02, .1), (.05, .08), (.16, .0), (.15, 0), (.04, .07)], (-15.9, 3.12, 2.6), 16); tubo("ferro", [(-16.1, 3.4, 2.6), (-15.95, 3.45, 2.6), (-15.9, 3.2, 2.6)], .012, 6); jornal(-15.0, 1.2, 40); jornal(-15.6, 4.3, 110)

# ---------------------------------------------------------------- fundos do bar: parede de tras, banheiro
YS_ = 3.36       # piso do sobrado
muro((8.2, -10.6), (-8.3, -10.6), 0, 3.9, .3, [(1.7, 2.9, 0, 2.3), (5.3, 6.6, 1.15, 2.2)], [(.9, "concreto"), (None, "desc_creme")], (), topo="concreto"); por("concreto", caixa(16.6, .12, 4.4, 0), (0, 3.86, -8.4), divide=1.4)
muro((8.3, -6.2), (8.3, -20.2), 0, 3.4, .3, (), [(None, "tijolo")], (), topo="concreto")
batente((5.9, -10.6), 1.2, 2.3, esp=.36); 
muro((4.2, -10.45), (4.2, -6.3), 0, 2.65, .16, [(1.38, 2.58, 0, 2.2)], (), [(1.5, "azulejo"), (None, "parede_verde")], colide=True)       # lado do corredor
muro((4.2, -6.3), (4.2, -10.45), 0, 2.65, .14, [(4.15 - 2.58, 4.15 - 1.38, 0, 2.2)], (), [(None, "azulejo_a")], colide=False); batente((-8.47, 4.2), 1.2, 2.2, "z", esp=.26)
muro((4.1, -6.4), (.6, -6.4), 0, 2.65, .12, (), (), [(None, "azulejo_a")]) if False else None
por("azulejo_a", (np.array([(.6, 0, -6.4), (4.12, 0, -6.4), (4.12, 2.65, -6.4), (.6, 2.65, -6.4)]), [[0, 1, 2, 3][::-1]], [[(0, 0), (3.5, 0), (3.5, -2.6), (0, -2.6)][::-1]]), divide=PASSO); por("azulejo_a", (np.array([(.6, 0, -10.42), (.6, 0, -6.4), (.6, 2.65, -6.4), (.6, 2.65, -10.42)]), [[0, 1, 2, 3][::-1]], [[(0, 0), (4, 0), (4, -2.6), (0, -2.6)][::-1]]), divide=PASSO)
muro((.6, -10.44), (4.12, -10.44), 0, 2.65, .06, [(8.2 - 6.6 - .6, 8.2 - 5.3 - .6, 1.15, 2.2)], [(None, "azulejo_a")], (), colide=False, reveste="azulejo_a"); chapa(.6, 4.12, -10.42, -6.4, 0.004, "pastilha_a"); chapa(.6, 4.12, -10.42, -6.4, 2.65, "teto", False); sol((.5, 1.4, -8.4), (.2, 2.8, 4.2)); sol((2.4, 2.75, -8.4), (3.8, .2, 4.2))
cx("tabua_verde", (2.25, 1.68, -10.95), (.62, 1.0, .03), .006, (0, 62, 0))      # folha da janela, escancarada pro quintal
pia(1.45, -6.45, 180, 0); por("polimero", quadro(.7, .55), (1.45, 1.62, -6.425), (0, 180, 0)); [cx("latao", (1.45 + a, 1.62 + b, -6.44), (w, h_, .02), .004) for a, b, w, h_ in ((0, .285, .74, .03), (0, -.285, .74, .03), (.36, 0, .03, .6), (-.36, 0, .03, .6))]; cx("latao", (1.62, .9, -6.66), (.13, .012, .018), .003, (0, 30, 0)); cx("lamina", (1.55, .9, -6.61), (.09, .003, .02), 0, (0, 200, 0)); cx("branco", (1.22, .905, -6.62), (.09, .03, .06), .012, seg=2)
gira("branco", [(0, 0), (.13, 0), (.12, .14), (.19, .36), (.2, .4), (.15, .41), (.12, .3), (0, .26)], (3.4, 0, -9.9), 20); por("branco", caixa(.42, .34, .17, .03, 3), (3.4, .62, -10.28)); sol((3.4, .3, -10.0), (.5, .7, .7)); cx("azulejo_a", (1.15, .06, -9.7), (1.0, .12, 1.4), .02); tubo("inox", [(.7, 2.0, -9.9), (.95, 2.1, -9.9), (.95, 2.02, -9.9)], .014, 7); gira("inox", [(0, .02), (.07, 0), (.02, .05), (0, .05)], (.95, 1.97, -9.9), 14)
pendente(2.4, -8.4, 2.65, 2.25, "lata_branca", r=.18)

# ---------------------------------------------------------------- quintal: x -14 a 8.2, z -10.75 a -20
QN = -20.
muro((-14.05, -10.0), (-14.05, QN), 0, 3.4, .3, (), (), [(None, "tijolo")], topo="concreto"); muro((8.2, QN), (-14.1, QN), 0, 3.0, .3, (), (), [(1.0, "concreto"), (None, "tijolo")], topo="concreto")
for i in range(160): a = r_q.random(); por("verde" if i % 3 else "branco", (np.array([[-.03, 0, 0], [.03, 0, 0], [.01, .05 + a * .07, 0], [0, 0, .015]]), [[0, 1, 2], [1, 3, 2], [3, 0, 2]], None), (-13.8 + r_q.random() * 21.6, 3.0, QN + r_q.random() * .2 - .1), (0, a * 360, r_q.random() * 40 - 20))
# sobrado por fora: costas (z -10) com porta la em cima, e a parede que sobe por cima do bar
muro((-8.3, -10.0), (-14.0, -10.0), 0, 6.5, .3, [(.65, 1.8, YS_, YS_ + 2.15), (3.4, 4.5, YS_ + 1.0, YS_ + 2.1)], [(1.0, "concreto"), (None, "desc_verde")], (), topo="concreto"); cx("tabua_azul", (-8.93, YS_ + 1.06, -10.62), (.03, 2.08, 1.08), .006) ; [por("ferro", caixa(.02, 1.1, .02, 0), (-11.75 - .1 + d, YS_ + 1.55, -10.12)) for d in np.arange(-.45, .7, .15)]
muro((-8.3, 5.9), (-8.3, -10.0), 3.5, 6.5, .3, (), [(None, "desc_verde")], (), topo="concreto"); por("telha", caixa(6.4, .09, 9.0, 0), (-11.15, 7.2, 1.6), (12, 0, 0), divide=1.2); por("telha", caixa(6.4, .09, 8.2, 0), (-11.15, 7.2, -6.6), (-12, 0, 0), divide=1.2)
# escada de concreto encostada nas costas do bar, subindo pra oeste
EX0, EX1, EZ = -1.6, -7.2, -11.45; nE = 20
for i in range(nE): x = EX0 + (EX1 - EX0) * (i + .5) / nE; yt = YS_ * (i + 1) / nE; cx("concreto", (x, yt / 2, EZ), (abs(EX1 - EX0) / nE + .01, yt, 1.3), .012)
cx("concreto", (-8.65, YS_ - .1, -11.1), (2.9, .2, 2.0), .02, div=PASSO); [cx("concreto", (x, (YS_ - .2) / 2, -11.9), (.24, YS_ - .2, .24), .02) for x in (-7.5, -9.9)]; sol((-8.65, YS_ - .1, -11.1), (2.9, .2, 2.0)); [sol((EX0 + (EX1 - EX0) * k, YS_ * k / 2 - .15, EZ - .62), (.7 * 0 + 1.2, YS_ * k, .1)) for k in (.35, .55, .75, .95)]
tubo("ferro", [(EX0, .95, EZ - .6), (EX1, YS_ + .95, EZ - .6), (-10.05, YS_ + .95, EZ - .6), (-10.05, YS_ + .95, -10.2)], .024, 7); [tubo("ferro", [(EX0 + (EX1 - EX0) * k, YS_ * k, EZ - .6), (EX0 + (EX1 - EX0) * k, YS_ * k + .95, EZ - .6)], .014, 5) for k in np.linspace(.03, 1, 9)]; [tubo("ferro", [(x, YS_, EZ - .6), (x, YS_ + .95, EZ - .6)], .014, 5) for x in (-7.9, -8.6, -9.3, -10.05)]; sol((-8.6, YS_ + .55, EZ - .66), (3.0, 1.1, .08)); sol((-10.1, YS_ + .55, -11.1), (.08, 1.1, 1.8))
RAMPA_BAR = [EX0, EX1, EZ, 1.3, YS_]
# quadro de luz, na parede de baixo do sobrado
cx("lata_cinza", (-12.2, 1.55, -10.22), (.62, .8, .16), .02, seg=2); cx("lata_cinza", (-11.72, 1.55, -10.42), (.03, .78, .56), .008, (0, 25, 0)); cx("preto", (-12.2, 1.55, -10.31), (.5, .68, .01), 0); [por("branco", torno([(0, 0), (.035, 0), (.04, .03), (.025, .05), (0, .05)], 14), (-12.36 + (i % 2) * .16, 1.75 - (i // 2) * .15, -10.315), (-90, 0, 0)) for i in range(5)]; tubo("lata_cinza", [(-12.2, 1.95, -10.2), (-12.2, 6.3, -10.2)], .03, 7); por("vermelho", texto("NÃO MEXER", "bebas", .1, .003, 0), (-12.2, 2.05, -10.16), (0, 180, 0)); gira("latao", [(0, 0), (.02, 0), (.02, .03), (0, .03)], (-12.2, 1.45, -10.32), 10, (-90, 0, 0))
# tanque, varal, engradado, galinheiro, geladeira velha, bananeira
cx("concreto", (7.45, .45, -11.4), (1.3, .9, .7), .04, seg=2); cx("preto", (7.45, .902, -11.4), (1.0, .01, .45), 0); sol((7.45, .45, -11.4), (1.3, .9, .7)); tubo("lata_cinza", [(7.45, 1.5, -10.78), (7.45, 1.5, -11.1), (7.45, 1.38, -11.12)], .016, 7)
for z in (-14.2, -15.2): tubo("fio", catenaria((-6.5, 2.35, z), (3.6, 2.35, z), .22, 16), .006, 4)
[tubo("ferro", [(x, 0, -14.7), (x, 2.4, -14.7)], .03, 8) for x in (-6.5, 3.6)]; [tubo("ferro", [(x, 2.35, -14.0), (x, 2.35, -15.4)], .02, 6) for x in (-6.5, 3.6)]; [cil((x, 1.2, -14.7), .1, 2.4) for x in (-6.5, 3.6)]
def roupa(x, z, w, h_, mat):   # pano pendurado, com barriga e dobra
    n, m_ = 8, 8; V = np.array([((i / n - .5) * w, -(j / m_) * h_, .05 * math.sin(i * 1.9 + x) * (j / m_) + .03 * math.sin(i * .8 + j * .5)) for j in range(m_ + 1) for i in range(n + 1)]); y = 2.2 + .02 * abs(x) * .3; F = [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(m_) for i in range(n)]; por(mat, dois_lados(V, F), (x, y - .05, z)); [cx("caixote", (x + d * w * .42, y - .03, z), (.02, .07, .02), .003) for d in (-1, 1)]
for x, z, w, h_, mt in ((-5.2, -14.2, 1.5, 1.5, "lencol"), (-3.3, -14.2, .6, .8, "branco"), (-2.3, -15.2, 1.6, 1.6, "lencol"), (-.4, -14.2, .55, .75, "azul"), (.6, -15.2, .9, .9, "papel"), (2.0, -14.2, 1.4, 1.45, "colcha"), (-5.6, -15.2, .5, .8, "vermelho")): roupa(x, z, w, h_, mt)
for i, (x, z, n_) in enumerate(((7.3, -13.2, 4), (7.3, -13.75, 2), (6.75, -13.3, 1), (-1.9, -10.95 - .9, 0), (7.35, -14.3, 3), (3.6, -11.1, 3), (3.05, -11.1, 1))):
    if n_: [engradado(x, k * .302, z, ("lata_a", "vermelho", "lata_verde")[(i + k) % 3], 3 * math.sin(i * 5 + k)) for k in range(n_)]; sol((x, .151 * n_, z), (.52, .302 * n_, .42))
cx("lata_branca", (-13.4, .85, -14.0), (.72, 1.7, .68), .06, seg=3); cx("ferro", (-13.02, 1.1, -13.78), (.03, .4, .03), .008); sol((-13.4, .85, -14.0), (.75, 1.7, .7)); tambor(-13.4, -15.2, "lata_azul"); tambor(-13.3, -16.0, "lata_v")
GX_, GZ_ = -10.6, -18.6
[tubo("viga", [(GX_ + a, 0, GZ_ + b), (GX_ + a, 1.7, GZ_ + b)], .04, 5) for a in (-1.6, 0, 1.6) for b in (-1.0, 1.0)]; por("zinco", caixa(3.6, .04, 2.5, .005), (GX_, 1.75, GZ_), (6, 0, 0), divide=.8); [tubo("ferro", [(GX_ - 1.6 + k * .2, 0, GZ_ + 1.0), (GX_ - 1.6 + k * .2, 1.65, GZ_ + 1.0)], .004, 3) for k in range(17)]; [tubo("ferro", [(GX_ - 1.6, .15 + k * .2, GZ_ + 1.0), (GX_ + 1.6, .15 + k * .2, GZ_ + 1.0)], .004, 3) for k in range(8)]; cx("tabua_crua", (GX_, .8, GZ_ - .5), (3.0, .05, .3), .006); por("palha", caixa(3.1, .08, 1.9, .03), (GX_, .04, GZ_)); sol((GX_, .9, GZ_), (3.4, 1.8, 2.2))
for i in range(5):   # galinha dormindo
    x = GX_ - 1.2 + i * .55; por(("branco", "terra", "caixote")[i % 3], aplica(esfera(.13, 12, 8, .9), esc=(1.25, 1, 1)), (x, .95, GZ_ - .5)); por(("branco", "terra", "caixote")[i % 3], esfera(.055, 9, 6), (x + .12, 1.06, GZ_ - .45)); por("vermelho", esfera(.02, 6, 4), (x + .13, 1.12, GZ_ - .45))
def bananeira(x, z, alt, seed):
    r = np.random.default_rng(seed); gira("planta", [(.13, 0), (.1, alt * .5), (.07, alt), (0, alt + .05)], (x, 0, z), 12); cil((x, .8, z), .15, 1.6)
    for i in range(9):
        a = i * 2.4 + r.random(); L = 1.5 + r.random() * .5; d = np.array([math.cos(a), 0, math.sin(a)]); b = np.array([x, alt, z]); pts = suave([b, b + d * L * .4 + [0, .75, 0], b + d * L * .8 + [0, .55, 0], b + d * L * 1.1 + [0, -.25, 0]], 4); lat = np.cross(d, [0, 1, 0]); w = np.interp(np.linspace(0, 1, len(pts)), [0, .15, .5, .85, 1], [.02, .12, .24, .16, .01]); V = []
        for q, ww in zip(pts, w): V += [q - lat * ww + [0, .05, 0], q, q + lat * ww + [0, .05, 0]]
        F = [f for j in range(len(pts) - 1) for f in ([j * 3, j * 3 + 1, j * 3 + 4, j * 3 + 3], [j * 3 + 1, j * 3 + 2, j * 3 + 5, j * 3 + 4])]; por("planta", dois_lados(np.array(V), F))
bananeira(-4.6, -18.9, 2.3, 1); bananeira(-3.4, -19.2, 2.8, 2); bananeira(5.8, -18.8, 2.5, 3); por("terra", caixa(5, .06, 2.2, .02), (-4, .01, -18.9)); por("terra", caixa(3.4, .06, 2.2, .02), (6, .01, -18.9)); arvore(1.4, -21.8, 7.4, 67, 3.2, 700); caixote(1.6, 0, -18.6, (1.2, 1.0, .9), 12); caixote(2.7, 0, -18.9, (.9, .8, .8), -18); caixote(1.8, 1.0, -18.6, (.7, .5, .6), 30); caixote(-2.0, 0, -16.9, (1.1, .9, .8), 25); caixote(-8.4, 0, -14.6, (1.2, .95, .9), -14)
# o cordao de lampadas que acende de uma vez
for z in (-13.0, -16.6): tubo("fio", catenaria((-13.9, 3.3, z), (8.1, 3.3, z), .5, 24), .008, 4)
LAMPADAS = [(x, 3.3 - .5 * (1 - ((x + 2.9) / 11) ** 2) - .12, z) for z in (-13.0, -16.6) for x in np.arange(-11.5, 7.6, 3.1)]
for x, y, z in LAMPADAS: gira("ferro", [(0, .05), (.022, .05), (.022, .1), (0, .11)], (x, y, z), 9); por("luz_lampada", esfera(.042, 9, 6), (x, y + .02, z))

# ---------------------------------------------------------------- sobrado do Tonho por dentro: x -13.9 a -8.45, z -9.85 a 5.95, piso 3.36
SX0, SX1 = -13.9, -8.45; YT = 2.85; ym = YS_
sol((-11.15, YS_ - .12, -2.0), (5.8, .24, 16.2)); sol((-11.15, YS_ + YT + .1, -2.0), (5.8, .2, 16.2))
def comodo(z0, z1, mat, piso_, faixa=None): 
    chapa(SX0, SX1, z0, z1, YS_ + .005, piso_); chapa(SX0, SX1, z0, z1, YS_ + YT, "forro", False)
    F_ = [(YS_ + 1.0, faixa), (None, mat)] if faixa else [(None, mat)]
    muro((SX1, z0), (SX1, z1), YS_, YS_ + YT, .02, (), F_, (), colide=False); muro((SX0, z1), (SX0, z0), YS_, YS_ + YT, .02, (), F_, (), colide=False)
    for a, b in (((SX1 - .01, z1), (SX1 - .01, z0)), ((SX0 + .01, z0), (SX0 + .01, z1))): por("madeira_escura", varre(denso([a, b], PASSO), [(0, YS_), (.02, YS_), (.02, YS_ + .1), (.008, YS_ + .12), (0, YS_ + .12)]))
comodo(-9.85, -5.6, "parede_verde", "pastilha", "azulejo_b"); comodo(-5.4, 1.2, "papel2", "tabua_crua"); comodo(1.4, 5.95, "papel1", "tabua_crua")
muro((SX0, -9.87), (SX1, -9.87), YS_, YS_ + YT, .03, [(3.8, 4.95, YS_, YS_ + 2.15), (-12.8 - SX0, -11.7 - SX0, YS_ + 1.0, YS_ + 2.1)], [(None, "parede_verde")], (), colide=False); por("preto", quadro(1.1, 1.1), (-12.25, YS_ + 1.55, -9.93))
P1, P2 = (1.9, 2.95, YS_, YS_ + 2.15), (3.6, 4.65, YS_, YS_ + 2.15)
muro((SX0, -5.5), (SX1, -5.5), YS_, YS_ + YT, .2, [P1], [(None, "papel2")], [(None, "parede_verde")]); batente((SX0 + 2.425, -5.5), 1.05, 2.15, y=YS_, esp=.26); muro((SX0, 1.3), (SX1, 1.3), YS_, YS_ + YT, .2, [P2], [(None, "papel1")], [(None, "papel2")]); batente((SX0 + 4.125, 1.3), 1.05, 2.15, y=YS_, esp=.26)
JAN = (-10.3 - SX0, -9.2 - SX0, YS_ + .34, YS_ + 1.74)
muro((SX1, 5.96), (SX0, 5.96), YS_, YS_ + YT, .04, [(SX1 + 9.2, SX1 + 10.3, YS_ + .34, YS_ + 1.74), (SX1 + 11.9, SX1 + 13.0, YS_ + .34, YS_ + 1.74)], [(None, "papel1")], (), colide=False, reveste="madeira_escura"); por("preto", quadro(1.1, 1.4), (-12.45, YS_ + 1.04, 6.0), (0, 180, 0)); [cx("tabua_verde", (-9.75 + l * .82, YS_ + 1.04, 6.55 - .05), (.55, 1.38, .03), .006, (0, l * 28, 0)) for l in (-1, 1)]
sol((SX0 + .8, YS_ + 1.4, 6.05), (2.0 * 1.0, 2.8, .3)); sol((-11.4, YS_ + 1.4, 6.05), (2.2, 2.8, .3)); sol((-8.75, YS_ + 1.4, 6.05), (.9, 2.8, .3)); sol((-9.75, YS_ + .17, 6.05), (1.2, .34, .3)); sol((-9.75, YS_ + 2.3, 6.05), (1.2, 1.1, .3)); sol((-14.0, YS_ + 1.4, -2), (.25, 2.9, 16)); sol((-8.35, YS_ + 1.4, -2), (.25, 2.9, 16))
# cozinha
acima(YS_, fogao, -12.9, -6.1, 180); acima(YS_, panela, -13.3, .93, -6.2, .13, .16, "aco"); pia(-10.9, -9.8, 0, YS_); cx("lata_branca", (-13.45, YS_ + .8, -8.9), (.66, 1.6, .64), .05, seg=3); sol((-13.45, YS_ + .8, -8.9), (.7, 1.6, .66)); cx("madeira", (-9.5, YS_ + .74, -7.2), (.8, .04, 1.2), .01); [cx("madeira", (-9.5 + a, YS_ + .37, -7.2 + b), (.05, .72, .05), .006) for a in (-.34, .34) for b in (-.52, .52)]; sol((-9.5, YS_ + .38, -7.2), (.8, .76, 1.2))
[gira("branco", [(0, 0), (.06, .0), (.115, .018), (.11, .022), (0, .008)], (-9.5, YS_ + .762, -7.2 + d), 20) for d in (-.35, .35)]; acima(YS_, cadeira_m, -10.2, -7.5, 90); acima(YS_, cadeira_m, -9.55, -6.3, 180); fig("folhinha", (-13.87, YS_ + 1.6, -7.6), .42, .62, (0, 90, 1)); pendente(-11.2, -7.7, YS_ + YT, YS_ + 2.1, "lata_verde", r=.24)
# sala: sofa, presepio, caderno, retrato da dona Lazara
acima(YS_, sofa_h, -13.4, -2.2, 90, "couro_verde"); sol((-13.4, YS_ + .4, -2.2), (.85, .8, 1.95)); chapa(-13.0, -10.2, -3.6, -.6, YS_ + .012, "carpete_m"); cx("madeira", (-11.6, YS_ + .4, -2.1), (.6, .04, 1.1), .012, seg=2); [cx("madeira", (-11.6 + a, YS_ + .2, -2.1 + b), (.05, .38, .05), .006) for a in (-.24, .24) for b in (-.46, .46)]; sol((-11.6, YS_ + .21, -2.1), (.6, .42, 1.1))
por("papel", caixa(.2, .025, .28, .004), (-11.6, YS_ + .433, -2.0), (0, 14, 0)); por("vermelho", caixa(.204, .012, .284, .003), (-11.6, YS_ + .424, -2.0), (0, 14, 0)); [gira("cobre", [(0, 0), (.011, 0), (.011, .003), (0, .003)], (-11.72 + .03 * i, YS_ + .42, -2.4 + .02 * (i % 2)), 10) for i in range(5)]
cx("madeira_escura", (-8.72, YS_ + .45, -2.4), (.46, .9, 1.5), .015, seg=2); sol((-8.72, YS_ + .45, -2.4), (.5, .9, 1.5)); radio(-8.72, YS_ + .9, -1.95, -90); cx("palha", (-8.72, YS_ + .915, -2.65), (.4, .03, .75), .01); [por("caixote", caixa(.03, .34, .03, .004), (-8.72 + a, YS_ + 1.08, -2.65 + b)) for a in (-.14, .14) for b in (-.28, .28)]; por("palha", caixa(.42, .025, .4, .005), (-8.72, YS_ + 1.32, -2.83), (28, 0, 0)); por("palha", caixa(.42, .025, .4, .005), (-8.72, YS_ + 1.32, -2.47), (-28, 0, 0))
[gira(m_, [(0, 0), (.035, 0), (.03, .08), (.018, .12), (.022, .15), (0, .175)], (-8.78 + a, YS_ + .93, -2.65 + b), 10) for m_, a, b in (("azul", .02, -.12), ("caixote", .0, .1), ("vermelho", -.1, -.3), ("latao", -.08, .3))]; por("luz_quente", esfera(.012, 6, 4), (-8.72, YS_ + 1.4, -2.65))
por("papel", placa([(.2 * math.cos(a), .27 * math.sin(a)) for a in np.linspace(0, 2 * pi, 28, endpoint=False)], .01, ch=0), (-13.86, YS_ + 1.75, -2.2), (0, 90, 0)); por("latao", cano([(-13.85, YS_ + 1.75 + .28 * math.sin(a), -2.2 + .21 * math.cos(a)) for a in np.linspace(0, 2 * pi, 28, endpoint=False)], .02, 7, True)); por("desc_creme", placa([(.075 * math.cos(a), .095 * math.sin(a)) for a in np.linspace(0, 2 * pi, 18, endpoint=False)], .012, ch=.002), (-13.85, YS_ + 1.8, -2.2), (0, 90, 0)); por("preto", placa(suave([(-.15, -.2), (-.1, -.06), (0, -.02), (.1, -.06), (.15, -.2)], 4), .011, ch=0), (-13.85, YS_ + 1.75, -2.2), (0, 90, 0)); por("ferro", placa(suave([(-.085, .06), (-.09, .12), (0, .165), (.09, .12), (.085, .06), (0, .11)], 4, True), .014, ch=.002), (-13.85, YS_ + 1.75, -2.2), (0, 90, 0))
acima(YS_, mesinha, -13.45, -4.6); acima(YS_, abajur, -13.45, .45, -4.6); acima(YS_, mesinha, -13.45, .5) if False else None; pendente(-11.2, -2.1, YS_ + YT, YS_ + 2.15, "lata_v", acesa=True, r=.28)
# quarto da frente
cama(-12.5, 3.2, 90, YS_); guarda_roupa(-8.85, 2.4, -90, YS_, 1.2); sol((-8.8, YS_ + 1, 2.4), (.62, 2, 1.25)); sol((-12.7, YS_ + .3, 3.2), (2.0, .6, 1.4)); acima(YS_, mesinha, -13.5, 4.7); acima(YS_, abajur, -13.5, .45, 4.7); chapa(-11.2, -9.4, 2.4, 4.6, YS_ + .012, "carpete_m")
# telhado do lado da rua e marquise de lata embaixo da janela
por("zinco", caixa(1.8, .03, .9, .004), (-9.75, 2.95, 6.8), (12, 0, 0)); [tubo("ferro", [(-9.75 + d, 2.98, 6.35), (-9.75 + d, 2.85, 7.2), (-9.75 + d, 2.45, 6.35)], .014, 5) for d in (-.8, .8)]
# caminhao da Tamandua: peca solta, chega com a ultima leva
em_grupo("caminhao_t", caminhao, 0, 0, 0, "pint_a" if "pint_a" in MAT else "lata_azul", farol=True)
# ---------------------------------------------------------------- luz destes lugares (as do bar o jogo ja poe a mao; so estas tem q)
Q = dict(q=1)
lamp((-19.6, 5.6, 9.95), "ffb060", 15, 15, True, w=1400, alvo=(-19.6, 0, 9.95), angulo=60, **Q); lamp((-33.4, 5.6, 9.95), "ffb060", 15, 15, True, w=1400, alvo=(-33.4, 0, 9.95), angulo=60, **Q)
lamp((-30.6, 2.3, 7.3), "cfe6da", 2.0, 5, gente=.8, w=40, **Q); lamp((-28.05, 3.0, 15.0), "ff2a30", 2.6, 7, True, w=50, **Q); lamp((-15.9, 3.0, 2.6), "ffc070", 2.0, 6, True, w=40, **Q); lamp((-39, 3.6, 10), "8fa6cc", 1.2, 9, gente=1., w=30, **Q)
lamp((2.4, 2.2, -8.4), "e6f0ea", 1.6, 5, True, w=15, **Q)
for i, (x, y, z) in enumerate(LAMPADAS): lamp((x, y - .05, z), "ffcf8c", 1.7, 6.5, i in (1, 5, 8, 12), gente=.75, w=20, quintal=1, **Q)
lamp((-11.2, YS_ + 2.05, -7.7), "ffd8a0", 2.2, 5.5, True, w=36, **Q); lamp((-11.2, YS_ + 2.1, -2.1), "ffc080", 2.4, 6, True, w=40, **Q); lamp((-13.45, YS_ + .75, -4.6), "ffb868", 1.0, 3, gente=.6, w=12, **Q); lamp((-13.5, YS_ + .8, 4.7), "ffb868", 1.8, 5, True, w=26, sem_sombra=True, **Q)
json.dump({"escada": RAMPA_BAR, "lampadas": [[round(float(v), 3) for v in l] for l in LAMPADAS]}, open(f"{SAI}/bar_mapa.json", "w")) if "confere" not in sys.argv and "SAI" in globals() else None
# tags de spray no muro do outro lado da rua
for t_, x_, y_, tm_, c_ in (("ZÓIO 94", -31.0, 2.1, .62, "preto"), ("KBÇA", -26.0, 1.6, .7, "azul"), ("OS TREM BÃO", -20.4, 2.2, .55, "preto"), ("RATIM VL. NOVA", -15.4, 2.5, .42, "vermelho"), ("PINGO", -5.4, 1.9, .66, "preto"), ("ZÓIO", 1.6, 1.4, .5, "prata")): pixo(t_, tm_, c_, (x_, y_, 15.712), (0, 180, float(rng.uniform(-4, 4))), "reto")
