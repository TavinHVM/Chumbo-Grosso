# ---------------------------------------------------------------- moveis e maquinas: vestiario, higiene, embalagem, desossa e galpao do trilho
METAL = []          # corpo de aco: bala apita. Vai pro frigorifico_extra.json
def metal(p, t, ry=0): METAL.append([round(float(v), 3) for v in (*p, *t, ry)])
def Q3(x, z, ry, y=0): return lambda a, b, c: tuple(np.array((x, y, z)) + rot(0, ry, 0) @ np.array((a, b, c)))
def figq(nome, p, w, h, ry, u=(0, 1), v=(0, 1), tomba=0):
    """pedaco de uma figura"""
    V, F, _ = quadro(w, h); por("fig_" + nome, (V, F, [[(u[0], v[1]), (u[1], v[1]), (u[1], v[0]), (u[0], v[0])]]), p, (tomba, ry, 0))
def caixa_carne(x, y, z, ry=0, t=(.6, .3, .4), fig_=True, neve=False):
    q = Q3(x, z, ry, y); por("papelao", caixa(*t, 0), q(0, t[1] / 2, 0), (0, ry, 0)); por("lona", quadro(t[0], .055), q(0, t[1] + .002, 0), (-90, ry, 0))
    if fig_:
        figq("fri_caixa", q(0, t[1] / 2, t[2] / 2 + .003), t[0] - .02, t[1] - .02, ry)
        if r_f.random() < .6: figq("fri_caixa", q(0, t[1] / 2, -t[2] / 2 - .003), t[0] - .02, t[1] - .02, ry + 180)
    if neve: por("geada", caixa(t[0] * .96, .03, t[2] * .94, .014, 2), q(0, t[1] + .008, 0), (0, ry, 0))
def palete(x, z, ry=0, y=0):
    q = Q3(x, z, ry, y)
    for a in (-.5, 0, .5): por("tabua_crua", caixa(.1, .1, 1.0, 0), q(a, .05, 0), (0, ry, 0))
    for i in range(6): por("tabua_crua", caixa(1.2, .022, .13, 0), q(0, .112, -.43 + i * .172), (0, ry, 0))
def pilha(x, z, ry=0, andares=4, falta=0, neve=False, y=0, colide=True):
    """palete com caixa de carne: 2 x 2 por andar, meio torta. falta = quantas ja sairam do andar de cima"""
    palete(x, z, ry, y); q = Q3(x, z, ry, y)
    for k in range(andares):
        for i, (a, b) in enumerate(((-.31, -.22), (.31, -.22), (-.31, .22), (.31, .22))):
            if k == andares - 1 and i < falta: continue
            p = q(a + r_f.normal(0, .012), .125 + k * .302, b + r_f.normal(0, .012)); caixa_carne(p[0], p[1], p[2], ry + (0 if b > 0 else 180) + r_f.normal(0, 1.6), fig_=True, neve=neve and k == andares - 1)
    if colide: sol((x, y + (.125 + andares * .3) / 2, z), (1.25, .125 + andares * .302, .92), ry)
def tubao(pts, r=.05, mat="lata_cinza", n=9): tubo(mat, pts, r, n); [gira(mat, [(r, -.03), (r + .025, -.03), (r + .025, .03), (r, .03)], p, 12) for p in pts[1:-1]]
def caixa_plastica(x, y, z, ry=0, mat="branco", cheia=None):
    q = Q3(x, z, ry, y)
    for a, b, w, d in ((0, .19, .6, .02), (0, -.19, .6, .02), (.29, 0, .02, .36), (-.29, 0, .02, .36)): por(mat, caixa(w, .3, d, .006), q(a, .16, b), (0, ry, 0)); por(mat, caixa(w + .02, .035, d + .025, .006), q(a, .3, b), (0, ry, 0))
    por(mat, caixa(.58, .02, .38, .004), q(0, .02, 0), (0, ry, 0))
    if cheia: por(cheia, caixa(.55, .06, .34, .025, 2), q(0, .2, 0), (0, ry, 0))
def mesa_inox(x, z, L, W=1.1, ry=0, y=0, tabua=True):
    """mesa de desossa: tampo com aba, prateleira, pe de cano, tabuas de corte dos dois lados"""
    q = Q3(x, z, ry, y); por("chapa", caixa(L, .035, W, .012, 2), q(0, .86, 0), (0, ry, 0), divide=PASSO); por("chapa", caixa(L - .2, .02, W - .24, .006), q(0, .26, 0), (0, ry, 0), divide=PASSO)
    for s_ in (-1, 1): por("chapa", caixa(L, .07, .025, .008), q(0, .865, s_ * (W / 2 - .01)), (0, ry, 0)); por("chapa", caixa(.025, .07, W, .008), q(s_ * (L / 2 - .01), .865, 0), (0, ry, 0))
    n = max(2, round(L / 1.6))
    for i in range(n + 1):
        for s_ in (-1, 1): por("chapa", cano([q(-L / 2 + .1 + (L - .2) * i / n, .0, s_ * (W / 2 - .1)), q(-L / 2 + .1 + (L - .2) * i / n, .85, s_ * (W / 2 - .1))], .024, 8))
    if tabua:
        for i in range(int(L / 1.25)):
            for s_ in (-1, 1):
                if r_f.random() < .8: por("branco", caixa(.62, .03, .36, .008), q(-L / 2 + .75 + i * 1.25 + r_f.normal(0, .06), .895, s_ * (W / 2 - .24)), (0, ry + r_f.normal(0, 4), 0))
                if r_f.random() < .4: faca(q(-L / 2 + .75 + i * 1.25, .915, s_ * (W / 2 - .24)), r_f.random() * 360)
    metal((x, y + .45, z), (L, .9, W), ry)
def faca(p, ry, cabo="branco"):
    q = lambda a, b, c: tuple(np.array(p) + rot(0, ry, 0) @ np.array((a, b, c))); por("inox", placa([(0, -.016), (.2, -.016), (.24, .012), (.2, .018), (0, .018)], .003, ch=0), q(0, 0, 0), (-90, ry, 0)); por(cabo, caixa(.12, .02, .028, .007), q(-.06, 0, 0), (0, ry, 0))
def ralo(x, z, L, ry=0):
    q = Q3(x, z, ry); por("preto", caixa(L, .006, .26, 0), q(0, .002, 0), (0, ry, 0))
    for i in range(int(L / .06)): por("inox", caixa(.018, .012, .26, 0), q(-L / 2 + .03 + i * .06, .008, 0), (0, ry, 0))
    for s_ in (-1, 1): por("inox", caixa(L, .014, .025, .003), q(0, .008, s_ * .13), (0, ry, 0))
