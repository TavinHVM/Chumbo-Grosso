# ================================================================ predios em volta, avenida, Alencastro (joga dentro) e Secretaria (so o gabinete)
def fachadao(a, b, andares, mat, seed, terreo=3.6, alto=3.2, prof=9, lojas=True, letreiro=None, acesas=.08, fecha=True, col=True):
    """predio de fundo com miolo escuro atras do vidro. a, b no sentido em que a rua fica a direita de quem anda"""
    r = np.random.default_rng(seed); a, b = np.array(a, float), np.array(b, float); L = math.dist(a, b); d = (b - a) / L; n = np.array([-d[1], d[0]]); ry = math.degrees(math.atan2(-d[1], d[0])); H = terreo + andares * alto + .9
    P = lambda u, y, k=0.: (a[0] + d[0] * u + n[0] * k, y, a[1] + d[1] * u + n[1] * k); vs = []; nl = max(1, int(L / 4.2)); w = L / nl; por_ = lambda m_, M, u, y, k: por(m_, M, P(u, y, k), (0, ry, 0))
    if lojas:
        for i in range(nl): vs.append((i * w + .5, i * w + w - .5, 0, terreo - .9))
    nj = max(1, int(L / 2.4)); wj = L / nj
    for k in range(andares):
        for i in range(nj): vs.append((i * wj + wj * .22, i * wj + wj * .78, terreo + k * alto + .8, terreo + k * alto + 2.4))
    global PASSO; p0 = PASSO; PASSO = p0 * 2.2
    muro(a, b, 0, terreo, .36, [v for v in vs if v[2] == 0], [(.8, "granilite"), (None, mat)], (), reveste="creme", colide=False); muro(a, b, terreo, H, .36, [v for v in vs if v[2]], [(None, mat)], (), reveste="creme", colide=False); PASSO = p0
    por_("creme", caixa(L + .3, .34, .5, .04), L / 2, H - .1, .1); por_("creme", caixa(L + .1, .16, .3, .03), L / 2, terreo - .2, .2)
    for x0, x1, y0, y1 in vs:
        c = (x0 + x1) / 2; ww = x1 - x0; hh = y1 - y0
        if y0 == 0:   # porta de enrolar
            m_ = ("lata_verde", "lata_cinza", "lata_a", "lata_azul", "zinco")[r.integers(5)]; por_(m_, caixa(ww, hh, .05, 0), c, hh / 2, -.02); [por_("ferro", caixa(ww, .012, .02, 0), c, .16 + j * .2, .01) for j in range(int(hh / .2))]; por_("lata_cinza", caixa(ww + .1, .22, .24, .015), c, hh + .02, .1)
            if r.random() < .5: por_("branco", texto(("Tecidos", "Sapataria", "Ótica", "Relojoeiro", "Lanches", "Discos", "Aviamentos", "Fotocópia")[r.integers(8)], ("bebas", "yellowtail")[r.integers(2)], .5, .03, .004), c, hh + .24, .2)
        else:
            lit = r.random() < acesas; por_("luz_janela" if lit else "preto", quadro(ww, hh), c, (y0 + y1) / 2, -.12); por_("ferro", caixa(.04, hh, .04, 0), c, (y0 + y1) / 2, -.06); por_("ferro", caixa(ww, .04, .04, 0), c, y0 + hh * .62, -.06); por_("creme", caixa(ww + .2, .07, .22, .015), c, y0 - .03, .22)
            if r.random() < .22: por_("lata_branca", caixa(.6, .4, .5, .03, 2), c + ww * .1, y0 + .22, .3)
            elif r.random() < .25: por_(("tabua_verde", "tabua_azul")[r.integers(2)], caixa(ww * .5, hh, .03, .005), c + ww * .25, (y0 + y1) / 2, -.02)
    if letreiro: por_(letreiro[1], texto(letreiro[0], letreiro[2], letreiro[3], .1, .01), L / 2, H + .5, 0)
    m0 = P(L / 2, H - .4, -prof / 2); por("concreto", caixa(L, .12, prof, 0), m0, (0, ry, 0), divide=3.)
    for u, s_ in ((0, 1), (L, -1)): por(mat, caixa(.2, H, prof, 0), P(u + .1 * s_, H / 2, -prof / 2), (0, ry, 0), divide=2.4)
    if r.random() < .6: por("concreto", caixa(3, 2.2, 3, .03), P(L * .4, H + .7, -prof * .5), (0, ry, 0), divide=2.)
    if col: sol(P(L / 2, 3, -.2), (L, 6, .7), ry)
# avenida Goias: canteiro no meio, predios dos dois lados
fachadao((-15, 84), (-15, 72), 3, "desc_creme", 1); fachadao((-15, 72), (-15, 60), 5, "ocre", 2, letreiro=("HOTEL MARAJÁ", "vermelho", "bebas", 1.3)); fachadao((-15, 60), (-15, 46), 2, "desc_azul", 3)
fachadao((15, 46), (15, 60), 4, "desc_branco", 4, letreiro=("Casa Lisboa", "branco", "yellowtail", 1.6)); fachadao((15, 60), (15, 71.6), 2, "desc_verde", 5)
fachadao((-15, 46), (-38, 30), 4, "desc_branco", 6, letreiro=("CINE CAPIVARA", "vermelho", "bebas", 1.5)); fachadao((-38, 30), (-46, 8), 3, "ocre", 7)
fachadao((22, -40), (45, -9.4), 3, "desc_creme", 8, lojas=False); fachadao((45, 15.4), (15, 46), 5, "desc_azul", 9, letreiro=("PREVIDÊNCIA", "branco", "bebas", 1.2))
predios([(-70, 60, 13, 12, 62, 0), (-62, 96, 12, 11, 84, 1), (-24, 112, 14, 12, 96, 2), (8, 118, 12, 12, 110, 0), (40, 104, 13, 12, 78, 1), (72, 82, 14, 12, 92, 2), (90, 40, 13, 12, 70, 0), (92, -8, 12, 12, 86, 1), (76, -56, 14, 12, 74, 2), (40, -88, 13, 12, 88, 0), (-88, 20, 12, 12, 76, 1), (-84, -24, 13, 12, 58, 2)])
# fim da avenida: tapume de carro alegorico e onibus
onibus(-6.4, 85.4, 2, "RECOLHE", "vagao_c", "vagao_v"); onibus(7.0, 86.2, 181, "PRAÇA CÍVICA", "vagao_c", "vagao_a"); sol((0, 2, 84.4), (31, 4, .4))
# canteiro central
CAN = arred(-2.6, 47, 2.6, 82, 1.2, 6); por("terra", grade(placa([(x, -z) for x, z in CAN][::-1], .2, ch=.02), 1.3), (0, .02, 0), (-90, 0, 0)); tubo("concreto", [(x, .1, z) for x, z in CAN], .1, 6, fechado=True); sol((0, .02, 64.5), (4.8, .2, 34.6))
deitado("grama", arred(-2.4, 57, 2.4, 81.6, 1.0, 5), .16, .04, 1.0)
for i, z in enumerate((60, 65.5, 71, 76.5)): arvore(0, z, 7.6 + .6 * (i % 2), 340 + i, 3.0, 560); cil((0, 1.4, z), .24, 2.8)
SO_DEFINE = 1; exec(open(f"{AQUI}/cidade.py").read()); del SO_DEFINE
for x, z, ry in ((-13.6, 57, 90), (13.6, 66, 270), (-13.6, 69, 90), (13.6, 53, 270)):   # bancas fechadas
    q = loc(x, z, ry); g_ = (0, ry, 0); banca(x, z, ry); saco(x + .2, z + 2.0, 1.1); saco(x - .2, z - 2.1, .9)
