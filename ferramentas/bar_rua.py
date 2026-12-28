# ---------------------------------------------------------------- calcada e meio-fio
for x in np.arange(-13, 13, 1.0):
    if abs(x - 9) < .6: continue
    cx("concreto", (x + .5, .012, 8.66), (.985, .1, .16), .018, seg=2)
cx("ferro", (9, .012, 8.72), (.95, .03, .34), .01); [cx("preto", (8.62 + i * .085, .03, 8.72), (.04, .012, .28), 0) for i in range(10)]  # bueiro
gira("preto", [(0, .0), (.32, 0), (.32, .012), (.3, .016), (.27, .01), (0, .012)], (-2.5, 0, 11.6), 28)
for i in range(5):   # raiz levantando a calcada e lascas soltas
    cx("concreto", (-10.4 + sorte() * 1.5, .02 + sorte() * .03, 7.2 + sorte() * .9), (.5 + sorte() * .4, .05, .4 + sorte() * .3), .012, (sorte() * 9 - 4, sorte() * 50, sorte() * 9 - 4))

# ---------------------------------------------------------------- vizinhos
for l, mt in ((-1, "creme"), (1, "concreto")):
    x0, x1 = (8.32, 13.9); c = l * 11.1
    por(mt, grade(placa([(-2.78, 0), (2.78, 0), (2.78, 6.2), (-2.78, 6.2)], .3, [recuo(arco_porta(-1.75, 1.75, .02, 2.7, .25), 0)] + [arred(a - .55, 3.7, a + .55, 5.1, .2 if l > 0 else .5, 6, (0, 0, 1, 1)) for a in (-1.35, 1.35)], ch=.01), PASSO), (c, 0, 6.15))
    # porta de enrolar ondulada
    n = 34; por("lata_verde" if l > 0 else "lata_v", varre([(c - 1.78, 6.14), (c + 1.78, 6.14)], [(.018 * abs(math.sin(i * pi / 3)), i * 2.72 / (n * 3)) for i in range(n * 3 + 1)])); cx("ferro", (c, .06, 6.18), (3.5, .08, .05), .01); cx("ferro", (c + .3, .5, 6.2), (.16, .03, .05), .008)
    moldura("creme" if l > 0 else "ocre", recuo(arco_porta(-1.75, 1.75, 0, 2.7, .25), -.06)[1:] and [(c + x, max(y, 0)) for x, y in recuo(arco_porta(-1.75, 1.75, 0, 2.7, .25), -.06)][1:], 6.31, .06, True)
    for a in (-1.35, 1.35):
        q = [(c + x, y) for x, y in arred(a - .55, 3.7, a + .55, 5.1, .2 if l > 0 else .5, 6, (0, 0, 1, 1))]; moldura("ocre" if l < 0 else "creme", recuo(q, -.05), 6.31, .055)
        if l > 0 or a < 0: cx("madeira_escura" if l < 0 else "lata_cinza", (c + a, 4.4, 6.08), (1.2, 1.5, .04), .005)
        for k in range(11 if l < 0 and a < 0 else 0): cx("madeira_escura", (c + a, 3.82 + k * .115, 6.13), (1.0, .02, .07), .004, (35, 0, 0))
        cx("creme", (c + a, 3.62, 6.38), (1.35, .08, .24), .025, seg=2)
    if l > 0:
        por("luz_quente", quadro(1.0, 1.3), (c - 1.35, 4.4, 6.105)); [cx("ferro", (c - 1.35 + d, 4.4, 6.14), (.03, 1.4, .03), .004) for d in (-.35, 0, .35)]
    V_ = denso([(c + 2.8, 6.3), (c - 2.8, 6.3)], .8)[::-1]; por("creme", varre(V_, [(0, 5.75), (.05, 5.77), (.08, 5.85), (.16, 5.92), (.17, 6.0), (.24, 6.04), (.24, 6.12), (0, 6.2)])); por("creme", varre(V_, [(0, 3.1), (.06, 3.12), (.08, 3.18), (.06, 3.24), (0, 3.26)]))
    por("granilite", varre(V_[:2] and denso([(c - 2.8, 6.3), (c - 1.9, 6.3)], .8), [(0, 0), (.05, 0), (.05, .55), (.03, .6), (0, .6)])); por("granilite", varre(denso([(c + 1.9, 6.3), (c + 2.8, 6.3)], .8), [(0, 0), (.05, 0), (.05, .55), (.03, .6), (0, .6)]))
    # ar-condicionado de janela, cano de chuva, padrao de luz
    cx("lata_branca", (c + l * .1, 4.0, 6.45), (.62, .42, .5), .03, seg=2); [cx("ferro", (c + l * .1, 3.86 + k * .045, 6.705), (.52, .015, .01), 0) for k in range(7)]; tubo("lata_cinza", [(c - l * 2.55, 6.0, 6.42), (c - l * 2.55, .3, 6.42), (c - l * 2.55, .12, 6.55)], .045, 8)
    por("lata_cinza", caixa(.36, .5, .16, .025, 2), (c + l * 2.2, 1.6, 6.4)); gira("preto", [(0, 0), (.09, 0), (.09, .03), (0, .04)], (c + l * 2.2, 1.68, 6.48), 18, (90, 0, 0)); tubo("lata_cinza", [(c + l * 2.2, 1.85, 6.4), (c + l * 2.2, 6.3, 6.4), (c + l * 2.2, 6.9, 6.4)], .022, 7)