def pia(x, z, ry, n=3):
    q = Q3(x, z, ry); w = n * .72
    for a, b, c, t in ((0, .72, .02, (w, .02, .5)), (0, .86, .27, (w, .3, .02)), (0, 1.15, -.24, (w, .84, .02)), (-w / 2, .86, 0, (.02, .3, .52)), (w / 2, .86, 0, (.02, .3, .52))): por("chapa", caixa(*t, .006), q(a, b, c), (0, ry, 0), divide=PASSO)
    for i in range(n): a = -w / 2 + .36 + i * .72; por("inox", cano([q(a, 1.25, -.22), q(a, 1.42, -.2), q(a, 1.44, -.06), q(a, 1.32, .0)], .013, 7)); por("inox", caixa(.1, .02, .2, .006), q(a, .16, .2), (12, ry, 0)); por("inox", cano([q(a, .16, .1), q(a, .7, -.1)], .01, 6)); por("branco", caixa(.12, .2, .09, .02, 2), q(a + .28, 1.42, -.19), (0, ry, 0))
    for s_ in (-1, 1): por("inox", cano([q(s_ * (w / 2 - .06), 0, .2), q(s_ * (w / 2 - .06), .72, .2)], .02, 7)); por("inox", cano([q(s_ * (w / 2 - .06), 0, -.2), q(s_ * (w / 2 - .06), .72, -.2)], .02, 7))
    metal((x, .55, z), (w, 1.1, .56), ry)
_PN = np.load(AQUI + "/materia/panos.npz"); _PANO = {"branco": "pano_branco", "azul": "pano_azul", "lona": "pano_lona", "plastico": "plastico"}
def _alisa(V, F):   # tira o serrilhado da simulacao sem comer a dobra
    viz = [set() for _ in V]
    for f in F: [viz[f[i]].update((f[i - 1], f[(i + 1) % len(f)])) for i in range(len(f))]
    for k in (.45, .3): V = np.array([v * (1 - k) + V[list(z)].mean(0) * k if z else v for v, z in zip(V, viz)])
    return V
PANO_ = {n: (_alisa(_PN[n + "_v"], _PN[n + "_f"]), [list(f) for f in _PN[n + "_f"]], _PN[n + "_u"]) for n in ("jaleco0", "jaleco1", "jaleco2", "avental0", "avental1")}
def avental(p, ry, mat="branco", alt=1.05, larg=.5, k=0.):
    """jaleco ou avental de verdade (pano.py), pendurado num gancho"""
    p = tuple(np.array(p, float) + rot(0, ry, 0) @ np.array((0, 0, .025))); q = lambda a, b, c: tuple(np.array(p) + rot(0, ry, 0) @ np.array((a, b, c))); por("inox", cano([q(0, .05, -.03), q(0, .05, .07), q(0, .0, .09), q(0, -.02, .06)], .007, 5))
    if larg < .4: V, F, U = PANO_["avental%d" % (int(k) % 2)]; V = V * np.array([larg / .5, alt / 1.15, .6])
    elif mat == "plastico" or (mat == "lona" and int(k) % 2): V, F, U = PANO_["avental%d" % (int(k) % 2)]; V = V * np.array([1, alt / 1.1, 1]); tubo(_PANO[mat], [q(-.16, -.17, .05), q(-.06, -.03, .05), q(0, -.005, .06), q(.06, -.03, .05), q(.16, -.17, .05)], .006, 5, suaviza=5)
    else: V, F, U = PANO_["jaleco%d" % (int(k) % 3)]; V = V * np.array([1, alt / 1.1, 1]); por("branco", texto("BOI SERENO", "bebas", .035, .002, 0), q(.07, -.36, .2), (0, ry, 0)) if False else None
    por(_PANO.get(mat, mat), dois_lados(V, F, [[tuple(U[i]) for i in f] for f in F]), p, (0, ry, 0), grupo="fixo_v")
def armario(x, z, ry, n, aberto=(), nomes=True, alt=1.9, mat="pint_g", colide=True):
    """fileira de armario de aco de vestiario, com veneziana, cadeado e fita com nome"""
    q = Q3(x, z, ry); L = n * .4; por(mat, caixa(L, alt - .1, .46, .008), q(0, .1 + (alt - .1) / 2, -.01), (0, ry, 0), divide=PASSO); por("ferro", caixa(L - .04, .1, .4, .004), q(0, .05, 0), (0, ry, 0))
    for i in range(n):
        a = -L / 2 + .2 + i * .4; ab = i in aberto; g_ = -105 if ab else r_f.choice([0, 0, 0, -4]); e = q(a - .19, 0, .228); R_ = rot(0, ry + g_, 0); d = lambda u, b, c: tuple(np.array(e) + R_ @ np.array((u, b, c)))
        por(mat, caixa(.37, alt - .16, .018, .005), d(.19, .12 + (alt - .16) / 2, .006), (0, ry + g_, 0)); [por("preto", caixa(.2, .008, .004, 0), d(.19, alt - .22 - k * .03, .016), (0, ry + g_, 0)) for k in range(4)]; por("inox", caixa(.02, .09, .02, .005), d(.33, 1.0, .024), (0, ry + g_, 0))
        if ab: por("preto", caixa(.35, alt - .2, .004, 0), q(a, alt / 2 + .05, .224), (0, ry, 0)); avental(q(a, alt - .25, .1), ry, r_f.choice(["azul", "branco", "lona"]), .8, .26, i)
        elif r_f.random() < .6: por("latao", caixa(.035, .04, .016, .005), d(.33, .92, .035), (0, ry + g_, 0))
        if nomes: figq("fri_nomes", d(.19, alt - .42, .017), .2, .1, ry + g_, *[((k * .25 + .02, k * .25 + .23), (.22, .72)) for k in [int(r_f.integers(4))]][0])
    if colide: metal((x, alt / 2, z), (L, alt, .5), ry)
def banco_v(x, z, ry, L=2.4):
    q = Q3(x, z, ry); [por("madeira", caixa(L, .03, .09, .006), q(0, .44, b), (0, ry, 0)) for b in (-.11, 0, .11)]; [por("ferro", cano([q(a, .43, -.14), q(a, .01, -.14), q(a, .01, .14), q(a, .43, .14)], .014, 6)) for a in (-L / 2 + .15, L / 2 - .15)]; sol((x, .22, z), (L, .44, .34), ry)
def bota(x, y, z, ry, mat="branco"): q = Q3(x, z, ry, y); por(mat, torno([(0, 0), (.05, 0), (.052, .1), (.062, .3), (.055, .3), (.05, .28), (0, .27)], 10), q(0, .02, 0), (0, ry, 0)); por(mat, caixa(.09, .075, .25, .03, 2), q(0, .045, .07), (0, ry, 0)); por("verde", caixa(.095, .02, .26, .008), q(0, .01, .07), (0, ry, 0))
def fluor(x, y, z, ry=0, acesa=True, L=1.3):
    """calha de fluorescente vedada, dessas de area molhada"""
    por("branco", placa([(-.09, .02), (.09, .02), (.05, .075), (-.05, .075)], L, ch=.004), (x, y, z), (0, ry, 0)); por("luz_fria" if acesa else "plastico", torno([(0, -L / 2 + .04), (.022, -L / 2 + .04), (.022, L / 2 - .04), (0, L / 2 - .04)], 8), (x, y - .01, z), (90, ry, 0))
