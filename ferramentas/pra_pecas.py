# ================================================================ pecas soltas da praca: Kombi, tamanduá cheio e murcho, cabos, estojo
def kombi(g):
    """perua de carga dos anos 70, sem marca nenhuma"""
    pp = lambda m_, M, p=(0, 0, 0), r=(0, 0, 0): por(m_, aplica(M, r=r), p, grupo=g); W = 1.7
    lado = suave([(-2.1, .42), (-2.16, 1.0), (-2.0, 1.5), (-1.72, 1.86), (-1.3, 1.95), (1.7, 1.95), (2.02, 1.86), (2.12, 1.4), (2.12, .5), (1.9, .38), (-1.9, .36)], 5, True)
    xs = np.linspace(-1, 1, 11); V = []; P = np.array(lado); c = P.mean(0); k = len(P)
    for s_ in xs:
        e = 1 - .10 * abs(s_) ** 6; V += [((x - c[0]) * (1 - .03 * abs(s_) ** 6) + c[0], (y - c[1]) * e + c[1], s_ * W / 2 * (1 - .07 * max(0, (y - 1.1)) ** 1)) for x, y in P]
    F = [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(10) for j in range(k)] + [list(range(k))[::-1], [10 * k + j for j in range(k)]]
    V = np.array(V); vol = sum(np.dot(V[f[0]], np.cross(V[f[1]], V[f[2]])) for f in F[:-2]); F = F if vol > 0 else [f[::-1] for f in F]; pp("lata_branca", (V, F, None))
    for l in (-1, 1):
        g_ = (0, 0 if l > 0 else 180, 0); pp("lata_azul", caixa(4.1, .5, .015, .004), (0, .72, l * .852))
        for x, w in ((-1.42, .72), (-.45, .95), (.6, .95), (1.55, .7)): pp("preto", placa(arred(-w / 2, -.25, w / 2, .25, .08, 4), .02, ch=.004), (x, 1.46, l * .832), (-4 * l, 0, 0) if l > 0 else (4, 180, 0)); pp("borracha", cano([(x + a, 1.46 + b, l * .845) for a, b in arred(-w / 2, -.25, w / 2, .25, .08, 4)], .014, 5, True))
        pp("preto", texto("RECOLHIMENTO MUNICIPAL", "bebas", .2, .003, 0), (0, 1.02, l * .862), g_); pp("ferro", caixa(.14, .025, .03, .006), (-.95, 1.08, l * .87))
        for x in (-1.32, 1.3):
            pp("preto", torno([(0, 0), (.4, 0), (.4, .012), (0, .012)], 26), (x, .38, l * .842), (90 * l, 0, 0)); pp("borracha", torno([(.19, 0), (.29, -.01), (.33, .03), (.33, .16), (.29, .2), (.19, .18)], 24), (x, .33, l * .7), (90 * l, 0, 0)); pp("branco", torno([(0, .15), (.06, .16), (.12, .12), (.2, .16)], 20), (x, .33, l * .7), (90 * l, 0, 0))
    pp("preto", placa(arred(-.68, 1.28, .68, 1.76, .12, 5), .03, ch=.006), (-2.02, 0, 0), (0, -90, 0)) if False else None
    for z in (-.36, .36): pp("preto", placa(arred(-.32, -.24, .32, .24, .08, 4), .02, ch=.004), (-2.0, 1.56, z), (0, -90, 0) if False else (0, 270, 0)); pp("preto", placa(arred(-.3, -.2, .3, .2, .08, 4), .02, ch=.004), (2.1, 1.5, z), (0, 90, 0))
    for z in (-.58, .58): pp("luz_quente", torno([(0, 0), (.1, 0), (.09, .03), (0, .05)], 18), (-2.13, .86, z), (0, 0, 90)); pp("inox", torno([(.1, 0), (.125, .01), (.12, .03), (.1, .03)], 18), (-2.13, .86, z), (0, 0, 90)); pp("luz_vermelha", caixa(.03, .2, .1, .01), (2.13, .82, z * 1.2))
    for x in (-2.18, 2.18): pp("lata_branca", caixa(.1, .13, 1.7, .04, 2), (x, .46, 0))
    pp("vermelho", caixa(.3, .16, .3, .04, 2), (-.9, 2.03, 0)); pp("luz_vermelha", esfera(.09, 10, 7), (-.9, 2.14, 0)); [pp("lata_cinza", cano([(-1.0, 2.02, z), (1.7, 2.02, z)], .02, 6)) for z in (-.6, .6)]
