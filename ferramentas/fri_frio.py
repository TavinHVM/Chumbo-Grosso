# freezer da cervejaria com pintura limpa: o daqui e novo
_fz = open(f"{AQUI}/comum_rua.py").read(); _fz = _fz[_fz.index('def freezer('):_fz.index('def pendente(')]; exec(_fz.replace('lata_branca', 'pint_b').replace('lata_azul', 'pint_a'))
# ---------------------------------------------------------------- lado frio: camara 1, antecamara, maquinas, camara 3, escada, escritorio e doca
def gelo_no(p, r=.12, n=5):
    """monte de gelo que cresceu em volta de cano ou canto"""
    for i in range(n): V, F, _ = esfera(1, 8, 5); e = r * (.5 + .7 * r_f.random()); por("geada", (V * np.array([e, e * .8, e]) * (1 + .15 * np.sin(V[:, :1] * 5 + i)), F, None), tuple(np.array(p) + r_f.normal(0, r * .7, 3)))
def pingente(x, y, z, n=6, larg=.5, eixo=0):
    for i in range(n): d = (i / max(n - 1, 1) - .5) * larg; L = .06 + .22 * r_f.random(); por("gelo", torno([(0, -L), (.006, -L * .7), (.016, -.02), (.02, 0)], 6), (x + (d if eixo == 0 else 0), y, z + (d if eixo else 0)))
def evaporador(x, y, z, ry=0, ligado=True):
    """forcador de ar no teto da camara, com helice, grade e gelo"""
    q = Q3(x, z, ry, y); por("pint_b", caixa(2.2, .62, .75, .03, 2), q(0, 0, 0), (0, ry, 0), divide=PASSO); por("lata_cinza", caixa(2.1, .03, .7, .01), q(0, -.36, 0), (0, ry, 0))
    for a in (-.68, 0, .68):
        por("preto", torno([(0, 0), (.27, 0)], 22), q(a, 0, .378), (90, ry, 0)); por("ferro", cano([q(a + .275 * math.cos(t), .275 * math.sin(t), .385) for t in np.linspace(0, 2 * pi, 22, endpoint=False)], .014, 5, True))
        for r_ in (.1, .19): por("ferro", cano([q(a + r_ * math.cos(t), r_ * math.sin(t), .4) for t in np.linspace(0, 2 * pi, 16, endpoint=False)], .005, 4, True))
        for k in range(4): por("aco", caixa(.22, .09, .008, .003), q(a + .12 * math.cos(k * pi / 2 + a), .12 * math.sin(k * pi / 2 + a), .385), (0, ry, math.degrees(k * pi / 2 + a)))
    for a in (-1.0, 1.0): tubo("ferro", [q(a, .3, 0), q(a, .75, 0)], .012, 5)
    c = q(0, -.38, .2); pingente(c[0], c[1], c[2], 9, 1.9, 0 if abs(ry) in (0, 180) else 1); [gelo_no(q(a, .28, .34), .07, 3) for a in (-.9, .3, .95)]