_CY = np.array([0, -.10, -.22, -.36, -.52, -.70, -.88, -1.06, -1.26, -1.46, -1.64, -1.80, -1.94, -2.06]); _CL = np.array([.03, .042, .07, .15, .235, .25, .19, .165, .215, .255, .25, .185, .125, .05]); _CP = np.array([.03, .04, .06, .10, .135, .14, .105, .095, .135, .155, .15, .12, .09, .04]); _CX = np.array([0, 0, .01, .04, .07, .06, .02, .0, -.02, -.035, -.02, .04, .09, .11])
def _curva(y, T):   # hermite pelas estacoes do contorno: sem quina de poligono
    i = int(np.clip(np.searchsorted(-_CY, -y) - 1, 0, len(_CY) - 2)); m = np.gradient(T, _CY); h = _CY[i + 1] - _CY[i]; t = (y - _CY[i]) / h; return (2 * t ** 3 - 3 * t ** 2 + 1) * T[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i] + (-2 * t ** 3 + 3 * t ** 2) * T[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1]
AMARRA = (-.30, -.60, -.93, -1.17, -1.45, -1.72)
def carcaca(p, ry=0, g="fixo", k=1., sem_pano=False):
    """meia carcaca de boi pendurada pelo jarrete, embrulhada em morim e amarrada com barbante. p = ponta de baixo do gancho"""
    s = p[0] * 3.1 + p[2] * 1.7; Y = np.concatenate([[0, -.05], np.linspace(-.10, -1.94, 47), [-2.0, -2.05]]); n = 40; V = []
    for y in Y:
        a, b, c = _curva(y, _CL), _curva(y, _CP), _curva(y, _CX); d = min(abs(y - q) for q in AMARRA); cinto = math.exp(-(d / .022) ** 2); fofo = math.exp(-((d - .075) / .05) ** 2); ligado = .10 < -y < 1.96
        for t in np.linspace(0, 2 * pi, n + 1):
            f = 1 + .02 * math.sin(3 * t + y * 7 + s)
            if ligado:
                prega = (.5 + .5 * math.cos(8 * t + 2.2 * math.sin(y * 3 + s) + s + .8 * math.sin(3 * t))) ** 2; f += .075 * (prega - .3) * (.30 + math.exp(-(d / .09) ** 2)) + .040 * fofo - .075 * cinto   # prega converge no barbante, pano estufa entre um e outro
                if -1.72 < y < -.95 and math.sin(t) > .1: f += .012 * math.sin(y * 62)   # costela por baixo do pano
            V.append((c + a * math.cos(t) * f, y * k, b * math.sin(t) * f * (.55 if math.sin(t) < 0 else 1.12)))
    V = np.array(V); w = n + 1; F, U, F2 = [], [], []
    for i in range(len(Y) - 1):
        for j in range(n):
            q = [i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j]
            if 2 <= i <= len(Y) - 4: F.append(q); U.append([((j + d) / n + p[0] * .37 + p[2] * .21, min(.995, max(.005, (-Y[i + e] - .10) / 1.86))) for d, e in ((0, 0), (1, 0), (1, 1), (0, 1))])
            else: F2.append(q)
    por("fig_fri_pano", (V, F, U), p, (0, ry, 0), grupo=g); por("osso", (V, F2[:2 * n], None), p, (0, ry, 0), grupo=g); por("couro", (V, F2[2 * n:], None), p, (0, ry, 0), grupo=g)
    for q_ in AMARRA:   # barbante em volta
        a, b, c = _curva(q_, _CL), _curva(q_, _CP), _curva(q_, _CX); por("barbante", cano([(c + a * math.cos(t) * .972, (q_ + .012 * math.sin(t * 2 + s)) * k, b * math.sin(t) * .972 * (.55 if math.sin(t) < 0 else 1.12)) for t in np.linspace(0, 2 * pi, 19)], .0055, 4), p, (0, ry, 0), grupo=g)
    M_ = cano(suave([(-.15, -1.46 * k, .03), (-.25, -1.62 * k, .05), (-.285, -1.84 * k, .05), (-.265, -1.97 * k, .04)], 4), np.interp(np.linspace(0, 1, 13), [0, .35, .7, 1], [.085, .066, .046, .028])[:len(suave([(-.15, -1.46 * k, .03), (-.25, -1.62 * k, .05), (-.285, -1.84 * k, .05), (-.265, -1.97 * k, .04)], 4))], 12); por("fig_fri_pano", (M_[0], M_[1], [[(.3 + u * .8, .55 + v * .4) for u, v in f] for f in M_[2]]), p, (0, ry, 0), grupo=g)
    q = lambda a, b, c: tuple(np.array(p) + rot(0, ry, 0) @ np.array((a, b, c))); por("aco", cano([q(0, .34, 0), q(0, .12, 0), q(.05, .03, 0), q(.05, -.06, 0), q(-.01, -.09, 0), q(-.045, -.03, 0)], .011, 8), grupo=g)
def roldana(p, ry=0, g="fixo"): [por("aco_velho", torno([(0, 0), (.055, 0), (.065, .008), (.055, .02), (0, .02)], 14), tuple(np.array(p) + rot(0, ry, 0) @ np.array((0, .02, s_ * .035 - .01))), (90, ry, 0), grupo=g) for s_ in (-1, 1)]; por("aco_velho", caixa(.03, .2, .085, .006), tuple(np.array(p) + np.array((0, -.06, 0))), (0, ry, 0), grupo=g)
def trilho(pts, y, teto_, passo=2.2, fechado=False, mao=1):
    """viga I pendurada, com caibro ate o teto"""
    P = [(x, y, z) for x, z in pts]; por("aco_velho", cano(P, .035, 4, fechado)); por("aco_velho", cano([(x, y + .12, z) for x, _, z in P], .018, 4, fechado)); s = 0; Pn = np.array(P + (P[:1] if fechado else []))
    for a, b in zip(Pn[:-1], Pn[1:]):
        L = np.linalg.norm(b - a)
        while s < L: c = a + (b - a) * s / L; cx("aco_velho", (c[0], y + .07, c[2]), (.03, .16, .03), 0); tubo("ferro", [(c[0], y + .14, c[2]), (c[0], teto_, c[2])], .014, 5); s += passo
        s -= L

