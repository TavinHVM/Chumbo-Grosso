# ---------------------------------------------------------------- o que entrou no espaco novo da rua do bar e do sobrado, ja na medida do jogo (depois da regua, regua.py)
_instala_tudo(); _regua(); _empresta("hot_terreo", ("poltrona_h",))
rf = np.random.default_rng(1952); Q = dict(q=1)
# ------------------------------------------------ rua: meio-fio que faltou no corte, e a calcada do outro lado
cx("concreto", (-11.7, .012, 8.66), (1.385, .1, .16), .018, seg=2)
for x in np.arange(-49, 18, 1.0): cx("concreto", (x + .5, .012 - .02 * (rf.random() < .12), 16.98), (.985, .1, .16), .018, seg=2, r=(0, rf.normal(0, .5), 0))
for x in np.arange(-46, 13, 5.2): por("creme", caixa(2.4, .004, .11, 0), (x + rf.normal(0, .05), .004, 12.75))
cx("ferro", (-24.6, .012, 16.88), (.95, .03, .34), .01); [cx("preto", (-24.98 + i * .085, .03, 16.88), (.04, .012, .28), 0) for i in range(10)]
for x, z, s_, c_ in ((-6.6, 17.8, 71, 2.0), (-30.6, 17.8, 72, 2.1), (6.9, 17.9, 73, 1.9)):
    arvore(x, z, 5.3, s_, c_, 420); cil((x, 1, z), .2, 2); [cx("concreto", (x + a, .03, z + b), (w, .1, d), .015, r=(0, rf.normal(0, 1.5), 0)) for a, b, w, d in ((0, .52, 1.12, .09), (0, -.52, 1.12, .09), (.52, 0, .09, 1.0), (-.52, 0, .09, 1.0))]; por("terra", caixa(.96, .03, .96, 0), (x, .012, z))
def manilha(x, y, z, ry, L=1.25, r=.46, deitada=True):
    """tubo de concreto da obra que nunca comeca"""
    M = aplica(torno([(r - .08, 0), (r, 0), (r, L - .16), (r + .055, L - .13), (r + .055, L), (r - .025, L), (r - .025, L - .14), (r - .08, L - .16), (r - .08, 0)], 26, tampa=False), (0, -L / 2, 0)); por("concreto", M, (x, y, z), (90, ry, 0) if deitada else (0, ry, 0))
for x, y, z, ry in ((-3.4, .47, 14.5, 84), (-2.3, .47, 14.35, 98), (-2.95, 1.26, 14.4, 89)): manilha(x, y, z, ry)
manilha(-1.1, .62, 15.3, 20, deitada=False); sol((-2.85, .5, 14.45), (2.5, 1.0, .96), 0); sol((-2.95, 1.25, 14.4), (1.3, .92, .92)); cil((-1.1, .62, 15.3), .5, 1.25); [cx("caixote", (x, .08, z), (.16, .16, 1.1), .012, r=(0, g, 0)) for x, z, g in ((-3.95, 14.5, 4), (-1.62, 14.4, -6))]
q = loc(-4.7, 13.9, 38); [por("lata_a", caixa(1.3, .16, .03, .006), q(0, y_, 0), (0, 38, 0)) for y_ in (.95, .65)]; [tubo("ferro", [q(a, 0, b), q(a, 1.05, 0)], .016, 5) for a in (-.52, .52) for b in (-.25, .25)]; por("luz_vermelha", esfera(.05, 9, 6), q(-.52, 1.12, 0)); por("preto", texto("PREFEITURA", "bebas", .11, .002, 0), q(0, .95, .02), (0, 38, 0)); sol((-4.7, .5, 13.9), (1.3, 1, .4), 38)
def carrocinha(x, z, ry):
    """carrinho de pamonha, fechado com corrente ate de manha"""
    q = loc(x, z, ry); r = (0, ry, 0); por("lata_branca", caixa(1.5, .62, .74, .03, 2), q(0, .78, 0), r); por("lata_v", caixa(1.52, .1, .76, .01), q(0, .52, 0), r); por("inox", caixa(1.56, .04, .8, .012), q(0, 1.11, 0), r); por("aco", placa(arred(-.7, 0, .7, .36, .16, 6, (0, 0, 1, 1)), .66, ch=.01), q(0, 1.13, 0), r); gira("inox", [(0, 0), (.15, 0), (.16, .02), (.15, .05), (.03, .08), (.03, .11), (0, .12)], q(-.35, 1.48, 0), 18)
    for l in (-1, 1): por("borracha", aplica(torno([(.2, -.02), (.25, -.025), (.27, 0), (.25, .025), (.2, .02)], 20), r=(90, 0, 0)), q(.45, .27, l * .42), r); [por("aco", cano([q(.45, .27, l * .42), q(.45 + .22 * math.cos(a), .27 + .22 * math.sin(a), l * .42)], .006, 4)) for a in np.arange(0, 6.2, .7)]; tubo("lata_v", [q(-.6, .5, l * .3), q(-.6, .04, l * .32)], .022, 7); tubo("lata_v", [q(-.74, .95, l * .33), q(-1.15, 1.0, l * .33)], .018, 7)
    tubo("madeira", [q(-1.15, 1.0, -.36), q(-1.15, 1.0, .36)], .022, 8); tubo("lata_v", [q(.1, 1.1, -.3), q(.1, 2.25, -.3)], .02, 7)
    n = 10; V = [(0, 2.42, 0)] + [(1.0 * math.cos(a), 2.05 + (.03 if i % 2 else -.02), 1.0 * math.sin(a)) for i, a in enumerate(np.linspace(0, 2 * pi, n, endpoint=False))]
    for k, mt in enumerate(("pano_branco", "lona_v")): por(mt, dois_lados(np.array(V) + np.array([.1, 0, -.3]), [[0, 1 + (i + 1) % n, 1 + i] for i in range(n) if i % 2 == k]), (x, 0, z), r)
    for l, g in ((1, ry), (-1, ry + 180)): por("vermelho", texto("PAMONHA", "bebas", .3, .004, 0), q(0, .86, l * .374), (0, g, 0)); por("preto", texto("de sal e de doce", "yellowtail", .13, .003, 0), q(0, .66, l * .374), (0, g, 0))
    tubo("aco", catenaria(q(.45, .3, .45), (x + 1.9, .5, z + .1), .2, 12), .012, 5); sol(q(0, .75, 0), (1.6, 1.5, .85), ry)