kombi("kombi")
def tub(mat, P, R, g, n=18, suaviza=6):
    P = suave(P, suaviza); R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R); por(mat, cano(P, R, n), grupo=g)
def gomos(mat, P, R, g, gom=7, n=20):
    """tubo de lona cheio de ar: a costura aperta de tempo em tempo"""
    P = suave(P, 10); u = np.linspace(0, 1, len(P)); r = np.interp(u, np.linspace(0, 1, len(R)), R) * (1 - .055 * np.exp(-((((u * gom) % 1) - .5) / .12) ** 2)); por(mat, cano(P, r, n), grupo=g)
def bicho(g):
    """tamandua inflavel sentado, oito metros, focinho apontado pro povo (z+)"""
    gomos("lona", [(0, 0, 0), (0, 1.6, -.1), (0, 3.4, .1), (0, 5.0, .3), (0, 5.9, .5)], [1.6, 2.3, 2.1, 1.45, .7], g, 8, 26)
    por("preto", dois_lados(*[q for q in [np.array([(2.06 * math.sin(a) * k * (1.0 + .01), 3.2 + .9 * math.cos(a * 1.0) * .4 + j * .55, .1 + 2.06 * math.cos(a) * k) for j, k in ((0, 1.03), (1, .99), (2, .89)) for a in np.linspace(-1.5, 1.5, 20)]), [[j * 20 + i, j * 20 + i + 1, (j + 1) * 20 + i + 1, (j + 1) * 20 + i] for j in range(2) for i in range(19)]]]), grupo=g)
    gomos("lona", [(0, 5.7, .3), (0, 6.5, 1.0), (0, 6.5, 2.0), (0, 5.9, 3.2), (0, 5.1, 4.2)], [.75, .92, .72, .46, .26], g, 7); por("preto", esfera(.27, 14, 9), (0, 5.06, 4.25), grupo=g); tub("vermelho", [(0, 5.0, 4.4), (.1, 4.5, 4.8), (-.05, 4.0, 4.7), (.1, 3.6, 4.9)], [.06, .055, .05, .03], g, 8)
    for l in (-1, 1):
        por("branco", esfera(.17, 14, 9), (l * .62, 6.62, 1.75), grupo=g); por("preto", esfera(.09, 12, 8), (l * .72, 6.62, 1.86), grupo=g); tub("lona", [(l * .6, 7.0, .8), (l * .95, 7.4, .7), (l * 1.0, 7.7, .75)], [.2, .28, .08], g, 12)
        gomos("lona", [(l * 1.5, 4.7, .5), (l * 2.4, 3.9, 1.0), (l * 2.3, 3.2, 2.1), (l * 1.5, 3.2, 2.9)], [.6, .55, .5, .42], g, 5); gomos("lona", [(l * 1.3, .9, .2), (l * 2.0, .8, 1.6), (l * 1.9, .75, 3.2), (l * 1.9, 1.0, 3.7)], [.95, .85, .72, .7], g, 5); por("preto", esfera(.62, 16, 10, 1.2), (l * 1.9, 1.05, 3.85), grupo=g)
        for k in range(3): tub("branco", [(l * 1.5 + (k - 1) * .22, 3.1, 3.1), (l * 1.45 + (k - 1) * .24, 3.0, 3.5), (l * 1.4 + (k - 1) * .22, 2.75, 3.7)], [.11, .08, .02], g, 8)
    gomos("lona", [(0, .9, -1.4), (0, 1.1, -3.0), (.6, 2.6, -4.0), (.8, 4.4, -3.8)], [.8, 1.0, 1.1, .25], g, 6)
    gira("vermelho", [(.92, 0), (.86, .5), (.6, 1.0), (.3, 1.4)], (0, 7.1, .85), 22, (12, 0, 0), g); tub("vermelho", [(0, 8.4, 1.1), (.3, 8.75, 1.1), (.85, 8.6, 1.2), (1.15, 8.05, 1.25)], [.32, .24, .17, .1], g, 12); por("branco", esfera(.3, 14, 9), (1.2, 7.85, 1.27), grupo=g); por("branco", torno([(.9, -.2), (1.1, -.12), (1.12, .1), (.92, .2), (.8, 0)], 24), (0, 7.15, .87), (12, 0, 0), grupo=g)
    por("vermelho", caixa(1.7, .7, .04, .05), (0, 2.5, 2.42), (-4, 0, 0), grupo=g); por("branco", texto("FELIZ NATAL", "bebas", .36, .01, 0), (0, 2.38, 2.46), (-4, 0, 0), grupo=g)
    gira("lata_cinza", [(0, 0), (.4, 0), (.4, .7), (.3, .8), (0, .8)], (2.9, 0, -2.2), 16, g=g); tub("preto", [(2.9, .4, -2.2), (2.0, .3, -1.6), (1.2, .5, -1.0)], [.18, .2, .24], g, 10)