# ================================ VESTIARIO x -26..-12, z -11..0
# fileira do meio faz o caminho dobrar: entra pela frente, da a volta no fundo e sai no canto da frente
armario(-15.7, -3.75, 90, 17, (3, 11)); armario(-16.25, -3.75, -90, 17, (7,), colide=False)
armario(-21.6, -10.72, 0, 9, (2,)); armario(-25.7, -2.0, 90, 8, (5,)); armario(-13.2, -10.72, 0, 5, ())
sol((-15.97, .95, -3.75), (1.04, 1.9, 6.8))
for x, z, ry in ((-18.6, -5.6, 90), (-21.9, -9.4, 0), (-13.6, -6.0, 90)): banco_v(x, z, ry, 2.6)
# combogo: Garapa e Boleto do outro lado
furos = [arred(-1.9 + .2 * i + .035, -.8 + .2 * j + .035, -1.9 + .2 * i + .165, -.8 + .2 * j + .165, .045, 3) for i in range(19) for j in range(8)]
por("concreto", placa(arred(-1.92, -.81, 1.92, .81, .001, 1), .16, furos, ch=.008), (-26.15, 1.7, -6.3), (0, 90, 0)); sol((-26.15, 1.7, -6.3), (.12, 1.6, 3.8))
muro((-29.6, -10), (-29.6, -2.5), 0, 3.2, .2, (), (), [(1.0, "desc_verde"), (None, "tijolo")], colide=False); muro((-29.6, -2.6), (-26.3, -2.6), 0, 3.2, .2, (), (), [(None, "tijolo")], colide=False); muro((-29.6, -9.9), (-26.3, -9.9), 0, 3.2, .2, (), [(None, "tijolo")], (), colide=False); laje(-29.8, -26.3, -10, -2.5, 3.1, "zinco", colide=False)
por("concreto", caixa(3.4, .02, 7.4, 0), (-28, -.01, -6.2), divide=PASSO); pendente(-28.2, -6.4, 3.1, 2.35, r=.26); caixote(-28.9, 0, -4.2, (.8, .5, .6), 10, marca=False); [cx("papelao", (-28.9 + d, .62, -4.2), (.26, .24, .26), .01, (0, d * 80, 0)) for d in (-.15, .16)]
# guarita do chefe da seguranca, no canto: balcaozinho com vidro e o armario dele (a porta e peca solta)
cx("madeira_escura", (-23.9, .55, -7.2), (2.2, 1.1, .1), .01, div=PASSO); cx("madeira", (-23.9, 1.12, -7.1), (2.3, .05, .5), .015, seg=2); [cx("ferro", (x, 1.75, -7.2), (.04, 1.25, .04), .006) for x in (-25.0, -23.9, -22.8)]; cx("ferro", (-23.9, 2.36, -7.2), (2.24, .04, .05), .006); por("vidro", quadro(2.2, 1.2), (-23.9, 1.75, -7.2)); sol((-23.9, 1.15, -7.2), (2.2, 2.3, .14))
cx("branco", (-23.9, 2.55, -7.17), (1.5, .28, .03), .008); por("preto", texto("SEGURANÇA", "bebas", .24, .006, 0), (-23.9, 2.56, -7.15))
for a, t in ((-.3, (.02, 1.9, .5)), (.3, (.02, 1.9, .5))): cx("chapa", (-25.4 + a, 1.05, -10.7), t, .006)
cx("chapa", (-25.4, 1.05, -10.93), (.6, 1.9, .02), 0); cx("chapa", (-25.4, 2.0, -10.7), (.62, .03, .5), .006); cx("chapa", (-25.4, .14, -10.7), (.6, .06, .5), .006); cx("chapa", (-25.4, 1.55, -10.75), (.58, .02, .4), .004); metal((-25.4, 1.0, -10.95), (.64, 2.0, .1)); gira("azul", [(0, 0), (.026, 0), (.026, .12), (.018, .13), (.018, .16), (0, .165)], (-25.25, 1.565, -10.7), 12)
gira("couro", [(0, .45), (.2, .45), (.21, .49), (.18, .52), (0, .52)], (-24.0, 0, -8.6), 18); tubo("inox", [(-24, .05, -8.6), (-24, .45, -8.6)], .025, 8); gira("inox", [(0, 0), (.2, 0), (.18, .04), (.03, .06), (0, .06)], (-24, 0, -8.6), 16); cil((-24, .3, -8.6), .2, .6)
fig("folhinha", (-24.4, 1.9, -10.98), .42, .62, (0, 0, 2)); cx("preto", (-23.4, 1.2, -7.0), (.3, .12, .16), .02, seg=2); tubo("preto", [(-23.5, 1.25, -7.0), (-23.5, 1.6, -7.05)], .004, 4)
# chuveiros no canto da saida, quadro de avisos, espelho, cesto de avental
for i in range(3): x = -20.6 + i * 0; z = -1.4 - i * 1.15 if False else 0
cx("madeira", (-20.0, 1.75, -10.965), (2.5, 1.5, .04), .01) if False else None
fig("fri_avisos", (-16.0, 1.9, -10.965), 2.5, 1.46, (0, 0, 0), borda="madeira_escura")
fig("fri_cortes", (-12.03, 1.95, -6.6), 1.5, 1.04, (0, -90, 0), borda="madeira_escura")
cx("branco", (-12.03, 2.62, -3.05), (.03, .34, 1.7), .01); por("vermelho", texto("PRODUÇÃO", "bebas", .3, .006, 0), (-12.06, 2.63, -3.05), (0, -90, 0))
for i, z in enumerate((-8.9, -9.5, -10.1)): avental((-12.04, 1.75, z), -90, "branco" if i != 1 else "plastico", 1.1, .5, i)
gira("lata_cinza", [(0, .02), (.3, .02), (.34, .75), (.32, .75), (.28, .3), (0, .3)], (-13.0, 0, -8.0), 20); cil((-13.0, .4, -8.0), .34, .8)
for i in range(6): V, F, _ = esfera(.17, 9, 6, .6); por(("branco", "lona", "papel")[i % 3], (V * (1 + .12 * np.sin(V[:, :1] * 30 + i)), F, None), (-13.0 + r_f.normal(0, .1), .62 + i * .045, -8.0 + r_f.normal(0, .1)), (r_f.random() * 90, r_f.random() * 90, 0))
for i in range(7): bota(-20.4 + i * .28, 0, -.35 - .04 * (i % 2), 180 + r_f.normal(0, 9), "branco" if i % 3 else "borracha")
for i in range(9): jornal(-25 + r_f.random() * 12, -1 - r_f.random() * 8.6, r_f.random() * 360)
for i in range(3): z = -1.0 - i * 1.0; tubo("inox", [(-12.02, 1.0, z), (-12.02, 2.2, z), (-12.25, 2.28, z)], .012, 6) if False else None
fluor(-22.4, HV - .16, -5.0, 90); fluor(-13.8, HV - .16, -5.6, 90); fluor(-19.0, HV - .16, -9.2, 90, False)
tubao([(-25.9, 3.1, -.35), (-12.2, 3.1, -.35), (-12.2, 3.1, -10.8)], .045); tubao([(-25.9, 2.95, -.25), (-14.0, 2.95, -.25)], .03, "aco_velho")
caixa_plastica(-14.6, 0, -9.9, 10, "vermelho", "lona"); caixa_plastica(-14.55, .32, -9.95, -8, "branco")