for x, z in ((-8.6, 50), (-8.6, 64), (-8.6, 78), (8.6, 57), (8.6, 71)): poste(x * 1.44, z, 1, 7.6)
for x, z, ry, m_ in ((-11.6, 74.6, 91, "lata_azul"), (-11.7, 62.2, 89, "lata_a"), (11.7, 58.8, 270, "lata_v"), (11.7, 49.6, 268, "lata_cinza"), (-11.6, 52.0, 90, "lata_branca")): carro(x, z, ry, m_); sol((x, .6, z), (4.3, 1.3, 1.75), ry)
# relogio da avenida: torre fina de art deco
for w, y0, y1, m_ in ((2.0, 0, .5, "granilite"), (1.5, .5, 1.6, "ocre"), (1.15, 1.6, 6.8, "ocre"), (1.45, 6.8, 7.1, "creme"), (1.35, 7.1, 8.9, "ocre"), (1.6, 8.9, 9.15, "creme"), (1.0, 9.15, 9.7, "ocre"), (.55, 9.7, 10.5, "creme")): cx(m_, (0, (y0 + y1) / 2, 52), (w, y1 - y0, w), .04, seg=2, div=PASSO)
for g in (0, 90, 180, 270): q = loc(0, 52, g); relogio(*q(0, 8.0, .69), .56, g, (12, 0), True); [por("creme", caixa(.09, 4.8, .05, .01), q(d, 4.2, .59), (0, g, 0)) for d in (-.3, 0, .3)]
sol((0, 4, 52), (1.6, 8, 1.6))

# ---------------------------------------------------------------- palacio apagado, atras da grade (oeste)
muro((-62, 18), (-62, -30), 0, 13, .5, [(u, u + 2.2, y, y + 3.0) for u in np.arange(2, 46, 4.4) for y in (1.6, 7.0)], [(1.2, "granilite"), (None, "desc_branco")], (), colide=False); [cx("preto", (-62.3, y + 1.5, 18 - u - 1.1), (.05, 3.0, 2.2), 0) for u in np.arange(2, 46, 4.4) for y in (1.6, 7.0)]
cx("creme", (-61.6, 13.1, -6), (1.0, .5, 48.6), .05, div=2.); cx("creme", (-61.4, 14.6, -6), (.8, 2.8, 14), .1, div=1.5); [gira("creme", [(.6, 0), (.6, .3), (.45, .5), (.42, 11.6), (.6, 12.2), (.6, 12.6)], (-59.6, 0, z), 18) for z in (-13, -8.4, -3.6, 1.0)]; por("grama", caixa(14, .1, 60, 0), (-54, .02, -6), divide=2.6)
# o corpo do palacio: sem isto a fachada era uma parede em pe sozinha
por("desc_branco", caixa(11.5, 13, 48.4, 0), (-68.3, 6.5, -6), divide=2.6); por("concreto", caixa(12.4, .3, 49.2, .02), (-68.0, 13.35, -6), divide=2.6); por("creme", caixa(4.5, 2.6, 14, .05), (-64.0, 14.6, -6), divide=2.); [cx("creme", (-68.3, 12.6, z), (12.2, .5, .5), .04, div=2.) for z in (18.2, -30.2)]
for z, l in ((18.24, 1), (-30.24, -1)): [(por("preto", caixa(1.5, 2.6, .04, 0), (x, y, z)), por("creme", caixa(1.9, .16, .22, .02), (x, y - 1.4, z + l * .06)), por("creme", caixa(1.8, .14, .16, .02), (x, y + 1.38, z + l * .04))) for x in (-64.6, -68.2, -71.8) for y in (3.1, 8.5)]
[arvore(-55, z, 7.5, 360 + i, 3.0, 420) for i, z in enumerate((14, -20, -28))]; sol((-46.4, 2, -2), (.4, 5, 22)); sol((-42, 2, -24), (.4, 5, 26), 27)
def gradil(a, b):
    a, b = np.array(a, float), np.array(b, float); L = math.dist(a, b); d = (b - a) / L; ry = math.degrees(math.atan2(-d[1], d[0]))
    for h_ in (.35, 2.3): tubo("ferro", [(a[0], h_, a[1]), (b[0], h_, b[1])], .03, 6)
    for u in np.arange(.08, L, .16): p = a + d * u; por("ferro", caixa(.022, 2.5, .022, 0), (p[0], 1.35, p[1]), (0, ry, 0))
    for u in np.arange(0, L + .1, 4.0): p = a + d * u; por("granilite", caixa(.5, 2.7, .5, .03), (p[0], 1.35, p[1]), (0, ry, 0)); gira("ferro", [(.2, 0), (.05, .1), (.12, .2), (.12, .34), (0, .45)], (p[0], 2.7, p[1]), 10)
    por("granilite", caixa(L, .34, .3, .02), ((a[0] + b[0]) / 2, .17, (a[1] + b[1]) / 2), (0, ry, 0), divide=PASSO * 2)
gradil((-46, 8), (-46, -13)); gradil((-46, -13), (-35, -34.5)); fachadao((-35, -34.5), (-20.4, -41.9), 2, "ocre", 12, lojas=False)
por("lata_branca", caixa(1.7, .6, .05, .02), (-45.9, 1.6, -2), (0, 90, 0)); por("preto", texto("VISITAS SUSPENSAS", "bebas", .2, .004, 0), (-45.86, 1.55, -2), (0, 90, 0))