bicho("bicho_cheio")
def murcho(g):
    """a lona caida em cima do palanque: da pra passar por baixo. coordenadas da praca, origem no palanque"""
    X, Z = np.linspace(-13.5, 12.5, 66), np.linspace(-37.5, -17.5, 50); ap = [(-6, -29.4, 3.0), (6, -29.4, 3.0), (0, -26, 3.3), (-9.4, -25.8, 3.6), (9.4, -25.8, 3.6), (-6.3, -31.9, 5.7), (6.3, -31.9, 5.7), (0, -31.9, 5.7), (-10.5, -20.5, 2.7), (9.6, -20.2, 2.8), (0, -20.4, 2.6)]; r = np.random.default_rng(4); f = r.random((6, 3)) * 6
    def alt(x, z):
        h_ = max(q[2] - .42 * math.hypot(x - q[0], z - q[1]) + .035 * math.hypot(x - q[0], z - q[1]) ** 2 * .35 for q in ap); h_ = max(h_, 2.15); h_ += .07 * sum(math.sin(x * f[i][0] * .34 + z * f[i][1] * .3 + f[i][2]) for i in range(6)); b = min(x + 13.5, 12.5 - x, z + 37.5, -17.5 - z); lado = .5 + .5 * math.sin(x * .7 + z * .55); return h_ * (min(1, max(0, b / 1.5)) ** .5) if lado > .42 else h_ - .35 * max(0, 1 - b)
    V = [(x, alt(x, z) + .02, z) for x in X for z in Z]; n = len(Z); F = [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(len(X) - 1) for j in range(n - 1)]
    faixa = lambda f_: ("preto" if abs((V[f_[0]][0] * .5 + V[f_[0]][2]) + 24) < 1.7 else "lona")
    for m_ in ("lona", "preto"): por(m_, dois_lados(np.array(V), [q for q in F if faixa(q) == m_], [[(V[k][0], V[k][2]) for k in q] for q in F if faixa(q) == m_]), grupo=g)
    gira("vermelho", [(1.1, .1), (.9, .5), (.6, .8), (.2, .95)], (2.4, 5.5, -31.2), 20, (30, 0, 20), g); por("branco", esfera(.32, 12, 8), (4.0, 5.0, -30.4), grupo=g)
murcho("bicho_murcho")
tubo("ferro", [(0, 0, 0), (0, .5, 0)], .05, 8, g="estaca"); por("vermelho", caixa(.5, .32, .02, .004), (.26, .82, 0), grupo="estaca"); tubo("lata_cinza", [(0, .4, 0), (0, 1.0, 0)], .02, 6, g="estaca"); por("concreto", caixa(.7, .3, .7, .04), (0, .12, 0), grupo="estaca")
por("madeira", caixa(.95, .2, .34, .03, 2), (0, .1, 0), grupo="estojo"); por("plastico", caixa(1.0, .23, .39, .05, 2), (0, .11, 0), grupo="estojo_p"); [por("latao", caixa(.05, .06, .02, .005), (d, .14, .175), grupo="estojo") for d in (-.3, .3)]
por("preto", caixa(.13, .22, .035, .01), (0, 0, 0), grupo="faca"); por("lata_cinza", caixa(.02, .18, .012, .003), (0, .02, .03), grupo="faca"); por("vermelho", caixa(.07, .035, .04, .008), (0, .12, .035), grupo="faca")