# ================================ HIGIENE x -11.7..-8, z -11..0
pia(-11.35, -6.9, 90, 4); ralo(-9.8, -9.0, 3.2, 0); ralo(-9.8, -4.4, 3.2, 0); fig("fri_higiene", (-11.66, 2.2, -6.9), 2.4, .84, (0, 90, 0), borda="inox")
cx("concreto", (-9.85, .05, -7.6), (3.6, .1, .14), .03, seg=2, div=PASSO); cx("concreto", (-9.85, .05, -5.6), (3.6, .1, .14), .03, seg=2, div=PASSO)      # tanque raso de lavar a bota
for i in range(5): avental((-8.04, 1.8, -8.0 - i * .52), -90, ("branco", "plastico", "branco", "lona", "branco")[i], 1.15, .5, i * 2)
for i in range(4): bota(-8.3, 0, -1.0 - i * .3, -90 + r_f.normal(0, 8)); bota(-8.3, .42, -1.1 - i * .3, -90 + r_f.normal(0, 8), "borracha")
cx("inox", (-8.28, .39, -1.5), (.4, .02, 1.6), .005); [cx("inox", (-8.28, .2, z), (.4, .4, .02), .004) for z in (-.72, -2.28)]; fluor(-9.85, HB - .14, -7.4, 90); fluor(-9.85, HB - .14, -2.4, 90, False)
cx("branco", (-9.9, 2.75, -10.97), (1.9, .34, .03), .01); por("azul", texto("DESOSSA", "bebas", .32, .006, 0), (-9.9, 2.76, -10.95)); tubao([(-11.5, 2.95, -.3), (-11.5, 2.95, -10.9)], .05); tubo("verde", catenaria((-8.1, 1.5, -4.3), (-8.1, 1.45, -3.7), .5, 12), .018, 7)

# ================================ EMBALAGEM x -7.7..11, z -11..0
for x, z, ry, k, f in ((-6.4, -1.3, 0, 5, 1), (-6.3, -2.6, 3, 4, 2), (-4.6, -1.2, 90, 3, 0), (2.9, -1.3, 0, 5, 0), (4.4, -1.2, -4, 6, 2), (4.3, -2.6, 2, 3, 3), (10.2, -2.0, 90, 5, 1), (10.2, -3.5, 88, 6, 0), (10.1, -9.6, 90, 4, 2), (-2.8, -9.9, 0, 4, 1), (-4.3, -10.0, 4, 5, 0), (-6.6, -9.6, 90, 3, 2)): pilha(x, z, ry, k, f)
mesa_inox(1.4, -5.6, 4.6, 1.0, 0, tabua=False)
for i in range(4): caixa_carne(-.4 + i * 1.05, .88, -5.6 + r_f.normal(0, .1), r_f.normal(0, 14), fig_=i != 2)
gira("lata_a", [(0, 0), (.05, 0), (.05, .02), (.16, .02), (.16, .06), (.05, .06), (.05, .08), (0, .08)], (3.3, .88, -5.3), 18); gira("lona", [(.06, .02), (.14, .02), (.14, .07), (.06, .07)], (2.9, .88, -5.9), 18)
def estante_aco(x, z, ry, L=2.4, h_=2.2, y=0, cheia=True, neve=False):
    q = Q3(x, z, ry, y); [por("aco_velho", caixa(.045, h_, .045, .005), q(a, h_ / 2, b), (0, ry, 0)) for a in (-L / 2, L / 2) for b in (-.25, .25)]
    for k in range(4):
        yy = .1 + k * (h_ - .15) / 3; por("lata_cinza", caixa(L, .03, .54, .005), q(0, yy, 0), (0, ry, 0), divide=PASSO); a = -L / 2 + .36
        while cheia and a < L / 2 - .3 and k < 3 + (h_ < 2):
            if r_f.random() < .75: c = q(a, yy + .016, 0); (caixa_carne(c[0], c[1], c[2], ry + r_f.normal(0, 4), (.6, .3, .4), r_f.random() < .7, neve) if r_f.random() < .7 else caixa_plastica(c[0], c[1], c[2], ry + r_f.normal(0, 4), r_f.choice(["branco", "vermelho"])))
            a += .68
    metal((x, y + h_ / 2, z), (L, h_, .56), ry)
estante_aco(-5.6, -5.4 + 1.2, 90) if False else None
estante_aco(8.0, -.55, 180); estante_aco(-1.0, -.55, 180, 2.4); mesa_esc_ = None
# mesa do conferente
cx("madeira", (-6.9, .76, -7.9), (.8, .04, 1.4), .012, seg=2); [cx("madeira_escura", (-6.9 + a, .37, -7.9 + b), (.05, .74, .05), .006) for a in (-.34, .34) for b in (-.63, .63)]; sol((-6.9, .4, -7.9), (.8, .8, 1.4)); [cx("papel", (-6.95 + r_f.normal(0, .06), .785 + i * .003, -7.9 + r_f.normal(0, .2)), (.21, .002, .3), 0, (0, r_f.random() * 60, 0)) for i in range(8)]; fig("folhinha", (-7.68, 1.8, -7.9), .42, .62, (0, 90, -2)); fig("fri_lousa", (-7.68, 2.0, -9.3), 1.0, .7, (0, 90, 0), borda="madeira")
for x, z in ((-3.4, -5.4), (1.6, -5.6), (7.4, -6.2)): fluor(x, HC - .5, z, 0, x < 5); [tubo("ferro", [(x + d, HC, z), (x + d, HC - .43, z)], .005, 4) for d in (-.5, .5)]
def paleteira(x, z, ry):
    q = Q3(x, z, ry); [por("amarelo", caixa(1.15, .06, .16, .015), q(.1, .1, b), (0, ry, 0)) for b in (-.2, .2)]; por("amarelo", caixa(.2, .5, .5, .03, 2), q(-.6, .32, 0), (0, ry, 0)); por("amarelo", cano([q(-.68, .5, 0), q(-1.05, 1.2, 0)], .022, 7)); por("borracha", cano([q(-1.05, 1.2, -.16), q(-1.12, 1.28, 0), q(-1.05, 1.2, .16)], .02, 7)); [por("borracha", torno([(0, -.04), (.09, -.04), (.09, .04), (0, .04)], 14), q(-.66, .09, b), (90, ry, 0)) for b in (-.1, .1)]; sol((x, .25, z), (1.4, .5, .55), ry)
paleteira(7.0, -3.9, 24); paleteira(5.9, -9.9, 170)
for i in range(14): jornal(-7 + r_f.random() * 17, -1.5 - r_f.random() * 8.8, r_f.random() * 360)
for i in range(6): cx("papelao", (-6 + r_f.random() * 15, .008, -3 - r_f.random() * 6), (.5 + r_f.random() * .5, .012, .4 + r_f.random() * .4), .002, (0, r_f.random() * 180, 0))

# ================================ DESOSSA x -26..-6, z -28..-11
for x, z, L in ((-16.4, -15.6, 10.5), (-15.4, -19.4, 10.5), (-16.4, -23.2, 10.5)):
    mesa_inox(x, z, L, 1.2)
    # calha de luz e trilho de gancho em cima de cada mesa
    por("inox", cano([(x - L / 2, 2.55, z - .5), (x + L / 2, 2.55, z - .5)], .02, 7)); [tubo("ferro", [(x + d, 2.55, z - .5), (x + d, HD, z - .5)], .01, 5) for d in np.arange(-L / 2 + .4, L / 2, 2.4)]
    for i in range(14):
        a = x - L / 2 + .4 + i * (L - .8) / 13
        if r_f.random() < .75: tubo("aco", [(a, 2.58, z - .5), (a, 2.44, z - .5), (a + .04, 2.39, z - .5), (a + .02, 2.33, z - .5), (a - .03, 2.36, z - .5)], .007, 5)