# ---------------------------------------------------------------- Secretaria Extraordinaria do Frio: art deco de canto redondo
SZ = -42.0; GYY = 7.6
JS = [(x - 1.0, x + 1.0, y, y + 2.2) for y in (1.0, 4.6, 8.5) for x in (-17, -13.4, -9.8, 9.8, 13.4, 17)]; JS += [(-7.2, -4.6, GYY, GYY + 2.5), (-3.0, -.6, GYY + .9, GYY + 2.6), (.8, 3.2, GYY + .9, GYY + 2.6), (4.6, 6.6, 8.5, 10.7), (-6.4, -4.4, 4.4, 6.6), (4.4, 6.4, 4.4, 6.6), (-2.2, 2.2, 0, 3.6)]
for y0_, y1_ in ((0, 3.9), (3.9, 7.4), (7.4, 13.2)): muro((-20, SZ), (20, SZ), y0_, y1_, .5, [(a + 20, b + 20, c, d) for a, b, c, d in JS if y0_ <= c < y1_], [(1.0, "granilite"), (None, "desc_branco")] if not y0_ else [(None, "desc_branco")], (), reveste="creme")
for i, (a, b, c, d) in enumerate(JS):
    if c >= GYY - .1 and -7.3 < a < 3.3: continue
    lit = i in (1, 7, 14); por("luz_janela" if lit else "preto", quadro(b - a, d - c), ((a + b) / 2, (c + d) / 2, SZ - .16)); [cx("ferro", (a + (b - a) * t, (c + d) / 2, SZ - .1), (.05, d - c, .05), 0) for t in (.33, .66)]
por("lata_verde", grade(caixa(4.3, 3.5, .08, .01), .9), (0, 1.76, SZ - .1)); por("latao", caixa(.05, 3.4, .03, .004), (0, 1.75, SZ - .04)); [por("latao", caixa(.04, .9, .06, .01), (d, 1.4, SZ - .02)) for d in (-.2, .2)]
for x in (-20, 20):   # quina redonda
    s_ = 1 if x > 0 else -1; por("desc_branco", grade(torno([(1.7, 0), (1.7, 14.4), (1.4, 14.7), (0, 14.7)], 28), 1.1), (x, 0, SZ - 1.0)); cil((x, 7, SZ - 1.0), 1.7, 14); [por("creme", torno([(1.72, y), (1.86, y + .08), (1.86, y + .22), (1.72, y + .3)], 28), (x, 0, SZ - 1.0)) for y in (3.9, 7.6, 11.3)]
for y in (3.9, 7.55 - .3, 11.4): cx("creme", (0, y + .12, SZ + .3), (38, .22, .3), .04, div=PASSO * 2, seg=2)
cx("creme", (0, 13.3, SZ), (40, .5, 1.1), .1, seg=2, div=PASSO * 2); cx("desc_branco", (0, 14.8, SZ - .3), (11, 2.8, .7), .1, seg=2, div=PASSO * 2); [cx("creme", (x, 9.2, SZ + .34), (.5, 9.2, .3), .06, seg=2, div=PASSO * 2) for x in (-7.7, 7.7)]
por("preto", texto("SECRETARIA EXTRAORDINÁRIA", "bebas", .86, .05, .006), (0, 15.1, SZ + .1)); por("preto", texto("DO FRIO", "bebas", .86, .05, .006), (0, 14.1, SZ + .1)); por("concreto", caixa(40, .2, 11, 0), (0, 12.9, SZ - 5.6), divide=2.4)
por("luz_neon_b", torno([(.42, 0), (.46, .04), (.42, .08), (.38, .04), (.42, 0)], 24), (0, 11.0, SZ + .4), (90, 0, 0)); [por("luz_neon_b", caixa(.05, .8, .05, .01), (0, 11.0, SZ + .44), (0, 0, g)) for g in (0, 60, 120)]
SENT = (13.6, 13.7, SZ - .9)   # onde fuma o atirador do telhado
cx("desc_branco", (0, 13.9, SZ + .2), (40, .8, .25), .03, div=PASSO * 2) if False else None; sol((0, 12.9, SZ - 5.6), (40, .2, 11))
# andaime de cano com pranchao, subindo ate a janela do gabinete. A = faixa colada na parede
def lance_x(x0, y0, x1, y1, z0, z1):
    n_ = max(6, round((y1 - y0) / .2)); dx, dy = (x1 - x0) / n_, (y1 - y0) / n_
    for i in range(n_): cx("tabua_crua", (x0 + dx * (i + .5), y0 + dy * (i + 1) - .03, (z0 + z1) / 2), (abs(dx) + .02, .05, z1 - z0), .006, div=PASSO)
    for z in (z0 + .03, z1 - .03): tubo("lata_a", [(x0, y0 - .1, z), (x1, y1 - .1, z)], .035, 7)
    RAMPAS_X.append([z0, z1, x0, y0, x1, y1])
def pranchao(x0, x1, z0, z1, y):
    n_ = max(2, round((z1 - z0) / .3)); [cx("tabua_crua", ((x0 + x1) / 2, y - .025, z0 + (i + .5) * (z1 - z0) / n_), (x1 - x0, .05, (z1 - z0) / n_ - .015), .006, (0, rp.normal(0, .4), 0), div=PASSO) for i in range(n_)]; sol(((x0 + x1) / 2, y - .05, (z0 + z1) / 2), (x1 - x0, .1, z1 - z0))
za, zb, zc = SZ + .55, SZ + 2.15, SZ + 3.75
lance_x(-18.2, 0, -12.6, 2.6, za, zb); pranchao(-12.7, -10.6, za, zc, 2.6); lance_x(-12.6, 2.6, -18.2, 5.2, zb, zc); pranchao(-20.2, -18.1, za, zc, 5.2); lance_x(-18.2, 5.2, -13.0, 7.6, za, zb); pranchao(-13.1, -4.2, za, zb, 7.6)
for x in (-20.2, -18.15, -15.4, -12.65, -10.6, -7.4, -4.2):
    for z in (za - .02, zb if x > -10 else zc): tubo("lata_a", [(x, 0, z), (x, 8.8, z)], .032, 7)
    for y in (2.35, 4.95, 7.35, 8.7): tubo("lata_a", [(x, y, za - .1), (x, y, (zb if x > -10 else zc) + .1)], .026, 6)