# muros do beco leste
for l in (1,):
    for (px, pz, w, d) in ((13.2, 7.7, .36, 2.8), (13.2, 13.6, .36, 4.4), (16.4, 10.2, .36, 4.0), (14.8, 8.4, 3.4, .36), (14.8, 12.2, 3.4, .36)):
        cx("tijolo", (l * px, 2.3, pz), (w, 4.6, d), .02, div=PASSO); cx("concreto", (l * px, 4.65, pz), (w + .16, .12, d + .1), .04, seg=2)
    por("luz_quente", esfera(.06, 10, 7), (l * 15.9, 3.1, 10.2)); gira("ferro", [(.02, .1), (.05, .08), (.16, .0), (.15, 0), (.04, .07)], (l * 15.9, 3.12, 10.2), 16); tubo("ferro", [(l * 16.2, 3.4, 10.2), (l * 16.0, 3.45, 10.2), (l * 15.9, 3.2, 10.2)], .012, 6)
# ---------------------------------------------------------------- muro da frente
cx("tijolo", (-7.1, 1.55, 15.9), (14.1, 3.1, .36), .02, div=PASSO); cx("concreto", (7.05, 1.9, 15.9), (14.2, 3.8, .36), .02, div=PASSO)
for x in np.arange(-14, 14.1, 3.5): h_ = 3.2 if x < 0 else 3.95; cx("concreto", (x, h_ / 2, 15.84), (.34, h_, .5), .04, seg=2, div=PASSO); por("concreto", torno([(0, 0), (.25, 0), (.27, .04), (.2, .1), (0, .2)], 4), (x, h_, 15.84), (0, 45, 0))
cx("concreto", (-7.05, 3.14, 15.9), (14, .1, .5), .04, seg=2); cx("concreto", (7.05, 3.84, 15.9), (14, .1, .5), .04, seg=2)
for i in range(150):   # caco de vidro em cima do muro
    a = sorte(); por("verde" if i % 3 else "branco", (np.array([[-.03, 0, 0], [.03, 0, 0], [.01, .05 + a * .07, 0], [0, 0, .015]]), [[0, 1, 2], [1, 3, 2], [3, 0, 2]], None), (-14 + sorte() * 14, 3.17, 15.8 + sorte() * .2), (0, a * 360, sorte() * 40 - 20))
# cartazes colados por cima uns dos outros
for i in range(17):
    x = 1.0 + i * .52 + sorte() * .15; n_ = ("cartaz_baile", "cartaz_ouro", "cartaz_circo", "cartaz_baile")[i % 4]
    if 6.7 < x < 7.3: continue
    fig(n_, (x, 1.75 + sorte() * .35, 15.708 - i * .0012), .56, .82, (0, 180, sorte() * 7 - 3.5))