for i in range(11):
    x, z = ((-20.6, -14.75), (-19.9, -14.7), (-12.0, -16.6), (-10.9, -18.4), (-19.8, -20.4), (-20.5, -22.2), (-11.6, -22.2), (-13.4, -24.3), (-18.4, -24.4), (-21.0, -16.7), (-14.0, -20.5))[i]
    caixa_plastica(x, 0, z, r_f.random() * 30 - 15, ("branco", "vermelho", "branco", "branco")[i % 4], (None, "couro", "osso")[i % 3]); 
    if i % 3 == 0: caixa_plastica(x + .03, .31, z, r_f.random() * 30 - 15, "branco")
    sol((x, .2 if i % 3 else .32, z), (.6, .4 if i % 3 else .64, .4))
for z in (-13.4, -17.5, -21.3, -25.6): ralo(-15.8, z, 13.0)
# carne coberta na mesa, chaira, luva de aco
for x, z in ((-19.4, -15.6), (-14.2, -15.5), (-12.0, -19.5), (-18.0, -23.2), (-13.0, -23.1)):
    V, F, _ = esfera(.34, 14, 8, .42); V = V * np.array([1.5, 1, .9]) * (1 + .08 * np.sin(V[:, :1] * 13 + x)); por("fig_fri_pano", (V, F, [[(.5 + V[i][0] * .8, .2 + V[i][2] * .5) for i in f] for f in F]), (x, 1.0, z), (0, r_f.random() * 60, 0))
def serra(x, z, ry):
    """serra de fita de acougue"""
    q = Q3(x, z, ry); pp = lambda m_, t, a, b, c, ch=.02: por(m_, caixa(*t, ch, 2), q(a, b, c), (0, ry, 0)); pp("pint_b", (.62, .82, .56), 0, .42, 0); pp("inox", (.95, .03, .75), .06, .88, 0, .008); pp("pint_b", (.16, 1.1, .3), -.3, 1.4, 0); por("pint_b", torno([(0, -.11), (.3, -.11), (.31, -.09), (.31, .09), (.3, .11), (0, .11)], 24), q(-.03, 1.78, 0), (90, ry, 0)); pp("aco", (.018, .8, .004), .2, 1.28, 0, 0); pp("vermelho", (.06, .06, .03), -.3, 1.0, .16, .01); metal((x, .95, z), (.8, 1.9, .65), ry)
serra(-25.4, -21.6, 90)
def cuba(x, z, ry=0, mat="vermelho", cheia=None):
    """carrinho cuba de inox ou plastico, com rodinha"""
    q = Q3(x, z, ry); c = [(-.5, .36), (.5, .36), (.62, .86), (-.62, .86)]
    for s_ in (-1, 1): por(mat, aplica(placa(c, .025, ch=.004), r=(-6 * s_, 0, 0)), q(0, 0, s_ * .32), (0, ry, 0)); por(mat, aplica(caixa(.025, .52, .66, .006), r=(0, 0, -13.5 * s_)), q(s_ * .56, .61, 0), (0, ry, 0))
    por(mat, caixa(1.0, .03, .62, .006), q(0, .37, 0), (0, ry, 0)); por("inox", cano([q(a, .87, b) for a, b in ((-.64, -.36), (.64, -.36), (.64, .36), (-.64, .36))], .016, 6, True)); por("inox", cano([q(-.64, .87, -.25), q(-.86, 1.0, -.25), q(-.86, 1.0, .25), q(-.64, .87, .25)], .014, 6)); [por("borracha", torno([(0, -.025), (.09, -.025), (.09, .025), (0, .025)], 14), q(a, .09, b), (90, ry, 0)) for a in (-.38, .38) for b in (-.24, .24)]; [por("aco_velho", caixa(.04, .24, .06, .006), q(a, .22, b), (0, ry, 0)) for a in (-.38, .38) for b in (-.24, .24)]
    if cheia: V, F, _ = esfera(.4, 14, 8, .5); V = V * np.array([1.35, .8, .75]) * (1 + .09 * np.sin(V[:, :1] * 14 + x) * np.cos(V[:, 2:] * 11)); por(cheia, (V, F, [[(.5 + V[i][0] * .7, .5 + V[i][2] * .7) for i in f] for f in F] if cheia.startswith("fig") else None), q(0, .72, 0), (0, ry, 0))
    metal((x, .45, z), (1.25, .9, .7), ry)
def gancheira(x, z, ry=0, n=5):
    """arara de rodinha com peca embrulhada pendurada"""
    q = Q3(x, z, ry)
    for a in (-.8, .8): por("inox", cano([q(a, .12, -.3), q(a, 1.75, -.3), q(a, 1.95, 0), q(a, 1.75, .3), q(a, .12, .3)], .02, 7)); por("inox", cano([q(a, .16, -.3), q(a, .16, .3)], .02, 7)); [por("borracha", torno([(0, -.02), (.06, -.02), (.06, .02), (0, .02)], 12), q(a, .06, b), (90, ry, 0)) for b in (-.3, .3)]
    por("inox", cano([q(-.8, 1.93, 0), q(.8, 1.93, 0)], .02, 7)); [por("inox", cano([q(-.8, .16, b), q(.8, .16, b)], .016, 6)) for b in (-.3, .3)]
    for i in range(n):
        a = -.62 + i * 1.24 / max(n - 1, 1)
        if r_f.random() < .75: L = .55 + .35 * r_f.random(); por("aco", cano([q(a, 1.95, 0), q(a, 1.82, 0), q(a + .03, 1.77, 0)], .006, 5)); V, F, U = torno([(.02, 0), (.05, -.06), (.12, -.2), (.14, -L * .55), (.1, -L * .85), (.03, -L)][::-1], 11); por("fig_fri_pano", (V, F, [[(u_ * 1.1 + i * .3, .3 + v_ * .6) for u_, v_ in f] for f in U]), q(a, 1.79, 0), (0, r_f.random() * 90, r_f.normal(0, 3)))
    metal((x, 1.0, z), (1.7, 1.9, .3), ry)