for y, z, a, b in ((3.6, zc, -12.7, -10.6), (6.2, zc, -20.2, -12.7), (6.2, zc, -20.2, -18.1), (8.55, zb, -13.0, -4.2), (8.1, zb, -13.0, -4.2)): tubo("lata_a", [(a, y, z), (b, y, z)], .026, 6)
tubo("lata_a", [(-12.6, 3.5, zc), (-18.2, 6.1, zc)], .026, 6); tubo("lata_a", [(-20.2, 0, zc), (-15.4, 5, zc)], .022, 6); tubo("lata_a", [(-10.6, 0, zc), (-15.4, 5, zc)], .022, 6)
for p_, t_ in (((-15.4, 6.2, zc + .02), (5.6, 1.1, .08)), ((-8.6, 8.2, zb + .03), (8.8, 1.2, .08)), ((-20.25, 6.2, (za + zc) / 2), (.08, 1.6, 3.2)), ((-10.55, 3.2, (za + zc) / 2), (.08, 1.2, 3.2)), ((-11.6, 3.2, zc + .02), (2.0, 1.2, .08)), ((-19.2, 5.9, zc + .02), (2.0, 1.4, .08)), ((-4.15, 8.4, (za + zb) / 2), (.08, 1.6, 1.6))): sol(p_, t_)
V = []; n = 22   # tela verde de obra, rasgada
por("plastico", dois_lados(np.array([(-20.2 + 7.4 * i / n, y + .05 * math.sin(i * 1.3 + y), zc + .06 + .07 * math.sin(i * .9 + y * 2)) for i in range(n + 1) for y in (3.0, 4.2, 5.3)]), [[3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j] for i in range(n) for j in range(2) if (i * 7 + j) % 6]))
# gabinete, terceiro andar
g0, g1, gz0, gz1 = -8.0, 4.4, SZ - 8.2, SZ - .25
laje(g0, g1, gz0, gz1, GYY - .16, "taco_g"); por("carpete_v", grade(caixa(6.4, .02, 4.6, .005), PASSO), (-1.8, GYY + .01, SZ - 4.4)); PV = [(GYY + .12, "madeira_escura"), (GYY + 1.1, "madeira"), (None, "tinta_porta_v")]
muro((g0, SZ - .02), (g1, SZ - .02), GYY, GYY + 3.4, .46, [(a - g0, b - g0, c, d) for a, b, c, d in JS if c >= GYY - .1 and -7.3 < a < 3.3], (), PV, reveste="creme", colide=False); parx(g0, g1, gz0, GYY, GYY + 3.4, .2, [(1.6, 2.8, GYY, GYY + 2.3)], PV, ()); parz(g0, gz0, gz1, GYY, GYY + 3.4, .2, (), PV, ()); parz(g1, gz0, gz1, GYY, GYY + 3.4, .2, (), (), PV)
por("teto", grade(caixa(g1 - g0, .1, gz1 - gz0, 0), PASSO), ((g0 + g1) / 2, GYY + 3.45, (gz0 + gz1) / 2)); por("madeira", caixa(1.16, 2.26, .06, .01), (2.2, GYY + 1.14, gz0 + .06)); sol((2.2, GYY + 1.2, gz0), (1.4, 2.4, .2))
def alto(f, *a, **k): acima(GYY, f, *a, **k)
def mesona():
    cx("madeira_escura", (-1.8, .74, SZ - 6.0), (2.6, .07, 1.2), .02, seg=2); [cx("madeira", (-1.8 + d, .36, SZ - 6.0), (.6, .7, 1.05), .015, div=PASSO) for d in (-.95, .95)]; cx("madeira", (-1.8, .42, SZ - 5.55), (1.4, .56, .04), .008); sol((-1.8, .4, SZ - 6.0), (2.6, .8, 1.2))
    [cx("latao", (-1.8 - .95, y, SZ - 6.55), (.14, .02, .03), .005) for y in (.2, .42, .62)]; abajur(-2.7, .775, SZ - 6.1, True, "couro_verde", .9)
    gira("cobre", [(0, 0), (.16, 0), (.18, .05), (.17, .07), (.15, .03), (0, .03)], (-1.0, .775, SZ - 5.9), 20); [por("vermelho" if i % 3 else "latao", esfera(.022, 7, 5, .8), (-1.0 + .08 * math.cos(i * 2.4) * (i / 14) ** .5, .82 + .012 * (i % 3), SZ - 5.9 + .08 * math.sin(i * 2.4) * (i / 14) ** .5)) for i in range(16)]
    cx("papel", (-1.8, .782, SZ - 5.9), (.3, .008, .21), 0, (0, 8, 0)); cx("couro", (-1.8, .78, SZ - 5.9), (.6, .006, .42), 0)
def trono():
    por("couro", caixa(.72, .16, .7, .06, 3), (-1.8, .5, SZ - 7.0)); por("couro", caixa(.74, 1.0, .16, .07, 3), (-1.8, 1.05, SZ - 7.36), (-8, 0, 0)); [por("couro", caixa(.12, .1, .6, .04, 3), (-1.8 + d, .78, SZ - 7.0)) for d in (-.4, .4)]; gira("ferro", [(.3, 0), (.3, .05), (.05, .08), (.05, .42)], (-1.8, 0, SZ - 7.0), 12); sol((-1.8, .6, SZ - 7.1), (.8, 1.2, .8))
alto(mesona); alto(trono); alto(poltrona_h, -3.0, SZ - 4.3, 150, "couro"); alto(poltrona_h, -.5, SZ - 4.2, 205, "couro"); alto(sofa_h, -6.9, SZ - 4.6, 90, "couro", 2.1); alto(estante, 3.95, SZ - 4.0, 270, 2.6, 2.4); alto(estante, -5.6, gz0 + .35, 0, 2.6, 2.4); alto(arquivo, 3.8, SZ - 6.6, 270, "lata_cinza", 1); alto(mesinha, -5.8, SZ - 4.6, .4, .42)
cx("latao", (-1.8, GYY + 2.2, gz0 + .13), (1.5, 1.9, .06), .02, seg=2); fig("quadro", (-1.8, GYY + 2.2, gz0 + .17), 1.32, 1.72); por("latao", caixa(.7, .1, .02, .003), (-1.8, GYY + 1.18, gz0 + .13))
[(tubo("latao", [(x, GYY, gz0 + .7), (x, GYY + 2.5, gz0 + .7)], .02, 7), por(m_, dois_lados(np.array([(x + d * .09 + .02 * math.sin(y * 3 + d), GYY + y, gz0 + .7 + .05 * math.sin(d * 2.2 + y)) for d in range(-2, 4) for y in (1.0, 1.7, 2.4)]), [[3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j] for i in range(5) for j in range(2)]))) for x, m_ in ((-3.6, "verde"), (.1, "lona_v"))]
gira("latao", [(.02, .0), (.2, .06), (.3, .2), (.26, .3), (.04, .34)], (-1.8, GYY + 2.75, SZ - 4.2), 20); tubo("latao", [(-1.8, GYY + 3.4, SZ - 4.2), (-1.8, GYY + 3.05, SZ - 4.2)], .012, 6); por("luz_globo", esfera(.13, 12, 8), (-1.8, GYY + 2.78, SZ - 4.2))