carrocinha(-23.3, 17.85, 176); poste(-27.8, 17.35, -1); lamp((-27.8, 5.6, 15.6), "ffb060", 13, 15, True, w=1200, alvo=(-27.8, 0, 15.4), angulo=58, **Q); banco_c(-38.2, 18.3, 180); [saco(x, z, s) for x, z, s in ((-11.9, 18.2, 1.0), (-11.3, 18.35, .8), (2.2, 18.3, 1.0))]
for i in range(16): jornal(-44 + rf.random() * 56, 9 + rf.random() * 9, rf.random() * 360)
for i in range(12): lata_bebida(-44 + rf.random() * 56, 9 + rf.random() * 9, deitada=i % 3 > 0)
# ------------------------------------------------ sobrado: a maquina de costura da dona Lazara, no canto que abriu
def maquina_costura(x, z, ry, y):
    q = loc(x, z, ry, y); r = (0, ry, 0); por("madeira", caixa(.95, .035, .45, .01, 2), q(0, .74, 0), r); [por("madeira", caixa(.24, .13, .36, .008), q(l * .34, .65, 0), r) for l in (-1, 1)]; [por("latao", esfera(.012, 7, 5), q(l * .34, .65, .19)) for l in (-1, 1)]
    for l in (-1, 1): tubo("ferro", [q(l * .38, .72, -.17), q(l * .3, .4, 0), q(l * .4, .02, .19)], .014, 6, suaviza=5); tubo("ferro", [q(l * .38, .72, .17), q(l * .3, .4, 0), q(l * .4, .02, -.19)], .014, 6, suaviza=5)
    tubo("ferro", [q(-.36, .3, 0), q(.36, .3, 0)], .01, 5); por("ferro", caixa(.34, .02, .24, .006), q(0, .12, .02), (10, ry, 0)); por("ferro", cano([q(.3, .33 + .15 * math.sin(a), .04 + .15 * math.cos(a)) for a in np.linspace(0, 2 * pi, 18, endpoint=False)], .009, 5, True))
    P = [(-.2, 0), (.2, 0), (.2, .07), (.17, .1), (.17, .24), (.13, .29), (-.13, .29), (-.18, .25), (-.18, .12), (-.13, .12), (-.13, .2), (.08, .2), (.08, .06), (-.2, .05)]; por("preto", placa(P, .075, ch=.012, seg=2), q(0, .76, 0), r); por("latao", aplica(torno([(0, -.015), (.06, -.015), (.065, 0), (.06, .015), (0, .015)], 16), r=(0, 0, 90)), q(.22, .98, 0), r); tubo("aco", [q(-.155, .9, 0), q(-.155, .79, 0)], .006, 5); por("colcha", caixa(.34, .012, .4, .004), q(-.16, .765, .03), (0, ry + 12, 0)); sol((x, y + .4, z), (.95, .8, .45), ry)
maquina_costura(-14.95, .55, 90, YS_); acima(YS_, cadeira_m, -14.25, .5, -78); acima(YS_, poltrona_h, -12.9, .45, 200, "couro_verde")
OLHOS += [(x, h_, z) for x in np.arange(-43, 12, 2.) for z in np.arange(9, 18, 1.8) for h_ in (.6, 1.6)] + [(x, YS_ + h_, z) for x in np.arange(-14.6, -8.8, 1.2) for z in np.arange(-9, 5.6, 1.2) for h_ in (.6, 1.6)]