cuba(-14.2, -17.4, 8, "vermelho", "fig_fri_pano"); cuba(-8.3, -18.2, 82, "vermelho"); cuba(-24.9, -13.0, -20, "chapa", "fig_fri_pano"); gancheira(-20.0, -21.4, 12); gancheira(-7.2, -21.9, 90); cuba(-12.8, -25.2, 20, "chapa"); gancheira(-11.8, -13.2, -8, 4)
# esteira de borracha na ponta das mesas
ES_X, ES0, ES1 = -23.5, -23.8, -15.2
cx("borracha", (ES_X, .86, (ES0 + ES1) / 2), (.62, .03, ES1 - ES0), .01, div=PASSO); cx("borracha", (ES_X, .7, (ES0 + ES1) / 2), (.62, .02, ES1 - ES0), .01, div=PASSO); [cx("chapa", (ES_X + s_ * .35, .8, (ES0 + ES1) / 2), (.05, .2, ES1 - ES0 + .3), .01, div=PASSO) for s_ in (-1, 1)]; [tubo("aco", [(ES_X - .33, .78, z), (ES_X + .33, .78, z)], .07, 12) for z in (ES0, ES1)]
for z in np.arange(ES0 + .3, ES1, 1.6): [tubo("inox", [(ES_X + s_ * .33, .0, z), (ES_X + s_ * .33, .72, z)], .024, 7) for s_ in (-1, 1)]
for i, z in enumerate((-22.8, -21.3, -20.2, -18.4, -17.0, -16.0)):
    if i % 3 == 2: caixa_plastica(ES_X, .875, z, 90 + r_f.normal(0, 8), "vermelho")
    else: V, F, _ = esfera(.24, 12, 7, .5); V = V * np.array([1.0, 1, 1.5]) * (1 + .08 * np.sin(V[:, 2:] * 13 + i)); por("fig_fri_pano", (V, F, [[(.5 + V[k][2] * .9, .4 + V[k][0] * .9) for k in f] for f in F]), (ES_X, .97, z), (0, r_f.normal(0, 25), 0))
cx("lata_a", (ES_X + .42, .98, -15.0), (.2, .3, .24), .02, seg=2); cx("vermelho", (ES_X + .53, 1.04, -15.0), (.04, .1, .1), .025, seg=2); metal((ES_X, .45, (ES0 + ES1) / 2), (.78, .9, ES1 - ES0 + .3))
# faca na barra de ima, relogio de ponto da sala, aventais molhados
cx("inox", (-20.6, 1.7, -27.97), (1.9, .06, .03), .006); [faca((-21.4 + i * .2, 1.62, -27.94), 0) if False else por("inox", placa([(-.018, 0), (.018, 0), (.02, .2), (-.004, .25)], .003, ch=0), (-21.4 + i * .2, 1.72, -27.945), (0, 0, 180)) for i in range(9)] if False else None
pia(-20.0, -11.62, 0, 4); pia(-14.0, -27.68, 180, 3); fig("fri_lousa", (-15.4, 2.1, -11.33), 1.5, 1.02, (0, 180, 0), borda="madeira"); fig("fri_higiene", (-25.96, 2.6, -14.4), 2.0, .7, (0, 90, 0), borda="inox"); fig("fri_cortes", (-25.96, 2.1, -24.4), 1.6, 1.1, (0, 90, 0), borda="inox")
# matador de mosca: luz roxa fria na parede
cx("pint_b", (-15.9, 3.35, -27.9), (.9, .4, .16), .02, seg=2); [cx("luz_neon_b", (-15.9, 3.29 + d, -27.81), (.76, .03, .02), .006) for d in (0, .12)]; [cx("ferro", (-16.27 + i * .06, 3.35, -27.79), (.008, .32, .008), 0) for i in range(13)]
# trilho parado no fundo, com meia duzia de carcaca
trilho([(-25.0, -26.4), (-9.0, -26.4)], 3.3, HD); [avental((-25.94, 1.8, -26.9 + i * .0 - 0), 90, "branco") for i in range(0)]
for x, ry in ((-24.2, 10), (-23.5, -14), (-22.7, 6), (-17.6, 30), (-16.8, 8), (-11.4, -20), (-10.6, 14)): roldana((x, 3.3, -26.4)); carcaca((x, 2.92, -26.4), ry + 90); sol((x, 1.75, -26.4), (.34, 2.1, .5))
for x, z, a in ((-21.4, -15.0, True), (-16.4, -14.2, True), (-10.6, -15.0, True), (-21.4, -21.3, False), (-15.4, -21.3, True), (-10.0, -21.3, True)): fluor(x, 3.5, z, 90, a); [tubo("ferro", [(x, 3.55, z + d), (x, HD, z + d)], .005, 4) for d in (-.5, .5)]
for k, (z, r_) in enumerate(((-11.7, .07), (-11.95, .045), (-12.15, .03))): tubao([(-25.8, 4.3 - k * .06, z), (-15, 4.3 - k * .06, z), (-6.2, 4.3 - k * .06, z)], r_, ("lata_cinza", "aco_velho", "cobre")[k])
gira("vermelho", [(.05, -.09), (.2, -.09), (.2, -.07), (.07, -.06), (.07, .06), (.2, .07), (.2, .09), (.05, .09)], (-25.75, 1.35, -17.2), 18, (0, 0, 90)); [tubo("borracha", [(-25.75 + .02 * k, 1.35 + (.09 + .02 * k) * math.cos(t), -17.2 + (.09 + .02 * k) * math.sin(t)) for t in np.linspace(0, 2 * pi, 18, endpoint=False)], .012, 5, fechado=True) for k in (0, 1, 2)]; tubo("borracha", catenaria((-25.7, 1.25, -17.1), (-24.6, .03, -15.9), .3, 14) + [(-24.0, .03, -15.2), (-23.2, .03, -15.6)], .012, 6)
cx("inox", (-5.95, 1.82, -19.6), (.06, .05, 4.0), .01); [cx("inox", (-5.85, 1.8, z), (.05, 1.4, .05), .008) for z in (-21.6, -19.6, -17.6)]; cx("inox", (-5.85, 1.08, -19.6), (.4, .04, 4.1), .012)

# ================================ GALPAO DO TRILHO x -5.7..13, z -28..-11
TR = [(9.6 - .0 - 1.4 + 1.4 * math.cos(a) if False else 0, 0) for a in ()]
def oval(x0, x1, z0, z1, r, n=8):
    out = []
    for cx_, cz_, a0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)): out += [(cx_ + r * math.cos(math.radians(a0 + 90 * i / n)), cz_ + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out
VOLTA_T = oval(-2.9, 8.6, -24.9, -14.9, 1.3); YT = 3.45
trilho(VOLTA_T, YT, 6.4, 2.6, True)
# corrente por cima da viga
Pn = reamostra(VOLTA_T, .16); [por("aco", caixa(.1, .016, .05, .004), (p[0], YT + .185, p[1]), (0, -math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])), (i % 2) * 90)) for i, (p, q) in enumerate(zip(Pn, np.roll(Pn, -1, 0)))]
# ramal parado na parede da camara 1, cheio
trilho([(11.7, -27.4), (11.7, -18.0)], YT, 6.4, 2.4)
for i, z in enumerate((-27.0, -26.2, -25.5, -24.6, -22.6, -21.9, -19.4)): roldana((11.7, YT, z), 90); carcaca((11.7, YT - .38, z), r_f.normal(0, 14)); sol((11.7, 1.9, z), (.5, 2.1, .36))
# tesouras do telhado
for x in np.arange(-4.6, 13, 2.95):
    for y, e in ((6.45, .12), (7.45, .1)): cx("aco_velho", (x, y, -19.6), (.09, e, 16.7), .008, div=1.2)
    for i in range(8): z = -27.6 + i * 2.05; tubo("aco_velho", [(x, 6.45, z), (x, 7.45, z + 1.02), (x, 6.45, z + 2.05)], .028, 5)