# ---------------------------------------------------------------- Edificio Alencastro: x 45..59, z -9..15
AX0, AX1, AZ0, AZ1, AH = 45.0, 59.0, -9.0, 15.0, 3.4
JA = [(z, z + 1.7, k * AH + .9, k * AH + 2.5) for k in (1, 2) for z in (-7.6, -4.4, -1.6, 1.4, 4.2, 6.6)] + [(z, z + 1.7, .9, 2.5) for z in (-7.6, -4.4, 6.6)] + [(2.6, 5.4, 0, 2.7)] + [(11.4, 13.0, k * AH + 1.0, k * AH + 2.4) for k in (0, 1, 2)]
DV0 = [(.14, "madeira_escura"), (1.3, "parede_verde"), (None, "parede")]; DT0 = [(.14, "madeira_escura"), (1.3, "azulejo_a"), (None, "desc_branco")]; DR0 = [(.14, "madeira_escura"), (None, "papel1")]
for k in range(3): muro((AX0, AZ0), (AX0, AZ1), k * AH, (k + 1) * AH, .3, [(a - AZ0, b - AZ0, c, d) for a, b, c, d in JA if k * AH <= c < (k + 1) * AH], [(.9, "granilite"), (None, "ocre")] if not k else [(None, "ocre")], [(k * AH + .14, "madeira_escura"), (None, "parede")], reveste="creme")
parz(AX1, AZ0, AZ1, 0, 3 * AH, .3, (), [(None, "ocre")], [(.14, "madeira_escura"), (None, "parede")]); parx(AX0, AX1, AZ0, 0, 3 * AH, .3, (), [(.14, "madeira_escura"), (None, "parede")], [(None, "ocre")]); parx(AX0, AX1, AZ1, 0, 3 * AH + 3.2, .3, (), [(None, "ocre")], [(1.3, "parede_verde"), (None, "parede")]) if True else None
for a, b, c, d in JA:   # caixilho
    if c < .1: continue
    zc_ = (a + b) / 2; [cx("ferro", (AX0 + .05, c + (d - c) * t, zc_), (.05, .05, b - a), 0) for t in (.02, .6, .98)]; [cx("ferro", (AX0 + .05, (c + d) / 2, a + (b - a) * t), (.05, d - c, .05), 0) for t in (.02, .5, .98)]; cx("creme", (AX0 - .24, c - .04, zc_), (.24, .08, b - a + .3), .02); sol((AX0, (c + d) / 2, zc_), (.1, d - c, b - a))
cx("creme", (AX0 - .3, 3 * AH + .95, 3), (.6, .3, 24.4), .06, seg=2, div=PASSO); por("preto", texto("EDIFÍCIO ALENCASTRO", "bebas", .62, .04, .005), (AX0 - .2, 3.0, 4.0), (0, 270, 0)); cx("concreto", (AX0 - .9, 2.86, 4.0), (1.8, .12, 3.6), .04, seg=2, div=PASSO)
# caixa da escada x 53..59, z 9..15. lajes com o buraco dela
EX, EZ = 53.0, 9.0
for k in range(1, 4):
    y = k * AH; m_ = "taco_g" if k < 3 else "concreto"; laje(AX0, AX1, AZ0, EZ, y - .16, m_); laje(AX0, EX, EZ, AZ1, y - .16, m_)
for k in range(3):
    y = k * AH; lance(53.15, 55.7, EZ + .1, y, EZ + 3.7, y + AH / 2, "granilite", corrimao=(0, 1)); laje(53.0, 59.0, EZ + 3.7, AZ1, y + AH / 2 - .16, "granilite"); lance(56.3, 58.85, EZ + 3.7, y + AH / 2, EZ + .1, y + AH, "granilite", corrimao=(1, 0)); sol((55.9, y + AH / 2 + .3, EZ + 1.9), (.12, AH - .4, 3.6)) if False else None
    sol((55.75, y + AH * .25 + .8, EZ + 1.9), (.06, 1.7, 3.5)); sol((56.25, y + AH * .75 + .8, EZ + 1.9), (.06, 1.7, 3.5)); cx("latao", (57.6, y + AH / 2 + 1.6, AZ1 - .18), (.4, .4, .02), .004); por("preto", texto(f"{k + 1}º", "bebas", .24, .004, 0), (57.6, y + AH / 2 + 1.52, AZ1 - .195), (0, 180, 0)); por("luz_globo", esfera(.12, 12, 8), (56.0, y + AH / 2 + 2.7, AZ1 - .3))
parz(EX, EZ, AZ1, 0, 3 * AH + 3.0, .16, (), [(1.3, "parede_verde"), (None, "parede")], [(1.3, "parede_verde"), (None, "parede")]); parz(AX1 - .0, EZ, AZ1, 3 * AH, 3 * AH + 3.0, .3, (), [(None, "ocre")], [(None, "parede")])
parx(EX, AX1, EZ, 3 * AH, 3 * AH + 3.0, .2, [(56.6, 58.2, 3 * AH, 3 * AH + 2.3)], [(None, "parede")], [(None, "ocre")]); laje(EX - .2, AX1 + .2, EZ - .2, AZ1 + .2, 3 * AH + 3.0, "concreto"); sol((54.4, 3 * AH + .6, EZ + .1), (2.9, 1.2, .1))
for k in range(1, 4):   # forro de reboco por baixo de cada laje
    for x0, x1, z0, z1 in ((AX0 + .15, AX1 - .15, AZ0 + .15, EZ), (AX0 + .15, EX - .08, EZ, AZ1 - .15)): por("teto", grade(caixa(x1 - x0, .03, z1 - z0, 0), PASSO), ((x0 + x1) / 2, k * AH - .18, (z0 + z1) / 2))
# corredor x 52.6..55 em todos os andares; escritorios a oeste, porta falsa a leste
KX0, KX1 = 52.5, 55.2
def folha_f(x, z, y, ry, t=None): q = loc(x, z, ry, y); por("tinta_porta", caixa(.94, 2.1, .05, .008), q(0, 1.06, 0), (0, ry, 0)); por("latao", esfera(.035, 9, 6), q(.38, 1.0, .05)); (por("latao", caixa(.5, .2, .012, .002), q(0, 1.62, .035), (0, ry, 0)), por("preto", texto(t, "bebas", .075, .003, 0), q(0, 1.59, .045), (0, ry, 0))) if t else None
VC = {1: [(-3.6, -2.3), (4.0, 5.3)], 2: [(1.0, 2.8)]}
for k in (1, 2):
    y = k * AH; DV, DT, DR = [[(h_ + y if h_ else None, m_) for h_, m_ in q_] for q_ in (DV0, DT0, DR0)]; vv = [(a, b, y, y + 2.2) for a, b in VC[k]]; parz(KX0, AZ0, EZ, y, y + AH - .3, .16, vv, DV if k == 1 else DV, DT if k == 1 else DR, reveste="madeira"); parz(KX1, AZ0, 6.6, y, y + AH - .3, .16, (), [(None, "parede")], DV); parx(KX1, AX1, 6.6, y, y + AH - .3, .16, (), DV, ()); cx("parede", (52.75, y + AH / 2 - .15, EZ), (.6, AH - .3, .2), 0); sol((52.75, y + AH / 2, EZ), (.6, AH, .2)); [batente("z", KX0, a, b, y + 2.2, .16, "madeira_escura", y) for a, b in VC[k]]
    for z, t in ((-6.4, "Contador"), (-2.0, "Dentaduras"), (2.4, "Dr. Osmar"), (5.4, "Vago")): folha_f(KX1 - .1, z, y, 270, t)
    [(gira("branco", [(0, .0), (.16, .02), (.2, .08), (.16, .12), (0, .12)][::-1], ((KX0 + KX1) / 2, y + AH - .44, z), 16), por("luz_globo", esfera(.09, 10, 6), ((KX0 + KX1) / 2, y + AH - .44, z))) for z in (-5.4, 1.2, 7.0)]
    papeis(KX0 + .3, KX1 - .3, -8, 8, y + .005, 9)