por("branco", texto("fiado só pra defunto", "yellowtail", .62, .004, 0), (-4.4, 1.75, 15.715), (0, 180, 3)); por("preto", texto("caroço mata", "yellowtail", .7, .004, 0), (-10.6, 1.4, 15.715), (0, 180, -5))
# ---------------------------------------------------------------- poste, fios e transformador
px, pz = -6.4, 8.3
gira("concreto", [(.17, 0), (.165, 2.0), (.14, 5.0), (.12, 8.2), (0, 8.22)], (px, 0, pz), 14)
for y in (7.6, 6.9): cx("concreto", (px, y, pz), (2.0, .1, .1), .015); [gira("branco", [(0, 0), (.03, 0), (.055, .03), (.03, .05), (.055, .08), (.03, .1), (.02, .14), (0, .14)], (px + a, y + .05, pz), 10) for a in (-.9, -.45, .45, .9)]
gira("lata_cinza", [(0, 0), (.24, 0), (.26, .03), (.26, .62), (.28, .64), (.28, .7), (.1, .76), (0, .76)], (px + .1, 5.7, pz + .38), 20); [cx("lata_cinza", (px + .1 + .29 * math.cos(a), 6.02, pz + .38 + .29 * math.sin(a)), (.09, .5, .012), .003, (0, -math.degrees(a), 0)) for a in np.linspace(-.6, pi + .6, 9)]
tubo("lata_cinza", [(px, 5.2, pz), (px, 5.5, pz + .6), (px, 5.62, pz + 1.5)], .03, 8, suaviza=5); por("lata_cinza", torno([(0, .06), (.05, .06), (.13, .03), (.15, -.01), (.14, -.02), (.05, .03)], 18), (px, 5.62, pz + 1.65), (0, 0, 0), (1, 1, 1.9)); por("luz_quente", esfera(.09, 12, 8), (px, 5.6, pz + 1.65), (0, 0, 0), (1, .7, 1.6))
for i in range(4):
    for dz, y in ((0, 7.72), (0, 7.02)): x = px + (-.9, -.45, .45, .9)[i]; tubo("preto", catenaria((-40, y - .2, pz + i * .22 - .3), (x, y, pz), .5, 14), .009, 4); tubo("preto", catenaria((x, y, pz), (40, y + .3, pz + i * .22 - .3), .9, 22), .009, 4)
for i in range(13): a = sorte(); tubo("preto", catenaria((-40, 5.0 + a, pz + .1), (px + .16 * math.cos(i), 5.1 + sorte() * .5, pz + .16 * math.sin(i)), .4 + a * .5, 12), .007 + .006 * sorte(), 4); tubo("preto", catenaria((px + .16 * math.cos(i), 5.1 + sorte() * .5, pz + .16 * math.sin(i)), (40, 5.2 + a, pz + .3 * a), .7 + a, 20), .007 + .006 * sorte(), 4)
for k in range(5):  # rolo de fio largado no poste
    r_ = .16 + k * .02; tubo("preto", [(px + r_ * math.cos(t) + .16, 4.75 + 1.5 * r_ * math.sin(t), pz + .15 + .02 * k) for t in np.linspace(0, 2 * pi, 20, endpoint=False)], .008, 4, fechado=True)