for z in (-25.6, -19.6, -13.6): cx("aco_velho", (3.6, 6.36, z), (18.6, .14, .12), .008, div=1.5)
# passarela de inspecao na parede da frente: ninguem sobe, mas tem gente la
cx("lata_cinza", (3.6, 3.3, -12.1), (18.6, .06, 1.6), .01, div=PASSO); sol((3.6, 3.28, -12.1), (18.6, .1, 1.6)); cx("aco_velho", (3.6, 3.2, -12.88), (18.6, .2, .08), .01, div=1); corrimao([(-5.6, 3.33, -12.88), (12.9, 3.33, -12.88)], 1.5); sol((3.6, 3.85, -12.9), (18.6, 1.0, .05))
for x in np.arange(-4.5, 13, 3.4): tubo("aco_velho", [(x, 3.2, -12.8), (x, 2.35, -11.35)], .03, 6)
for i in range(12): cx("aco", (9.3, .3 + i * .28, -12.98), (.42, .025, .025), .004)
for d in (-.22, .22): cx("aco", (9.3 + d, 1.95, -12.98), (.03, 3.9, .04), .006)
# plataforma da serra de carcaca, com degrau: cobertura alta no meio
cx("concreto", (2.8, .2, -20.0), (3.6, .4, 2.6), .03, div=PASSO); sol((2.8, .2, -20.0), (3.6, .4, 2.6)); cx("concreto", (2.8, .1, -18.55), (1.4, .2, .4), .02); sol((2.8, .1, -18.55), (1.4, .2, .4))
cx("pint_b", (2.2, 1.35, -20.3), (1.1, 1.9, .8), .04, seg=2, div=PASSO); cx("inox", (2.2, 1.6, -19.88), (.8, .7, .03), .01); cx("vermelho", (1.85, 2.05, -19.88), (.09, .09, .05), .02, seg=2); cx("verde", (2.05, 2.05, -19.88), (.06, .06, .05), .015); metal((2.2, 1.35, -20.3), (1.1, 1.9, .85)); corrimao([(4.55, .4, -21.2), (4.55, .4, -18.8)], .8); sol((4.55, .9, -20), (.06, 1.0, 2.5)); tubao([(2.2, 2.3, -20.4), (2.2, 6.4, -20.4)], .08); tubo("preto", catenaria((2.6, 2.3, -20.3), (3.6, 5.2, -20.0), .5, 12), .02, 6)
# canaleta e cocho de inox no chao, embaixo do trilho
ralo(2.8, -16.2, 9.0); ralo(2.8, -23.8, 9.0); 
for x, z, L, ry in ((-1.0, -13.6, 2.6, 0), (6.6, -26.9, 3.0, 0)):
    q = Q3(x, z, ry); [por("chapa", caixa(*t, .008), q(a, b, c), (0, ry, 0), divide=PASSO) for t, a, b, c in (((L, .02, .6), 0, .45, 0), ((L, .3, .02), 0, .58, .3), ((L, .3, .02), 0, .58, -.3), ((.02, .3, .6), L / 2, .58, 0), ((.02, .3, .6), -L / 2, .58, 0))]; [por("inox", cano([q(a, 0, b), q(a, .45, b)], .02, 7)) for a in (-L / 2 + .1, L / 2 - .1) for b in (-.24, .24)]; metal((x, .38, z), (L, .76, .64), ry)
# coluna da botoeira
BX, BZ = -4.6, -20.9 if False else -21.0
cx("amarelo", (-4.9, 1.0, -17.0), (.12, 2.0, .12), .01) if False else None
cx("aco_velho", (7.0, 1.6, -13.7), (.12, 3.2, .12), .01); cx("lata_a", (7.0, 1.42, -13.8), (.26, .42, .12), .02, seg=2); cx("verde", (7.0, 1.52, -13.87), (.08, .08, .04), .02, seg=2); cx("vermelho", (7.0, 1.35, -13.87), (.1, .1, .05), .025, seg=2); tubo("preto", [(7.0, 1.63, -13.7), (7.08, 2.6, -13.7), (7.08, 3.2, -13.7)], .014, 6); cx("branco", (7.0, 1.86, -13.78), (.42, .2, .02), .005); por("preto", texto("TRILHO", "bebas", .15, .004, 0), (7.0, 1.865, -13.795), (0, 180, 0)); sol((7.0, 1.2, -13.72), (.16, 2.4, .2))
for x, z, ry in ((-4.7, -27.2, 0), (10.0, -12.2, 90)): caixa_plastica(x, 0, z, ry + 8, "branco"); caixa_plastica(x, .31, z, ry - 6, "vermelho"); caixa_plastica(x, .62, z, ry + 3, "branco"); sol((x, .46, z), (.62, .92, .42), ry)
serra(-4.9, -22.6, 90); cuba(9.7, -21.2, 30, "vermelho", "fig_fri_pano"); gancheira(-1.6, -27.0, 6); cuba(-3.9, -16.9, 80, "chapa"); tambor(-4.9, -12.0, "pint_a"); tambor(-4.9, -18.6, "lata_a") if False else None
cx("branco", (3.2, 3.32, -27.95), (2.6, .36, .04), .01); por("azul", texto("CÂMARAS FRIAS", "bebas", .34, .006, 0), (3.2, 3.33, -27.92)); cx("branco", (12.96, 2.85, -15.6), (.04, .36, 1.6), .01); por("azul", texto("CÂMARA 1", "bebas", .32, .006, 0), (12.93, 2.86, -15.6), (0, -90, 0))
# porta da camara 2, fechada pra sempre
cx("pint_b", (12.94, 1.3, -24.3), (.14, 2.6, 1.9), .04, seg=2, div=PASSO); cx("inox", (12.85, 1.2, -23.6), (.08, .5, .06), .02); [cx("inox", (12.86, y, -25.0), (.04, .1, .5), .01) for y in (.5, 2.1)]; cx("branco", (12.96, 2.85, -24.3), (.04, .36, 1.6), .01); por("azul", texto("CÂMARA 2", "bebas", .32, .006, 0), (12.93, 2.86, -24.3), (0, -90, 0))
# moldura do vidro do escritorio
for z in np.arange(-26.6, -12.5, 2.8): cx("aco_velho", (13.15, 5.55, z), (.12, 2.9, .09), .01)
for y in (4.1, 7.0): cx("aco_velho", (13.15, y, -19.6), (.14, .1, 14.1), .01, div=1)
tubao([(-5.5, 5.4, -11.6), (-5.5, 5.4, -27.7), (4.0, 5.4, -27.7)], .09); tubao([(-5.45, 5.0, -11.6), (-5.45, 5.0, -27.7)], .05, "aco_velho")