DR, DT = [[(h_ + AH if h_ else None, m_) for h_, m_ in q_] for q_ in (DR0, DT0)]; parx(AX0, KX0, .1, AH, 2 * AH - .3, .16, [], DR, DT); parx(KX0, EX, EZ, AH, 2 * AH - .3, .1, (), [(None, "parede")], [(None, "parede")]) if False else None
# terreo: saguao com portaria e elevador morto
parz(KX1, AZ0, 6.6, 0, AH - .3, .16, (), [(None, "parede")], [(1.3, "granilite"), (None, "parede")]); parx(KX1, AX1, 6.6, 0, AH - .3, .16, (), [(1.3, "granilite"), (None, "parede")], ()); parx(AX0, KX1, -2.6, 0, AH - .3, .16, (), [(1.3, "granilite"), (None, "parede")], [(None, "parede")]); por("granilite", grade(caixa(EX + 6 - AX0, .04, 17.4, 0), PASSO), ((AX0 + AX1) / 2, .0, 6.2))
cx("madeira", (49.6, .52, -.9), (3.2, 1.04, .6), .03, seg=2, div=PASSO); cx("granilite", (49.6, 1.07, -.9), (3.4, .06, .75), .02, seg=2); sol((49.6, .55, -.9), (3.3, 1.1, .7)); acima(1.1, abajur, 48.4, 0, -.9, True, "couro_verde", .8); cx("lata_verde", (49.6, 1.7, -2.44), (2.4, 1.3, .06), .01); [cx("creme", (48.6 + (i % 5) * .5, 1.3 + (i // 5) * .26, -2.4), (.42, .16, .012), .002) for i in range(20)]
acima(0, cad, 49.4, -1.7, 10, 0); por("lata_cinza", caixa(.04, 2.2, 1.3, .006), (KX1 - .1, 1.1, 5.2)); cx("lata_cinza", (KX1 - .12, 1.1, 5.2), (.03, 2.16, .02), 0); [cx("latao", (KX1 - .12, 1.12, 5.2 + d), (.06, 2.3, .1), .01) for d in (-.72, .72)]; cx("latao", (KX1 - .12, 2.28, 5.2), (.06, .12, 1.54), .01); cx("papel", (KX1 - .15, 1.45, 5.0), (.008, .3, .44), 0, (0, 0, 0)); por("preto", texto("EM MANUTENÇÃO", "bebas", .075, .003, 0), (KX1 - .16, 1.48, 5.0), (0, 270, 0)); por("preto", texto("desde 1991", "yellowtail", .08, .003, 0), (KX1 - .16, 1.36, 5.0), (0, 270, 0)); acima(0, sofa_h, 45.75, -.8 + .0, 90, "couro_verde", 1.7)
# dentista (1o andar, sul)
def dentista():
    q = loc(48.8, -4.2, 200); por("chapa", caixa(.5, .1, .9, .04, 2), q(0, .62, 0), (0, 200, 0)); por("couro_verde", caixa(.56, .14, .7, .06, 3), q(0, .7, .1), (0, 200, 0)); por("couro_verde", caixa(.54, .95, .14, .06, 3), q(0, 1.1, -.5), (-32, 200, 0)); por("couro_verde", caixa(.4, .12, .7, .05, 3), q(0, .5, .75), (28, 200, 0)); gira("lata_branca", [(.36, 0), (.36, .08), (.12, .14), (.1, .6)], (48.8, 0, -4.2), 16); sol((48.8, .6, -4.2), (.8, 1.2, 1.5), 200)
    tubo("lata_branca", [(49.6, 0, -4.9), (49.6, 1.9, -4.9), (49.3, 2.2, -4.6), (48.9, 2.0, -4.2)], .025, 7, suaviza=4); gira("lata_branca", [(0, .06), (.2, 0), (.22, 0), (.18, .1), (0, .12)], (48.9, 1.88, -4.2), 16); por("luz_fria", esfera(.1, 10, 6, .4), (48.9, 1.9, -4.2)); [cx("lata_branca", (x, 1.0, -8.7), (1.1, 2.0, .4), .01, div=PASSO) for x in (47.0, 48.2)]; [cx("inox", (47 + .1 * i, 1.0, -8.44), (.05, .012, .012), .003) for i in range(3)]; sol((47.6, 1, -8.7), (2.3, 2, .4))
    por("branco", placa(suave([(-.5, .5), (-.55, 0), (-.3, -.7), (-.12, -.1), (.12, -.1), (.3, -.7), (.55, 0), (.5, .5), (.2, .42), (0, .5), (-.2, .42)], 3, True), .1, ch=.03), (52.36, 1.8, -6.4), (0, 270, 0)); mesa_esc(46.6, -1.2, 180); papeis(46, 52, -8, -.6, .006, 6); [cadeira_m(51.8, z, 270) for z in (-1.2, -.6)] if False else [cad(51.9, z, 270, 0) for z in (-1.5, -.7)]
acima(AH, dentista)
# cartomante (1o andar, norte)
def cartomante():
    gira("lona_v", [(.74, .02), (.7, .3), (.66, .7), (.62, .74), (0, .74)], (48.6, 0, 4.4), 26); cil((48.6, .4, 4.4), .7, .8); gira("latao", [(.1, .75), (.06, .8), (.09, .84)], (48.6, 0, 4.4), 14); por("vidro", esfera(.13, 16, 10), (48.6, .96, 4.4)); [cx("papel", (48.6 + .3 * math.cos(a), .75, 4.4 + .3 * math.sin(a)), (.07, .003, .11), 0, (0, a * 50, 0)) for a in np.arange(.4, 4, .5)]; cad(48.6, 5.6, 180, 0); cad(48.7, 3.2, 8, 0); cad(47.3, 4.6, 80, 0, True)
    for x, m_ in ((46.0, "carpete_v"), (51.6, "lona_v")): por(m_, dois_lados(np.array([(x + .06 * math.sin(i * 1.4), y, 1.0 + i * .22) for i in range(8) for y in (.05, 1.4, 2.9)]), [[3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j] for i in range(7) for j in range(2)]))
    por("latao", texto("Madame Zuleica", "shrikhand", .34, .02, .003), (48.8, 2.35, .24)); por("latao", texto("vê tudo menos fiado", "yellowtail", .24, .01, .002), (48.8, 2.0, .24)); estante(46.2, 8.2, 180, 1.6, 1.8); tapete_r = gira("carpete_m", [(1.72, 0), (1.7, .012), (0, .012)], (48.6, 0, 4.4), 36); sofa_h(51.5, 7.4, 230, "couro", 1.8)
_empresta("est_dentro", ("estante",)); acima(AH, cartomante)
# segundo andar: escritorio inteiro, os segurancas fizeram de copa
def copa():
    for x, z, ry in ((48.2, -6.4, 0), (48.2, -2.6, 180), (49.0, 5.6, 90)): mesa_esc(x, z, ry); cad(x + .1, z + (1.0 if ry == 0 else -1.0 if ry == 180 else 0), ry + 180, 0)
    tv(46.0, .9, 1.6, 90); cx("madeira", (46.0, .45, 1.6), (.6, .9, .9), .02, div=PASSO); sol((46, .6, 1.6), (.6, 1.2, .9)); [arquivo(52.1, z, 270, ("lata_verde", "lata_cinza", "lata_verde")[i], (-1, 1, -1)[i]) for i, z in enumerate((-8.2, -7.6, -7.0))]; estante(50.0, -8.75, 0, 2.2); estante(50.4, 8.75, 180, 2.6)
    engradado(51.6, 0, 6.9, "vermelho", 10); engradado(51.6, .3, 6.9, "vermelho", 24); sol((51.6, .4, 6.9), (.6, .8, .5)); papeis(46, 52, -8, 8, .006, 16); por("vermelho", texto("Juninho", "yellowtail", .4, .01, 0), (45.17, 2.5, -2.6), (0, 90, 0)) if False else None
    cx("tabua_branca", (52.38, 1.7, -4.2), (.03, 1.1, 2.0), .008); por("preto", texto("ESCALA: 4 PORTÃO", "bebas", .16, .003, 0), (52.355, 1.95, -4.2), (0, 270, 0)); por("preto", texto("2 TELHADO  10 BICHO", "bebas", .16, .003, 0), (52.355, 1.7, -4.2), (0, 270, 0)); por("vermelho", texto("PROIBIDO DORMIR", "bebas", .16, .003, 0), (52.355, 1.42, -4.2), (0, 270, 0))
acima(2 * AH, copa)
# terraco
TY = 3 * AH
for a, b, l in (((AX0, AZ0), (AX0, AZ1), 0), ((AX0, AZ0), (AX1, AZ0), 1), ((AX1, AZ0), (AX1, EZ), 2)):
    x, z = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; t = (.3, 1.0, b[1] - a[1]) if l != 1 else (b[0] - a[0], 1.0, .3); por("ocre", grade(caixa(*t, .01), PASSO), (x, TY + .5, z)); por("concreto", grade(caixa(t[0] + .14, .08, t[2] + .14, .02), PASSO), (x, TY + 1.03, z)); sol((x, TY + .535, z), (t[0], 1.07, t[2]))  # até a tampa de concreto, sem bloquear a luneta
sol((EX - .1, TY + 1.5, 12), (.2, 3, 6)); sol((49, TY + .75, AZ1), (8, 1.6, .3))
DGX, DGZ = 56.4, -5.8   # casa da caixa-d'agua
for c, t in (((0, 1.35, -2.0), (4.0, 2.7, .16)), ((1.95, 1.35, 0), (.16, 2.7, 4.0)), ((-1.95, 1.35, -1.2), (.16, 2.7, 1.6)), ((-1.95, 1.35, 1.6), (.16, 2.7, .8)), ((0, 1.35, 2.0), (4.0, 2.7, .16)), ((-1.95, 2.45, .4), (.16, .5, 1.7))): por("desc_branco", grade(caixa(*t, .01), PASSO), (DGX + c[0], TY + c[1], DGZ + c[2])); sol((DGX + c[0], TY + c[1], DGZ + c[2]), t)
por("concreto", grade(caixa(4.3, .14, 4.3, .02), PASSO), (DGX, TY + 2.77, DGZ)); gira("azul", [(0, .5), (.95, .5), (1.1, 1.5), (1.14, 1.54), (1.14, 1.6), (1.04, 1.58), (.93, 1.44)], (DGX + .5, TY, DGZ - .3), 30); gira("espelho_dagua", [(1.0, 1.4), (0, 1.4)][::-1][::-1], (DGX + .5, TY, DGZ - .3), 26); [cx("tijolo", (DGX + .5 + d, TY + .25, DGZ - .3), (.3, .5, 1.7), .02) for d in (-.6, .6)]; cil((DGX + .5, TY + .8, DGZ - .3), 1.1, 1.6)
por("vermelho", esfera(.13, 12, 8), (DGX + .1, TY + 1.44, DGZ + .1)); tubo("latao", [(DGX + .1, TY + 1.46, DGZ + .1), (DGX + .6, TY + 1.6, DGZ + .5)], .01, 6); [tubo("lata_cinza", [(DGX - .3 + i * .3, TY + .1, DGZ + 1.0), (DGX - .3 + i * .3, TY + .1, DGZ + 1.9), (DGX - .3 + i * .3, TY + 2.4, DGZ + 1.9)], .03, 7, suaviza=0) for i in range(3)]
cx("lata_branca", (47.6, TY + .55, -7.6), (1.4, 1.0, 1.0), .04, seg=2, div=PASSO); sol((47.6, TY + .55, -7.6), (1.4, 1.1, 1.0)); [tubo("ferro", [(x, TY, 12.6), (x, TY + 3.2, 12.6)], .03, 7) for x in (47, 51)]; tubo("ferro", [(47, TY + 2.6, 12.6), (51, TY + 2.6, 12.6)], .006, 5); por("branco", dois_lados(np.array([(48 + i * .3, TY + y, 12.6 + .06 * math.sin(i * 1.7) * (2.6 - y)) for i in range(7) for y in (1.0, 1.8, 2.6)]), [[3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j] for i in range(6) for j in range(2)]))
for x, z in ((49, 5), (51, -1)): tubo("ferro", [(x, TY, z), (x, TY + 3.0, z)], .025, 6); [tubo("inox", [(x - .7 + .1 * j, TY + 2.2 + j * .18, z), (x + .7 - .1 * j, TY + 2.2 + j * .18, z)], .012, 5) for j in range(4)]

# ---------------------------------------------------------------- o quarto da Celine, nos fundos da alfaiataria: x 15..21.4, z 72..80
QX0, QX1, QZ0, QZ1 = 15.0, 21.6, 72.0, 80.0; QP = [(.14, "madeira_escura"), (None, "papel3")]
muro((QX0, QZ0 - .4), (QX0, 84), 0, 7.4, .3, [(2.7, 3.9, 0, 2.3), (5.4, 7.2, 1.0, 2.5), (9.4, 11.4, 0, 2.6), (1.4, 2.6, 4.2, 5.8), (5.4, 6.6, 4.2, 5.8), (9.0, 10.2, 4.2, 5.8)], [(.9, "granilite"), (None, "desc_azul")], QP, reveste="creme")
[cx("preto", (QX0 + .16, 5.0, QZ0 - .4 + u + .6), (.04, 1.6, 1.2), 0) for u in (1.4, 5.4, 9.0)]; cx("lata_verde", (QX0 + .1, 1.3, 82.0), (.06, 2.6, 2.0), .01, div=PASSO); cx("creme", (QX0 - .2, 7.3, 77.8), (.6, .34, 12.4), .05, seg=2, div=PASSO); por("branco", texto("Alfaiataria Rezende", "yellowtail", .7, .04, .005), (QX0 - .22, 3.1, 76.2), (0, 270, 0)); por("preto", quadro(.01, .01), (0, -5, 0))
parx(QX0, QX1, QZ0, 0, 3.0, .2, (), QP, ()); parx(QX0, QX1, QZ1, 0, 3.0, .2, (), (), QP); parz(QX1, QZ0, QZ1, 0, 3.0, .2, (), (), QP); por("taco_g", grade(caixa(QX1 - QX0, .06, QZ1 - QZ0, 0), PASSO), ((QX0 + QX1) / 2, -.005, 76)); por("teto", grade(caixa(QX1 - QX0, .1, QZ1 - QZ0, 0), PASSO), ((QX0 + QX1) / 2, 3.05, 76)); por("concreto", caixa(9, .2, 12.6, 0), (19.4, 7.2, 77.8), divide=2.)
[tubo("ferro", [(QX0 + .02, 1.0, z), (QX0 + .02, 2.5, z)], .012, 5) for z in np.arange(77.1, 78.7, .16)]; sol((QX0, 1.75, 77.9), (.1, 1.5, 1.8)); por("lencol", dois_lados(np.array([(QX0 + .26 + .04 * math.sin(i * 1.9), y, 76.8 + i * .13) for i in range(6) for y in (.8, 1.7, 2.6)]), [[3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j] for i in range(5) for j in range(2)]))
cama(20.6, 78.8 - .1, 180, 0, "colcha", True, 1.2); guarda_roupa(16.0, 79.6, 180, 0, 1.2, "madeira")
def maquina_c(x, z, ry):
    q = loc(x, z, ry); g = (0, ry, 0); por("madeira", caixa(1.1, .05, .5, .01, 2), q(0, .75, 0), g); [por("ferro", caixa(.04, .74, .42, .01), q(d, .37, 0), g) for d in (-.46, .46)]; por("ferro", caixa(.5, .02, .3, .01), q(0, .1, .02), (12, ry, 0)); por("ferro", torno([(.24, 0), (.27, .0), (.27, .03), (.24, .03), (.24, 0)], 24), q(.38, .42, .1), (0, ry, 90))
    por("preto", caixa(.4, .05, .17, .02, 2), q(0, .8, 0), g); por("preto", caixa(.09, .3, .12, .035, 3), q(.15, .95, 0), g); por("preto", caixa(.38, .09, .1, .035, 3), q(0, 1.07, 0), g); por("preto", caixa(.08, .2, .09, .03, 3), q(-.15, .97, 0), g); por("latao", texto("Rezende", "yellowtail", .07, .003, 0), q(0, 1.05, .055), g); por("inox", torno([(0, 0), (.075, 0), (.08, .02), (0, .03)], 18), q(.2, 1.04, 0), (0, ry, -90)); sol((x, .5, z), (1.1, 1.1, .5), ry)
maquina_c(19.0, 72.5, 0); cad(19.0, 73.3, 175, 0); por("lona_v", caixa(.5, .015, .3, .005), (18.75, .785, 72.6), (0, 12, 0)); abajur(18.3, .78, 72.35, True, "lencol", .7)
gira("madeira", [(0, .02), (.2, .02), (.2, 0), (.03, .05), (.025, .8), (.12, .86)], (17.0, 0, 72.8), 14); gira("lencol", [(.1, .84), (.17, .95), (.13, 1.12), (.19, 1.34), (.2, 1.46), (.08, 1.52), (.05, 1.58), (0, 1.6)], (17.0, 0, 72.8), 20); cil((17, .8, 72.8), .2, 1.6)
mesinha(19.4, 75.6, .38, .5); gira("branco", [(0, .52), (.06, .52), (.09, .56), (.09, .64), (.05, .68), (.02, .69), (0, .72)], (19.4, 0, 75.6), 18); gira("branco", [(0, .52), (.03, .52), (.04, .57), (.036, .57), (.02, .535)], (19.6, 0, 75.7), 12); poltrona_h(18.4, 75.2, 60, "couro_verde")
# parede do que ela sabe
WZ = 75.4; cx("papelao", (QX1 - .125, 1.6, WZ), (.03, 1.5, 2.9), .004); PR = [(-1.1, 2.05, .4, .3, "fig_marinha", 3), (-1.05, 1.5, .5, .36, "fig_mapa", -4), (-.4, 2.0, .3, .4, "papel", 2), (.45, 2.08, .32, .42, "papel", -3), (.95, 1.9, .5, .36, "fig_jornal", 4), (-.5, 1.22, .34, .26, "papel", -6), (.4, 1.24, .3, .4, "papel", 5), (1.05, 1.3, .42, .3, "fig_fri_nomes", -2)]
for u, y, w, h_, m_, g in PR: por(m_, quadro(w, h_), (QX1 - .15, y, WZ + u), (g, 270, 0)); por("vermelho", esfera(.012, 7, 5), (QX1 - .16, y + h_ / 2 - .03, WZ + u))
for a, b in ((0, 6), (1, 3), (2, 7), (4, 5), (6, 3)): tubo("vermelho", [(QX1 - .165, PR[a][1] + PR[a][3] / 2 - .03, WZ + PR[a][0]), (QX1 - .165, PR[b][1] + PR[b][3] / 2 - .03, WZ + PR[b][0])], .003, 4)
FOTO = [QX1 - .152, 1.66, WZ + .0]; por("branco", caixa(.01, .5, .4, .001), (QX1 - .148, 1.66, WZ)); por("vermelho", torno([(.15, 0), (.156, 0), (.156, .004), (.15, .004), (.15, 0)], 30), (QX1 - .162, 1.7, WZ), (0, 0, 90)); por("vermelho", texto("4471", "yellowtail", .12, .002, 0), (QX1 - .16, 1.445, WZ), (0, 270, 4))
RP = dict(rampas=RAMPAS, rampas_x=RAMPAS_X, postes=POSTES, coreto=CORETO, casinha=CASINHA, foto=FOTO, sentinela=SENT)
json.dump(RP, open(f"{SAI}/praca_mapa.json", "w"), default=float) if "confere" not in sys.argv else None