for x1, y1, z1 in ((-3.2, 5.0, 6.45), (8.9, 6.7, 6.4), (-13.2, 6.7, 6.4), (6.6, 5.2, 6.4)): tubo("preto", catenaria((px, 5.3, pz), (x1, y1, z1), .35, 14), .008, 4)
cx("branco", (px, 1.9, pz + .165), (.24, .32, .004), 0, (0, 0, 3)); por("preto", texto("ALUGA-SE\nQUARTO", "bebas", .1, .003, 0), (px, 1.9, pz + .169), (0, 0, 3))
# ---------------------------------------------------------------- orelhao de calçada (cabine propria, sem copiar modelo nenhum)
ox, oz = 8.2, 8.15
gira("lata_cinza", [(0, 0), (.16, 0), (.16, .02), (.045, .05), (.045, 1.0), (0, 1.0)], (ox, 0, oz), 14)
oc = arred(-.4, .92, .4, 2.12, .36, 9, (.2, .2, 1, 1)); 
por("lata_azul", placa(oc, .04, ch=.015, seg=2), (ox, 0, oz + .3), (0, 0, 0)); P = [(x, y) for x, y in oc]
V, F = [], []
for dz in (.3, -.12): V += [(x * (1 if dz > 0 else .97), y, dz) for x, y in P]
n = len(P); F = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]; por("lata_azul", dois_lados(np.array(V), F), (ox, 0, oz)); por("lata_azul", cano([(ox + x * .97, y, oz - .12) for x, y in P], .022, 7, True))
por("ferro", caixa(.27, .46, .16, .02, 2), (ox, 1.42, oz + .2)); cx("inox", (ox, 1.53, oz + .115), (.2, .16, .01), .004); [cx("ferro", (ox - .05 + (i % 3) * .05, 1.57 - (i // 3) * .037, oz + .108), (.03, .022, .008), .003) for i in range(12)]
tubo("preto", [(ox - .19, 1.6, oz + .12), (ox - .19, 1.56, oz + .06), (ox - .19, 1.42, oz + .06), (ox - .19, 1.38, oz + .12)], [.028, .02, .02, .028], 9); tubo("inox", [(ox - .19, 1.38, oz + .12), (ox - .2, 1.15, oz + .08), (ox - .08, 1.1, oz + .1), (ox - .04, 1.2, oz + .15)], .009, 6, suaviza=5)
# ---------------------------------------------------------------- lixo, tambor, caçamba de entulho
def saco(x, z, s=1., y=0):
    V, F, _ = esfera(.3, 14, 9, .85); V = V.copy(); a = np.arctan2(V[:, 2], V[:, 0]); V *= (1 + .09 * np.sin(a * 5 + x * 9) + .06 * np.sin(V[:, 1] * 22 + z * 7) + .05 * np.sin(a * 11))[:, None]; V[:, 1] = np.maximum(V[:, 1], -.2); por("saco", (V, F, None), (x, y + .2 * s, z), (0, x * 90, 0), s); gira("saco", [(.05, 0), (.03, .04), (.07, .12), (.04, .13)], (x, y + .43 * s, z), 9)
for x, z, s, y in ((-7.5, 7.0, 1, 0), (-7.0, 7.3, .85, 0), (-7.35, 7.6, .9, 0), (-7.25, 7.15, .8, .38), (-12.2, 7.3, 1.1, 0), (-11.7, 7.05, .9, 0), (12.3, 7.4, 1, 0)): saco(x, z, s, y)
for x, z in ((12.4, 14.9), (11.75, 15.1)): gira("lata_v" if x > 12 else "lata_azul", [(0, .02), (.27, .02), (.28, 0), (.285, .03), (.28, .3), (.295, .31), (.28, .33), (.28, .58), (.295, .6), (.28, .62), (.28, .86), (.295, .88), (.28, .9), (.26, .87), (0, .87)], (x, 0, z), 24)
cc = [(-1.5, .25), (1.5, .25), (1.85, 1.25), (-1.85, 1.25)]; por("lata_a", placa(cc, 1.5, ch=.03), (9.6, 0, 14.7)); por("lata_a", cano([(9.6 + x, 1.25, 14.7 + z) for x, z in ((-1.87, -.77), (1.87, -.77), (1.87, .77), (-1.87, .77))], .04, 6, True)); [cx("lata_a", (9.6 + d, .74, 13.93), (.07, 1.0, .05), .01) for d in (-1.2, -.4, .4, 1.2)]
for i in range(46): por(("concreto", "tijolo", "ocre")[i % 3], caixa(.16 + round(sorte(), 1) * .2, .1 + round(sorte(), 1) * .12, .14 + round(sorte(), 1) * .14, .015), (9.6 + (sorte() - .5) * 3.2, 1.2 + sorte() * .22 - .1, 14.7 + (sorte() - .5) * 1.2), (sorte() * 90, sorte() * 90, sorte() * 90))
# ---------------------------------------------------------------- carro parado: sedã quadradão dos anos 80, sem marca
def carro(px, pz, ry, mat, g="fixo"):
    X = np.array([-2.12, -2.1, -1.98, -1.4, -.9, -.62, 0, .55, 1.15, 1.45, 1.95, 2.1, 2.13]); topo_ = np.array([.62, .72, .82, .9, .94, .95, .95, .945, .93, .92, .88, .72, .6]); base = np.array([.46, .34, .28, .25, .24, .24, .24, .24, .24, .25, .28, .36, .46]); lar = np.array([.72, .77, .8, .825, .83, .83, .83, .83, .83, .825, .8, .76, .7])
    xs = np.linspace(-2.13, 2.13, 40); tp, bs, lg = (np.interp(xs, X, q) for q in (topo_, base, lar)); k = 28; V = []
    for x, t, b, w in zip(xs, tp, bs, lg):
        for a in np.linspace(0, 2 * pi, k, endpoint=False):
            c, s_ = math.cos(a), math.sin(a); e = .34; y = (t + b) / 2 + (t - b) / 2 * math.copysign(abs(s_) ** e, s_); zz = w * math.copysign(abs(c) ** (e if s_ < 0 else e * .9), c); zz *= 1 + .035 * math.exp(-((y - .68) / .05) ** 2) - .02 * max(0, y - .7) / .25; V.append((x, y, zz))
    F = [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(39) for j in range(k)] + [list(range(k))[::-1], [39 * k + j for j in range(k)]]
    Q = lambda M, p=(0, 0, 0), r=(0, 0, 0), e=1.: aplica(aplica(M, p, r, e), (px, 0, pz), (0, ry, 0)); pp = lambda mt, M, p=(0, 0, 0), r=(0, 0, 0), e=1.: por(mt, Q(M, p, r, e), grupo=g)
    V = np.array(V); vol = sum(np.dot(V[f[0]], np.cross(V[f[1]], V[f[2]])) for f in F[:-2]); F = F if vol > 0 else [f[::-1] for f in F]; pp(mat, (V, F, None))
    # cabine: vidro escuro com teto e colunas da cor do carro
    pf = [(-1.42, .9), (-.95, 1.34), (.42, 1.37), (1.0, .92)]; V = []
    for x, y in pf: w = .74 if y < 1 else .6; V += [(x, y, -w), (x, y, w)]
    pp("preto", (np.array(V), [[0, 1, 3, 2], [2, 3, 5, 4], [4, 5, 7, 6], [0, 2, 4, 6], [1, 7, 5, 3]], None)); pp(mat, placa(suave([(-1.0, -.56), (-1.0, .56), (.42, .57), (.46, 0), (.42, -.57)], 3, True), .05, ch=.022, seg=2), (0, 1.355, 0), (-90, 0, 0))
    for l in (-1, 1):
        for a, b in ((0, 1), (3, 2)): pp(mat, cano([(pf[a][0], pf[a][1], l * .745), (pf[b][0], pf[b][1] + .01, l * .605)], .034, 6))
        pp(mat, cano([(-.32, .92, l * .75), (-.3, 1.36, l * .605)], .03, 6)); pp("inox", cano([(-1.45, .935, l * .775), (1.0, .945, l * .775)], .009, 5)); pp("borracha", cano([(-1.95, .56, l * .845), (1.95, .56, l * .845)], .022, 5)); pp("ferro", caixa(.13, .025, .02, .006), (-.15, .8, l * .85)); pp("ferro", caixa(.13, .025, .02, .006), (-1.0, .8, l * .845)); pp("preto", caixa(.05, .1, .16, .02, 2), (.78, 1.0, l * .86))
        for x in (-1.3, 1.32):
            pp("borracha", torno([(0, 0), (.365, 0), (.365, .012), (0, .012)], 28), (x, .33, l * .822), (90 * l, 0, 0)); pp("borracha", torno([(.19, 0), (.27, -.01), (.3, .02), (.3, .15), (.27, .18), (.19, .17)], 26), (x, .3, l * .68), (90 * l, 0, 0)); pp("inox", torno([(0, .13), (.05, .14), (.06, .16), (.09, .13), (.17, .14), (.2, .17), (.2, .1)], 22), (x, .3, l * .68), (90 * l, 0, 0)); pp(mat, cano([(x + .385 * math.cos(a), .32 + .385 * math.sin(a), l * .838) for a in np.linspace(-.15, pi + .15, 16)], .02, 6))
        pp("branco", caixa(.06, .15, .3, .02, 2), (2.09, .69, l * .52)); pp("amarelo", caixa(.05, .13, .1, .015), (2.07, .69, l * .72)); pp("vermelho", caixa(.05, .17, .36, .02, 2), (-2.1, .68, l * .5)); 
    pp("preto", caixa(.05, .13, .72, .01), (2.1, .69, 0)); [pp("inox", caixa(.02, .008, .72, 0), (2.128, .64 + i * .025, 0)) for i in range(5)]; pp("inox", caixa(.12, .11, 1.62, .035, 2), (2.16, .43, 0)); pp("inox", caixa(.12, .11, 1.62, .035, 2), (-2.16, .43, 0)); pp("branco", caixa(.012, .11, .36, .004), (2.225, .43, 0)); pp("preto", texto("KDA 1994", "bebas", .085, .003, 0), (2.233, .43, 0), (0, 90, 0))
    pp("preto", cano([(.98, .975, -.1), (.6, 1.24, -.42)], .008, 4)); pp("preto", cano([(.98, .975, .5), (.62, 1.23, .15)], .008, 4))
carro(-9.4, 14.45, 2, "lata_azul"); carro(4.6, 14.55, 180, "pint_v" if "pint_v" in MAT else "lata_a")
# ---------------------------------------------------------------- arvore de calçada
def arvore(x, z, alt, seed, copa=2.2, folhas=520, g="fixo"):
    r = np.random.default_rng(seed); tr = suave([(x, -.1, z), (x + .1, alt * .3, z + .05), (x - .08, alt * .55, z - .1), (x + .15, alt * .8, z)], 6); por("caixote", cano(tr, np.linspace(.2, .09, len(tr)), 9), grupo=g); pontas = []
    for i in range(11):
        k = int(len(tr) * (.5 + .45 * i / 11)); a = i * 2.4 + r.random(); L = copa * (.6 + .5 * r.random()); p = tr[min(k, len(tr) - 1)]; e = p + np.array([L * math.cos(a), L * (.35 + .4 * r.random()), L * math.sin(a)]); gm = suave([p, (p + e) / 2 + np.array([0, .25, 0]), e], 5); por("caixote", cano(gm, np.linspace(.06, .014, len(gm)), 6), grupo=g); pontas += [gm[5], gm[8], e]
    V, F, UV = [], [], []
    for i in range(folhas):
        c = pontas[r.integers(len(pontas))] + r.normal(0, .42, 3) * np.array([1, .7, 1]); s_ = .34 + .3 * r.random(); M = rot(r.random() * 140 - 70, r.random() * 360, r.random() * 60); n = len(V); V += [c + M @ np.array(q) * s_ for q in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))]; F.append([n, n + 1, n + 2, n + 3]); UV.append([(0, 1), (1, 1), (1, 0), (0, 0)])
    por("folhagem", (np.array(V), F, UV), grupo=g)
arvore(-15.5, 8.1, 5.6, 1, 1.7); arvore(11.4, 17.6, 6.5, 2, 2.8, 700); arvore(-3.5, 18.2, 7.0, 3, 3.0, 760); arvore(-13.0, 17.5, 6.2, 5, 2.6, 600)
# vaso de comigo-ninguem-pode na porta
gira("tijolo", [(0, 0), (.15, 0), (.19, .3), (.21, .3), (.21, .35), (.18, .35), (.17, .29), (0, .29)], (.72, 0, 6.72), 18); gira("terra", [(0, .29), (.175, .29)], (.72, 0, 6.72), 14)
for i in range(13):
    a = i * 2.4; L = .32 + .18 * sorte(); d = np.array([math.cos(a), 0, math.sin(a)]); b = np.array([.72, .3, 6.72]); pts = suave([b, b + d * L * .35 + [0, L * .9, 0], b + d * L * 1.05 + [0, L * 1.1, 0], b + d * L * 1.5 + [0, L * .8, 0]], 4); lat = np.cross(d, [0, 1, 0]); V = []; w = np.interp(np.linspace(0, 1, len(pts)), [0, .3, .65, 1], [.012, .02, .075, .004])
    for q, ww in zip(pts, w): V += [q - lat * ww, q + [0, -.01, 0], q + lat * ww]
    F = [];
    for j in range(len(pts) - 1): F += [[j * 3, j * 3 + 1, j * 3 + 4, j * 3 + 3], [j * 3 + 1, j * 3 + 2, j * 3 + 5, j * 3 + 4]]
    por("planta", dois_lados(np.array(V), F))
# ---------------------------------------------------------------- predios altos la no fundo
for x, z, w, d, h_, t in ((-34, 62, 13, 12, 58, 0), (-17, 74, 11, 11, 78, 1), (-3, 66, 12, 10, 52, 2), (12, 80, 14, 12, 92, 0), (27, 63, 12, 12, 66, 1), (42, 72, 14, 12, 84, 2), (-50, 78, 15, 12, 80, 1), (4, 100, 13, 11, 110, 1), (-28, 105, 12, 12, 105, 2), (58, 88, 13, 12, 100, 0), (-24, -48, 12, 11, 70, 1), (-6, -60, 13, 12, 88, 0), (13, -50, 12, 12, 62, 2), (30, -58, 13, 12, 95, 1), (-42, -56, 13, 12, 92, 2)):
    V, F, _ = caixa(w, h_, d, 0); uv = []
    for f in F:
        a = V[f]; e = 0 if np.ptp(a[:, 0]) > .01 else 2; uv.append([((V[i][e]) / 18 + t * .37, -V[i][1] / 36 + t * .21) for i in f])
    por("tela_predio", (V, F, uv), (x, h_ / 2 - 4, z), (0, t * 9 - 8, 0)); por("concreto", caixa(w * .4, 5, d * .4, 0), (x, h_ - 2, z)); por("luz_vermelha", esfera(.35, 6, 4), (x, h_ + 2.2, z))