def cano_gelado(pts, r=.05, gelo=.6):
    """cano com manga de gelo irregular; gelo = quanto do comprimento esta coberto"""
    tubao(pts, r, "aco_velho")
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; s_ = .08
        while s_ < L - .25:
            e = min(L - .08 - s_, .5 + 1.6 * r_f.random() * gelo * 1.4); n = max(4, int(e / .11)); u = np.linspace(0, 1, n); f1, f2 = r_f.random(2) * 6; R = r * (1.12 + (.28 + .26 * np.sin(u * e * 7 + f1) ** 2 + .2 * np.sin(u * e * 17 + f2) ** 2) * np.minimum(1, np.minimum(u, 1 - u) * 7)); P = a + d * (s_ + u[:, None] * e); P[:, 1] -= (R - r) * .25; por("geada", cano(P, R, 8))
            if r_f.random() < .4 and abs(d[1]) < .5: c = P[n // 2]; pingente(c[0], c[1] - r, c[2], 3, .3, 0 if abs(d[0]) > .5 else 1)
            s_ += e + .06 + (1 - gelo) * 1.6 * r_f.random()
# ================================ CAMARA 1 x 13.3..26, z -19..-11.3 (aberta de proposito: atalho pra quem procura)
for x in (15.6, 18.6, 21.6, 24.4):
    trilho([(x, -18.6), (x, -11.7)], 2.85, 3.3, 1.7)
    for z in np.arange(-18.2, -11.8, .82):
        if r_f.random() < (.8 if x > 16 else .45) and not (x < 19 and -16.6 < z < -14.6): carcaca((x, 2.62, z), r_f.normal(0, 16), k=.98); sol((x, 1.55, z), (.46, 2.1, .3))
evaporador(23.0, 2.9, -11.75, 180); pilha(25.3, -18.3, 0, 4, 1, True); pilha(14.1, -12.0, 90, 3, 0, True); fluor(17.1, 3.12, -15.0, 0, True); fluor(23.0, 3.12, -15.6, 0, False); caixa_plastica(14.2, 0, -18.2, 12, "branco")
# ================================ ANTECAMARA x -5.7..20.6, z -32..-28.3
for x in (-3.2, 3.0, 8.0, 14.2, 18.8): fluor(x, HG - .1, -30.1, 90, x not in (3.0, 14.2))
cx("branco", (6.2, 3.05, -31.96), (2.6, .42, .04), .01, seg=2); por("azul", texto("CÂMARA 3", "bebas", .4, .006, 0), (6.2, 3.06, -31.93)); cx("luz_vermelha", (7.8, 3.05, -31.94), (.16, .16, .08), .03, seg=2)
# trilho da porta de correr isolada (a folha e peca solta) e gelo que vazou por baixo
tubo("inox", [(5.0, 2.86, -31.9), (9.6, 2.86, -31.9)], .03, 8); [cx("inox", (x, 2.86, -31.94), (.06, .12, .08), .01) for x in (5.1, 6.4, 8.0, 9.5)]
for i in range(16): gelo_no((5.1 + r_f.random() * 2.3, .02, -31.9 + r_f.random() * .25), .06, 3)
for x in (5.1, 7.3): [gelo_no((x, .2 + k * .35, -31.93), .045, 3) for k in range(8)]
pingente(6.2, 2.72, -31.86, 14, 2.2)
for x, z, ry, k, f in ((-3.0, -31.5, 0, 4, 0), (-1.5, -31.5, 4, 3, 2), (11.0, -31.5, 0, 5, 1), (12.6, -31.45, -3, 3, 0), (18.4, -31.4, 0, 4, 2), (16.6, -28.95, 0, 5, 0), (18.0, -28.95, 5, 4, 1), (6.9, -28.9, 0, 3, 0)): pilha(x, z, ry, k, f, True)
paleteira(14.6, -30.6, 200); [avental((-.6 + i * .6, 1.85, -28.36), 180, ("azul", "azul", "lona")[i], 1.2, .62, i) for i in range(3)]; por("branco", texto("JAPONA AQUI. DEVOLVA.", "bebas", .2, .004, 0), (0, 2.35, -28.32), (0, 180, 0))
cano_gelado([(-5.6, 3.2, -31.6), (4.0, 3.2, -31.6), (4.0, 3.2, -32.0)], .06, .5); cano_gelado([(-5.6, 3.0, -31.7), (20.2, 3.0, -31.75)], .035, .35)
# grade que deixa ver a escada
cx("branco", (20.3, 2.95, -30.1), (.03, .3, 1.7), .008); por("vermelho", texto("SÓ GERÊNCIA", "bebas", .26, .005, 0), (20.27, 2.96, -30.1), (0, -90, 0))
for x0, x1, a in ((-1.0, -.2, 0), (12.2, 13.0, 0)): por("luz_geladeira", quadro(.8, .6), ((x0 + x1) / 2, 1.6, -32.2)); por("luz_geladeira", quadro(.8, .6), ((x0 + x1) / 2, 1.6, -32.3), (0, 180, 0)); [cx("inox", ((x0 + x1) / 2, 1.6 + s_ * .31, -31.98), (.86, .05, .05), .01) for s_ in (-1, 1)]
# ================================ CASA DE MAQUINAS x -26..-6, z -46..-28.3
def compressor(x, z, ry):
    """compressor de amonia, bloco verde com volante e motor"""
    q = Q3(x, z, ry); pp = lambda m_, t, a, b, c, ch=.03, r=0: por(m_, caixa(*t, ch, 2), q(a, b, c), (0, ry, r), divide=PASSO); pp("concreto", (3.6, .3, 1.9), .2, .15, 0); pp("pint_g", (1.3, .75, .95), -.3, .75, 0, .08); pp("pint_g", (1.0, .5, .7), -.3, 1.3, 0, .06)
    for a in (-.6, -.0): por("pint_g", torno([(0, 0), (.2, 0), (.2, .32), (.23, .34), (.23, .42), (.05, .48), (0, .48)], 18), q(a, 1.5, 0), (0, ry, 0)); [por("aco", torno([(0, 0), (.02, 0), (.02, .04), (0, .04)], 6), q(a + .2 * math.cos(t), 1.92, .2 * math.sin(t))) for t in np.arange(0, 6.2, 1.05)]
    por("aco_velho", torno([(.62, -.09), (.74, -.09), (.76, -.05), (.76, .05), (.74, .09), (.62, .09)], 34), q(-.3, .95, .72), (90, ry, 0)); por("aco_velho", torno([(0, -.1), (.1, -.1), (.1, .1), (0, .1)], 14), q(-.3, .95, .72), (90, ry, 0)); [por("aco_velho", cano([q(-.3, .95, .72), q(-.3 + .66 * math.cos(t), .95 + .66 * math.sin(t), .72)], .035, 6)) for t in np.arange(.3, 6.4, 1.257)]
    por("lata_cinza", torno([(0, -.45), (.3, -.45), (.33, -.4), (.33, .38), (.28, .45), (0, .45)], 22), q(1.25, .72, .1), (90, ry, 0)); [por("lata_cinza", caixa(.02, .05, .7, .003), q(1.25 + .34 * math.cos(t), .72 + .34 * math.sin(t), .08), (0, ry, math.degrees(t) + 90)) for t in np.arange(0, 6.2, .42)]; por("aco_velho", torno([(0, -.08), (.16, -.08), (.16, .08), (0, .08)], 16), q(1.25, .72, .72), (90, ry, 0))
    for y in (.17, -.16): por("borracha", cano([q(-.3, .95 + (.76 if y > 0 else -.76), .72), q(1.25, .72 + y, .72)], .03, 4))
    pp("amarelo", (2.6, .04, .04), .45, 1.85, .92, .01); [por("amarelo", cano([q(a, .3, .92), q(a, 1.85, .92)], .018, 6)) for a in (-.85, .45, 1.75)]; por("latao", torno([(0, 0), (.09, 0), (.09, .05), (0, .05)], 16), q(.42, 1.42, .1), (0, ry, -90)); metal((x, .9, z), (3.4, 1.8, 1.7), ry)
compressor(-20.5, -35.0, 0); compressor(-20.5, -39.2, 0); compressor(-13.6, -42.6, 180)
def vaso(x, z, ry, L=4.2, r=.62, y=1.25):
    """tanque deitado de liquido"""
    q = Q3(x, z, ry); [por("aco_velho", torno([(r - .01, v - .035), (r + .012, v - .03), (r + .016, v), (r + .012, v + .03), (r - .01, v + .035)], 24), q(0, y, 0), (0, ry, 90)) for v in (-L / 2, -L / 6, L / 6, L / 2)]; por("vagao_c", torno([(0, -L / 2 - .3), (r * .55, -L / 2 - .22), (r * .9, -L / 2 - .08), (r, -L / 2)] + [(r, v) for v in np.linspace(-L / 2, L / 2, 7)[1:]] + [(r * .9, L / 2 + .08), (r * .55, L / 2 + .22), (0, L / 2 + .3)], 24), q(0, y, 0), (0, ry, 90)); [por("concreto", caixa(.3, y - .2, 1.0, .03), q(a, (y - .2) / 2, 0), (0, ry, 0)) for a in (-L / 3, L / 3)]; por("branco", texto("LÍQUIDO", "bebas", .42, .004, 0), q(0, y + .05, r + .004), (0, ry, 0)); metal((x, y / 2 + .3, z), (L + .4, y + r, 1.1), ry)
vaso(-24.6, -41.6, 90, 4.6); vaso(-11.0, -29.7, 0, 4.0)
# cavalete dos registros, encostado na parede da camara 3: o puzzle. as rodas e os ponteiros sao pecas soltas
RX, RZ = -6.65, (-34.0, -35.2, -36.4)
for z, m_, y1 in zip(RZ, ("azul", "verde", "vermelho"), (4.6, 4.3, 4.6)):
    tubo(m_, [(RX - .0, .25, z), (RX, y1, z)], .06, 12); gira(m_, [(.06, -.12), (.12, -.12), (.12, -.08), (.09, -.06), (.12, 0), (.09, .06), (.12, .08), (.12, .12), (.06, .12)], (RX, 1.25, z), 16); gira("aco_velho", [(0, 0), (.035, 0), (.035, .2), (0, .2)], (RX, 1.25, z), 10, (0, 0, 90)); gira("aco_velho", [(.06, -.02), (.13, -.02), (.13, .02), (.06, .02)], (RX, .5, z), 14); gira("aco_velho", [(.06, -.02), (.13, -.02), (.13, .02), (.06, .02)], (RX, 2.3, z), 14)
    cx("branco", (RX - .082, 1.95, z), (.012, .2, .6), .003); por("preto", texto({"azul": "LÍQUIDO", "verde": "RETORNO", "vermelho": "GÁS QUENTE"}[m_], "bebas", .13, .003, 0), (RX - .09, 1.95, z), (0, -90, 0)); [(cx("ferro", (RX - .089, 1.95 + a, z + b), (.006, .014, .014), .002)) for a in (-.08, .08) for b in (-.27, .27)]; [gira("aco_velho", [(.06, -.014), (.072, -.014), (.072, .014), (.06, .014)], (RX, 1.95 + a, z), 16) for a in (-.06, .06)]; tubo(m_, [(RX, y1, z), (-6.2, y1, z)], .06, 10)
cx("aco_velho", (RX + .25, .25, -35.2), (.1, .1, 3.2), .01); cx("aco_velho", (RX + .25, 2.45, -35.2), (.1, .1, 3.2), .01); [cx("aco_velho", (RX + .25, 1.3, z), (.1, 2.5, .1), .01) for z in (-33.4, -37.0)]; cx("concreto", (-6.7, .1, -35.2), (.8, .2, 3.8), .03, div=PASSO); metal((-6.6, 1.2, -35.2), (.5, 2.4, 3.2))
fig("fri_degelo", (-6.03, 2.0, -38.2), 1.15, 1.4, (0, -90, 0), borda="ferro"); por("fig_fri_manometro", placa([(.34 * math.cos(t), .34 * math.sin(t)) for t in np.linspace(0, 2 * pi, 30, endpoint=False)], .01, ch=0), (0, -5, 0)) if False else None
def relogio_fig(nome, p, r, ry):
    """mostrador redondo com aro; o ponteiro e do jogo"""
    n = 28; aneis = (.35, .7, .93); V = [(0, 0, .03)] + [(r * k * math.cos(t), r * k * math.sin(t), .03) for k in aneis for t in np.linspace(0, 2 * pi, n, endpoint=False)]; F = [[0, i + 1, (i + 1) % n + 1] for i in range(n)] + [[1 + k * n + i, 1 + (k + 1) * n + i, 1 + (k + 1) * n + (i + 1) % n, 1 + k * n + (i + 1) % n] for k in range(2) for i in range(n)]; U = [[(.5 + V[k][0] / r * .487, .5 - V[k][1] / r * .487) for k in f] for f in F]; por("fig_" + nome, (np.array(V), F, U), p, (0, ry, 0)); q = lambda a, b, c: tuple(np.array(p) + rot(0, ry, 0) @ np.array((a, b, c)))
    por("ferro", torno([(0, -.07), (r + .02, -.07), (r + .035, -.03), (r + .035, .03), (r + .01, .055), (r - .01, .04), (r - .02, .025), (r * .9, .02)], 34), p, (90, ry, 0)); return q
relogio_fig("fri_manometro", (-6.75, 2.85, -34.6), .26, -90); tubo("cobre", [(-6.68, 2.6, -34.6), (-6.65, 2.45, -34.2), (-6.65, 2.4, -34.0)], .012, 6)
relogio_fig("fri_termometro", (-6.12, 3.3, -36.4), .5, -90); relogio_fig("fri_termometro", (8.6, 2.1, -31.93), .24, 0)
# painel eletrico, tambor de oleo, bancada, cadeira do maquinista, exaustor
for i in range(4): cx("lata_cinza", (-24.6 + i * .82, 1.1, -28.62), (.8, 2.2, .6), .02, seg=2, div=PASSO); cx("inox", (-24.3 + i * .82, 1.2, -28.95), (.04, .16, .04), .01); cx(("luz_verde", "luz_vermelha", "luz_verde", "luz_verde")[i], (-24.6 + i * .82, 1.85, -28.93), (.05, .05, .02), .01); [cx("preto", (-24.75 + i * .82 + k * .15, 1.62, -28.93), (.09, .09, .015), .004) for k in range(3)]
metal((-23.4, 1.1, -28.65), (3.3, 2.2, .66)); [cx("amarelo", (-24.6 + i * .82, 2.05, -28.93), (.22, .2, .008), 0) for i in (0, 2)]
for x, z, m_ in ((-15.9, -29.0, "lata_v"), (-15.2, -29.2, "lata_azul"), (-25.4, -45.3, "lata_a"), (-24.7, -45.5, "lata_azul"), (-8.0, -45.2, "lata_v")): tambor(x, z, m_)
cx("tabua_crua", (-17.8, .84, -45.55), (3.0, .07, .8), .01, seg=2, div=PASSO); [cx("tabua_crua", (-17.8 + a, .4, -45.55 + b), (.09, .8, .09), .008) for a in (-1.4, 1.4) for b in (-.32, .32)]; sol((-17.8, .45, -45.55), (3, .9, .8)); [cx(("ferro", "aco", "lata_v")[i % 3], (-19 + i * .34, .9 + .02 * (i % 2), -45.5 + r_f.normal(0, .12)), (.22, .04, .05), .01, (0, r_f.random() * 180, 0)) for i in range(8)]; cx("tabua_crua", (-17.8, 1.9, -45.97), (2.8, 1.2, .03), .006); [tubo("aco", [(-19 + i * .3, 2.3, -45.94), (-19 + i * .3, 2.0 - .2 * r_f.random(), -45.94)], .014, 5) for i in range(9)]
fig("cartaz_baile", (-15.6, 2.1, -45.97), .62, .9, (0, 0, 2)); gira("luz_quente", [(0, 0), (.03, 0), (.03, .05), (0, .05)], (-16.6, .88, -45.4), 8) if False else None
gira("ferro", [(.55, -.06), (.62, -.06), (.62, .06), (.55, .06)], (-26.0, 3.9, -42.7), 26, (0, 0, 90)); gira("ferro", [(.55, -.06), (.62, -.06), (.62, .06), (.55, .06)], (-26.0, 3.9, -36.7), 26, (0, 0, 90))
for zc in (-42.7, -36.7): por("ferro", placa(arred(-1.3, -.7, 1.3, .7, .01, 1), .04, [[(.56 * math.cos(t), .56 * math.sin(t)) for t in np.linspace(0, 2 * pi, 22, endpoint=False)]], ch=.004), (-26.05, 3.9, zc), (0, 90, 0)); [por("aco_velho", caixa(.5, .2, .012, .004), tuple(np.array((-26.03, 3.9, zc)) + rot(0, 90, 0) @ np.array((.28 * math.cos(k * pi / 2 + .4), .28 * math.sin(k * pi / 2 + .4), 0))), (20, 90, math.degrees(k * pi / 2 + .4))) for k in range(4)]
for k, (y, z, r_) in enumerate(((4.6, -34.0, .06), (4.3, -35.2, .06), (4.6, -36.4, .06))): tubao([(-6.7, y, z), (-14.0, y, z), (-14.0, y, -38 - k), (-20.0, y, -38 - k), (-20.0, 2.0, -38 - k)], r_, ("azul", "verde", "vermelho")[k])
cano_gelado([(-6.4, 3.9, -39.5), (-12.5, 3.9, -39.5), (-12.5, 3.9, -30.5), (-6.2, 3.9, -30.5)], .09, .9); cano_gelado([(-24.6, 2.2, -39.4), (-24.6, 4.0, -39.4), (-24.6, 4.0, -31.0), (-20.5, 4.0, -31.0), (-20.5, 1.9, -34.5)], .08, .75); cano_gelado([(-13.0, 1.9, -29.7), (-13.0, 4.4, -29.7), (-13.0, 4.4, -44.0), (-13.6, 2.0, -42.6)], .06, .5)
[gelo_no((-6.3 - r_f.random() * .3, .1 + 2.4 * r_f.random(), -39.4 + r_f.random() * .5), .09, 3) for _ in range(5)]
for x, z in ((-20.0, -32.4), (-10.0, -34.0), (-10.0, -41.0), (-20.4, -43.6)): pendente(x, z, HM, 3.35, "lata_verde", True, .3)
cx("couro", (-9.0, .47, -43.6), (.5, .08, .5), .03, seg=2); cx("couro", (-9.0, .8, -43.85), (.5, .55, .07), .03, seg=2); [tubo("ferro", [(-9 + a, .45, -43.6 + b), (-9 + a, 0, -43.6 + b)], .013, 6) for a in (-.2, .2) for b in (-.2, .2)]; sol((-9, .4, -43.7), (.5, .8, .5)); caixote(-9.9, 0, -43.7, (.5, .5, .5), 12, marca=False); cx("preto", (-9.95, .6, -43.7), (.3, .19, .11), .02, (0, 60, 0), seg=2); tubo("inox", [(-9.85, .69, -43.62), (-9.7, 1.1, -43.5)], .004, 4)
for i in range(9): jornal(-25 + r_f.random() * 17, -29.8 - r_f.random() * 14, r_f.random() * 360)
por("fig_fri_termometro", quadro(.01, .01), (-20, -3, -30)) if False else None
# visor pra camara 3: um quadrado amarelo no escuro
[cx("inox", (-5.85, y, -40.2), (.05, .06, 1.14), .01) for y in (1.12, 1.98)]; [cx("inox", (-5.85, 1.55, z), (.05, .9, .06), .01) for z in (-40.74, -39.66)]; por("vidro", quadro(1.0, .8), (-5.4, 1.55, -40.2), (0, -90, 0)); sol((-5.4, 1.55, -40.2), (.1, .8, 1.0))
# ================================ CAMARA 3 x -5..20, z -50..-32.5
for x, z, ry in ((-.5, -33.0, 180 - 180), (4.0 + 6.5, -33.0, 0), (-1.0, -49.5, 180 + 180), (8.0, -49.5, 0), (16.5, -49.5, 0)): evaporador(x, 3.55, z + (0 if z > -40 else .1), 0 if z < -40 else 180)
PK = [(-3.6, -35.0, 90, 5, 0), (-3.6, -36.6, 88, 6, 2), (-3.6, -39.4, 90, 4, 1), (-3.7, -43.2, 92, 5, 0), (-3.6, -44.8, 90, 6, 1), (-3.6, -47.6, 90, 4, 0), (-.6, -46.2, 0, 5, 1), (.8, -46.3, 4, 4, 0), (2.8, -48.8, 0, 5, 0), (4.2, -48.8, -3, 6, 3), (10.6, -48.7, 0, 4, 0), (12.0, -48.8, 2, 5, 1), (14.8, -46.6, 90, 5, 0), (14.8, -45.0, 87, 4, 2), (18.9, -48.6, 90, 5, 0), (18.8, -41.0, 90, 5, 1), (18.9, -39.4, 90, 4, 0), (18.8, -34.0, 90, 6, 0), (15.6, -33.6, 0, 4, 1), (11.6, -36.4, 0, 5, 0), (13.0, -36.4, 3, 4, 2), (1.4, -34.0, 0, 5, 0), (.0, -38.6, 90, 4, 1)]
for a in PK: pilha(*a, True)
for x, z, ry in ((8.6, -44.2, 0), (3.6, -43.4, 90)): estante_aco(x, z, ry, 2.8, 2.5, neve=True)
# carcaca parada: dois trilhos que viram biombo
for x in (6.0, 8.6):
    trilho([(x, -42.6), (x, -34.6)], 3.0, HK, 2.0)
    for z in np.arange(-42.2, -35.0, .95):
        if not (-39.6 < z < -37.6) and r_f.random() < .88: roldana((x, 3.0, z), 90); carcaca((x, 2.66, z), 90 + r_f.normal(0, 14)); sol((x, 1.6, z), (.34, 2.1, .5))
# a linha do Caroco: balanca, saco, lacre. fica no fundo a direita, debaixo da unica luz quente
LX_, LZ_ = 16.4, -37.0
mesa_inox(LX_, LZ_, 4.2, 1.1, 90, tabua=False)
q = Q3(LX_, LZ_, 90)
gira("lata_v", [(0, 0), (.16, 0), (.16, .03), (.1, .06), (.1, .3), (.17, .34), (.17, .52), (0, .54)], q(1.2, .88, -.05), 20); gira("branco", [(0, 0), (.14, 0), (0, .002)], q(1.2, 1.32, .125), 22, (90, 90, 0)); gira("inox", [(0, .56), (.18, .56), (.24, .6), (.23, .6), (.17, .57), (0, .57)], q(1.2, .88, -.05), 22)
for i in range(46): por("caroco", esfera(.02 + .014 * r_f.random(), 6, 4, .85), q(1.2 + r_f.normal(0, .07), 1.46 + r_f.random() * .03, -.05 + r_f.normal(0, .07)))
for i in range(110): por("caroco", esfera(.018 + .016 * r_f.random(), 6, 4, .85), q(.35 + r_f.normal(0, .2), .9 + r_f.random() * .05, r_f.normal(0, .17)))
def saco_quilo(p, ry, tomba=0):
    """saco plastico de um quilo com pedra amarela e lacre de chumbo na boca"""
    V, F, _ = esfera(.12, 12, 8, 1.15); V = V.copy(); V *= (1 + .07 * np.sin(np.arctan2(V[:, 2], V[:, 0]) * 6))[:, None]; V[:, 1] = np.maximum(V[:, 1], -.09); R_ = rot(tomba, ry, 0); por("caroco", (V * .95, F, None), tuple(np.array(p) + R_ @ np.array((0, .1, 0))), (tomba, ry, 0)); por("plastico", torno([(.05, 0), (.018, .035), (.03, .06), (.06, .11)], 9, tampa=False), tuple(np.array(p) + R_ @ np.array((0, .2, 0))), (tomba, ry, 0)); por("aco_velho", torno([(0, 0), (.022, 0), (.022, .012), (0, .012)], 10), tuple(np.array(p) + R_ @ np.array((0, .235, .022))), (90 + tomba, ry, 0))
for i in range(9): saco_quilo(q(-.6 - (i % 5) * .27, .88, -.25 + (i // 5) * .3), r_f.random() * 360)
for i in range(5): saco_quilo(q(-1.4 + i * .5, .27, .05 * (i % 2)), r_f.random() * 360)
cx("papelao", q(-1.85, .98, .3), (.3, .2, .3), .006); [por("aco_velho", torno([(0, 0), (.02, 0), (.02, .01), (0, .01)], 8), q(-1.85 + r_f.normal(0, .06), 1.09, .3 + r_f.normal(0, .06))) for i in range(24)]
cx("papel", q(.0, .885, .42), (.22, .004, .3), 0, (0, 96, 0))
for z in (-34.4, -33.6): pass
for x, z, ry, ab in ((19.35, -37.6, 270, False), (19.35, -35.9, 270, True), (13.6, -39.6, 0, False), (11.9, -39.6, 0, False)): freezer(x, z, ry, ab)
pendente(LX_, LZ_, HK, 2.35, "lata_verde", True, .36)
for x, z, a in ((-1.2, -41.0, True), (6.9, -46.0, True), (12.4, -43.2, False), (2.4, -36.6, False)): fluor(x, HK - .5, z, 0, a); [tubo("ferro", [(x + d, HK, z), (x + d, HK - .43, z)], .005, 4) for d in (-.5, .5)]
# neve no chao: crosta fina e irregular, mais grossa perto da parede e dos forcadores
def neve_chao(x, z, r, alt=.02):
    n, m_ = 18, 4; f1, f2 = r_f.random() * 6, r_f.random() * 6; V = [(0, alt, 0)]; F = []
    for k in range(1, m_ + 1):
        for i in range(n): t = 2 * pi * i / n; e = r * k / m_ * (1 + .22 * math.sin(2 * t + f1) + .16 * math.sin(5 * t + f2) + .08 * math.sin(9 * t + f1)); V.append((e * math.cos(t), max(.004, alt * (1 - (k / m_) ** 2)), e * math.sin(t) * .8))
    F += [[0, 1 + (i + 1) % n, 1 + i] for i in range(n)]
    for k in range(m_ - 1): F += [[1 + k * n + i, 1 + k * n + (i + 1) % n, 1 + (k + 1) * n + (i + 1) % n, 1 + (k + 1) * n + i] for i in range(n)]
    por("geada", (np.array(V), F, None), (x, 0, z))
for i in range(20):
    x, z = -4.6 + r_f.random() * 24, (-49.5 if i % 2 else -33.1) + r_f.normal(0, .2); neve_chao(x, z, .3 + .4 * r_f.random(), .05 + .05 * r_f.random())
for x0, x1, z, l in ((-5, 20, -32.5, -1), (-5, 20, -50, 1)): rodx(x0, x1, z, l, VK if z > -40 else (), "geada", 0, .34, .22)
rodz(-5, -50, -32.5, 1, (), "geada", 0, .34, .22); rodz(20, -50, -32.5, -1, VKS, "geada", 0, .34, .22)
cx("branco", (19.96, 2.75, -45.0), (.03, .3, 1.5), .008); por("vermelho", texto("SAÍDA", "bebas", .28, .005, 0), (19.93, 2.76, -45.0), (0, -90, 0))
# ================================ ESCADA x 20.6..26, z -50..-28
for x, z, ry in ((25.4, -48.8, 0), (24.2, -49.0, 6)): pilha(x, z, ry, 3, 1)
pendente(22.4, -43.0, HS, 3.2, "lata_verde", True, .34); pendente(23.2, -31.0, HS, 6.6, "lata_verde", True, .34)
cx("vermelho", (20.72, 1.35, -39.0), (.2, .8, .7), .03, seg=2); cx("vidro", (20.83, 1.35, -39.0), (.01, .5, .5), 0) if False else None; por("branco", texto("INCÊNDIO", "bebas", .16, .004, 0), (20.83, 1.6, -39.0), (0, 90, 0)); tubao([(20.9, 7.6, -49.5), (20.9, 7.6, -28.8)], .06, "lata_v"); tubao([(20.9, 1.8, -39.0), (20.9, 7.6, -39.0)], .04, "lata_v")
pilha(25.2, -30.0, 90, 4, 2); caixote(22.0, 0, -29.3, (1.0, .9, .9), 9)
por("vermelho", texto("GERÊNCIA", "bebas", .5, .006, 0), (24.2, 7.0, -28.33), (0, 180, 0)); por("ferro", placa([(-.35, -.1), (.1, -.1), (.1, -.22), (.4, 0), (.1, .22), (.1, .1), (-.35, .1)], .02, ch=.003), (26.17, 2.2, -42.4), (0, -90, 25))
# ================================ ESCRITORIO DO VALDIVIO x 13.3..26, z -28..-11.3, piso em 4
OY = 4.0
por("couro", caixa(5.2, .02, 6.2, .008), (21.8, OY + .012, -19.4), divide=PASSO); [cx("latao", (21.8, OY + .022, -19.4 + s_ * 2.9), (5.0, .006, .08), 0) for s_ in (-1, 1)]
# mesa grande: o tampo atravessavel e peca do jogo; aqui fica o que esta em cima dela? nao: so o fundo da sala
def cabeca_boi(p, ry, e=1.):
    """cabeca de boi empalhada numa placa de madeira"""
    q = lambda a, b, c: tuple(np.array(p) + rot(0, ry, 0) @ np.array((a * e, b * e, c * e))); por("madeira_escura", placa(arred(-.34 * e, -.45 * e, .34 * e, .4 * e, .2 * e, 6), .04, ch=.012), p, (0, ry, 0)); secs = [(.02, .24, .3, .06), (.2, .23, .27, .05), (.36, .2, .23, .0), (.52, .15, .17, -.1), (.68, .115, .13, -.2), (.8, .12, .11, -.26), (.86, .07, .06, -.27)]; n = 14; V = []
    for z, a, b, y in secs: V += [(a * math.cos(t), y + b * math.sin(t), z) for t in np.linspace(0, 2 * pi, n, endpoint=False)]
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(secs) - 1) for j in range(n)] + [[(len(secs) - 1) * n + j for j in range(n)]]; por("papelao", (np.array(V) * e, F, None), p, (0, ry, 0))
    for l in (-1, 1): por("osso", cano([q(l * .16, .24, .24), q(l * .36, .32, .24), q(l * .52, .44, .28), q(l * .56, .62, .34)], [.055 * e, .045 * e, .028 * e, .008 * e], 9)); por("papelao", placa([(0, 0), (.24, .05), (.26, -.05), (.1, -.1)], .025, ch=.006), q(l * .18, .1, .2), (0, ry + (0 if l > 0 else 180), 0), e); por("preto", esfera(.03 * e, 8, 6), q(l * .165, .06, .42)); por("preto", esfera(.02 * e, 6, 5), q(l * .05, -.24, .84))
cabeca_boi((25.98, OY + 2.15, -19.4), -90, 1.15)
fig("fri_diploma", (25.98, OY + 1.9, -17.4), 1.0, .72, (0, -90, 0), borda="latao"); fig("folhinha", (25.98, OY + 1.8, -21.6), .42, .62, (0, -90, 1)); fig("fri_cortes", (17.0, OY + 1.8, -11.33), 1.7, 1.15, (0, 180, 0), borda="madeira_escura")
def sofa(x, z, ry, L=2.2, y=0):
    q = Q3(x, z, ry, y); por("couro", caixa(L, .3, .85, .07, 3), q(0, .27, 0), (0, ry, 0)); por("couro", caixa(L, .55, .24, .09, 3), q(0, .62, -.34), (-8, ry, 0)); [por("couro", caixa(.24, .52, .85, .08, 3), q(s_ * (L / 2 - .1), .36, 0), (0, ry, 0)) for s_ in (-1, 1)]; [por("couro", caixa((L - .5) / 2, .14, .6, .05, 3), q(s_ * (L - .5) / 4, .46, .08), (0, ry, 0)) for s_ in (-1, 1)]; sol((x, y + .4, z), (L, .8, .9), ry)
sofa(16.4, -26.9, 0, 2.4, OY); sofa(14.6, -24.4, 90, 1.5, OY)
def estante_y(x, z, ry, y):
    q = Q3(x, z, ry, y); [por("madeira_escura", caixa(.05, 2.3, .4, .006), q(a, 1.15, 0), (0, ry, 0)) for a in (-.95, 0, .95)]; por("madeira_escura", caixa(1.9, 2.3, .02, 0), q(0, 1.15, -.19), (0, ry, 0))
    for k in range(5):
        por("madeira_escura", caixa(1.9, .04, .4, .006), q(0, .1 + k * .54, 0), (0, ry, 0)); a = -.9
        while a < .85 and k < 4:
            e = .035 + .04 * r_f.random(); hh = .28 + .1 * r_f.random()
            if r_f.random() < .8 and abs(a) > .05: por(r_f.choice(["couro", "couro_verde", "azul", "papelao", "papel"]), caixa(round(e, 2), round(hh, 2), .26, .004), q(a + e / 2, .125 + k * .54 + hh / 2, 0), (0, ry, 0))
            a += e + .005
    sol((x, y + 1.15, z), (1.9, 2.3, .42), ry)
estante_y(21.0, -27.7, 0, OY); estante_y(18.8, -27.7, 0, OY)
cx("lata_verde", (25.55, OY + .67, -26.6), (.7, 1.34, .9), .02, seg=2); [cx("lata_verde", (25.19, OY + .2 + k * .315, -26.6), (.03, .29, .82), .008) for k in range(4)]; sol((25.55, OY + .67, -26.6), (.7, 1.34, .9)); gira("latao", [(0, 0), (.09, 0), (.02, .06), (.03, .14), (.12, .26), (.13, .36), (.11, .36), (.0, .2)], (25.55, OY + 1.34, -26.5), 16); gira("latao", [(0, 0), (.07, 0), (.02, .05), (.02, .1), (.09, .2), (.0, .16)], (25.5, OY + 1.34, -26.85), 14)
cx("pint_b", (25.6, OY + .45, -12.4), (.7, .9, .65), .03, seg=2); sol((25.6, OY + .45, -12.4), (.7, .9, .65)); gira("inox", [(0, 0), (.09, 0), (.1, .2), (.08, .26), (.03, .28), (0, .3)], (25.6, OY + .9, -12.3), 16); [gira("branco", [(0, 0), (.02, 0), (.028, .05), (.026, .05), (.018, .006), (0, .006)], (25.4 + k * .1, OY + .9, -12.6), 10) for k in range(3)]
for z in (-26.3, -20.6, -14.9): V = arvore if False else None
gira("telha", [(0, 0), (.2, 0), (.27, .42), (.3, .42), (.3, .5), (.25, .5), (0, .44)], (14.0, OY, -12.1), 20); 
for i in range(15): a = i * 2.4; L = .5 + .5 * r_f.random(); d = np.array([math.cos(a), 0, math.sin(a)]); b = np.array([14.0, OY + .45, -12.1]); pts = suave([b, b + d * L * .3 + [0, L * .9, 0], b + d * L * .8 + [0, L * 1.1, 0], b + d * L * 1.1 + [0, L * .75, 0]], 4); lat = np.cross(d, [0, 1, 0]); w = np.interp(np.linspace(0, 1, len(pts)), [0, .3, .65, 1], [.012, .03, .085, .004]); V = [r for q_, ww in zip(pts, w) for r in (q_ - lat * ww, q_ + [0, -.012, 0], q_ + lat * ww)]; F = [f for j in range(len(pts) - 1) for f in ([j * 3, j * 3 + 1, j * 3 + 4, j * 3 + 3], [j * 3 + 1, j * 3 + 2, j * 3 + 5, j * 3 + 4])]; por("planta", dois_lados(np.array(V), F))
gira("madeira_escura", [(0, 2.1), (.03, 2.1), (.04, 0), (.0, 0)][::-1], (24.9, OY, -13.4), 8) if False else None
pendente(21.6, -19.4, HO, OY + 2.35, "lata_verde", True, .42); globo_ = None
for z in (-24.6, -14.4): gira("luz_globo", [(0, -.14), (.1, -.1), (.14, 0), (.1, .1), (0, .12)], (19.6, HO - .2, z), 16); gira("latao", [(0, 0), (.08, 0), (.05, .1), (0, .1)], (19.6, HO - .1, z), 12)
# lambri: ripa em pe e baguete
for z in np.arange(-27.6, -11.6, .8): cx("madeira_escura", (26.17, OY + .5, z), (.03, 1.0, .06), .008)
cx("madeira_escura", (26.16, OY + 1.03, -19.6), (.05, .07, 16.4), .015, div=PASSO); cx("madeira_escura", (19.7, OY + 1.03, -27.98), (12.6, .07, .05), .015, div=PASSO); cx("madeira_escura", (19.7, OY + 1.03, -11.32), (12.6, .07, .05), .015, div=PASSO)
# ================================ DOCA x 11.5..26, z -11..0, piso 1.1
DY = 1.1
for x, z, ry, k, f in ((12.4, -9.9, 0, 5, 0), (12.5, -8.6, 90, 4, 1), (14.0, -10.1, 3, 3, 2), (12.4, -1.2, 0, 4, 0), (17.4, -10.2, 0, 5, 2), (18.8, -10.2, -3, 4, 0)): pilha(x, z, ry, k, f, y=DY)
def tambor_y(x, z, mat, y): tambor(x, z, mat, y)
# o tambor que veio de Santos
tambor(20.9, -8.6, "lata_azul", DY); tambor(21.6, -9.4, "lata_azul", DY); tambor(20.4, -9.7, "aco_velho", DY)
for i, (t, s_) in enumerate((("HARLAN BAY", .125), ("SANTOS", .1), ("12/88", .1))): V, F, _ = texto(t, "bebas", s_, .002, 0); a = V[:, 0] / .296; por("branco", (np.stack([.298 * np.sin(a), V[:, 1] + .74 - i * .125, .298 * np.cos(a) + V[:, 2]], 1), F, None), (20.9, DY, -8.6), (0, -18, 0))
# a cadeira, a corda e o cafe
def cadeira_f(x, y, z, ry):
    q = Q3(x, z, ry, y); por("madeira", caixa(.42, .035, .42, .012, 2), q(0, .45, 0), (0, ry, 0)); [por("madeira", caixa(.04, .45, .04, .008), q(a, .225, b), (0, ry, 0)) for a in (-.17, .17) for b in (-.17, .17)]; [por("madeira", caixa(.04, .55, .035, .008), q(a, .73, -.19), (-6, ry, 0)) for a in (-.17, .17)]; [por("madeira", caixa(.36, .07, .02, .006), q(0, yy, -.2 - (yy - .7) * .1), (-6, ry, 0)) for yy in (.68, .82, .96)]; por("madeira", caixa(.34, .03, .02, .006), q(0, .2, .17), (0, ry, 0))
cadeira_f(17.2, DY, -5.2, 24); sol((17.2, DY + .4, -5.2), (.4, .8, .4))
corda = suave([(17.0, DY + .5, -5.35), (16.8, DY + .2, -5.1), (16.7, DY + .015, -4.8), (17.0, DY + .015, -4.4), (17.5, DY + .015, -4.5), (17.6, DY + .015, -4.9), (17.2, DY + .02, -4.7), (17.9, DY + .015, -4.2), (18.3, DY + .015, -4.6)], 6); por("barbante", cano(corda, .014, 6)); por("barbante", cano(suave([(17.36, DY + .8, -5.42), (17.1, DY + .82, -5.36), (17.0, DY + .76, -5.44), (17.3, DY + .74, -5.5)], 5, True), .014, 6, True))
caixote(16.3, DY, -5.7, (.6, .45, .5), -12, marca=False); copo_lagoinha(16.25, -5.65, DY + .455, "cafe"); [cx("papel", (16.42 + r_f.normal(0, .05), DY + .458 + i * .002, -5.72 + r_f.normal(0, .06)), (.05, .003, .035), 0, (0, r_f.random() * 180, 0)) for i in range(4)]
pendente(17.2, -5.2, HQ, DY + 3.0, "lata_verde", True, .42)
# porta de enrolar 1 fechada pelo bau encostado; a 2 e peca solta. trilhos, batente, painel, prancha
def enrolar(x0, x1, z, y0, y1, mat="lata_cinza"):
    n = round((y1 - y0) * 9); P = [(.022 * abs(math.sin(i * pi / 3)), y0 + i * (y1 - y0) / (n * 3)) for i in range(n * 3 + 1)]; por(mat, varre(denso([(x0, z), (x1, z)], .8), P)); por(mat, varre(denso([(x1, z), (x0, z)], .8), P))
for x0, x1 in ((13.2, 16.4), (18.4, 21.6)):
    for x in (x0 - .06, x1 + .06): cx("aco_velho", (x, 2.8, -.06), (.12, 3.5, .1), .01); cx("amarelo", (x, 1.55, -.14), (.16, .9, .1), .03, seg=2)
    por("lata_cinza", torno([(0, -1.75), (.26, -1.75), (.26, 1.75), (0, 1.75)], 18), ((x0 + x1) / 2, 4.62, -.3), (0, 0, 90)); cx("aco_velho", ((x0 + x1) / 2, 1.115, -.5), (3.0, .03, 1.0), .006)
for x, t in ((14.8, "1"), (20.0, "2")): cx("amarelo", (x, 5.25, -.02), (.8, .8, .03), .01); por("preto", texto(t, "bebas", .75, .006, 0), (x, 5.27, -.045), (0, 180, 0))
fluor(15.0, HQ - 2.4, -8.0, 0, True); fluor(20.6, HQ - 2.4, -3.0, 0, True); [tubo("ferro", [(x + d, HQ, z), (x + d, HQ - 2.33, z)], .006, 4) for x, z in ((15.0, -8.0), (20.6, -3.0)) for d in (-.5, .5)]
for x in (14.5, 18.5, 22.5): cx("aco_velho", (x, 7.6, -5.5), (.12, .24, 11), .01, div=1.2)
paleteira(22.6, -2.0, 60) if False else None
por("preto", caixa(.01, .01, .01, 0), (0, -9, 0)) if False else None
fig("fri_lousa", (11.53, DY + 1.9, -5.4), 1.6, 1.1, (0, 90, 0), borda="madeira")
cx("branco", (-5.66, 2.62, -30.28), (.03, .34, 2.2), .01); por("vermelho", texto("CASA DE MÁQUINAS", "bebas", .28, .006, 0), (-5.63, 2.63, -30.28), (0, 90, 0))
