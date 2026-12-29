# ================================================================ pecas soltas da praca: Kombi, tamanduá cheio e murcho, cabos, estojo
kombi("kombi")
def tub(mat, P, R, g, n=18, suaviza=6):
    P = suave(P, suaviza); R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R); por(mat, cano(P, R, n), grupo=g)
def gomos(mat, P, R, g, gom=7, n=20):
    """tubo de lona cheio de ar: a costura aperta de tempo em tempo"""
    P = suave(P, 10); u = np.linspace(0, 1, len(P)); r = np.interp(u, np.linspace(0, 1, len(R)), R) * (1 - .055 * np.exp(-((((u * gom) % 1) - .5) / .12) ** 2)); por(mat, cano(P, r, n), grupo=g)
_INF = np.load(AQUI + "/materia/inflavel.npz"); MAT["fig_inflavel"] = ["fig", 1, "inflavel", .42, 0, .12, 0]
def _lona_do_bicho(q, g, p=(0, 0, 0), r=(0, 0, 0)): por("fig_inflavel", (_INF[q].astype(float), _INF["f"].tolist(), [[(u, 1 - v) for u, v in f] for f in _INF["uv"].reshape(-1, 4, 2).tolist()]), p, r, grupo=g)
def bicho(g):
    """tamandua-bandeira inflavel sentado, nove metros com o gorro, focinho apontado pro povo (z+). A malha vem do inflavel.py"""
    _lona_do_bicho("v", g); V = _INF["v"]; pt = V[V[:, 2].argmax()]; tub("vermelho", [tuple(pt + np.array(q)) for q in ((0, -.18, -.25), (.03, -.32, .05), (.10, -.85, .22), (-.05, -1.35, .12), (.08, -1.75, .3))], [.085, .08, .07, .055, .03], g, 10)
    gira("lata_cinza", [(0, 0), (.4, 0), (.4, .7), (.3, .8), (0, .8)], (2.9, 0, -2.2), 16, g=g); tub("lata_a", [(2.9, .4, -2.2), (2.3, .42, -1.7), (1.5, .6, -1.0)], [.18, .2, .26], g, 14); [por("ferro", caixa(.62, .012, .02, 0), (2.9, .16 + k * .09, -1.81), grupo=g) for k in range(6)]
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
