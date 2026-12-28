# ---------------------------------------------------------------- Frigorifico Boi Sereno: planta em metros, x pra direita, z pra frente (patio)
# vestiario x-26..-12 z-11..0 | higiene x-11.7..-8 | embalagem x-7.7..11 | doca x11.5..26 (piso a 1,1) | desossa x-26..-6 z-28..-11 | trilho x-5.7..13 z-28..-11
# camara 1 x13..26 z-19..-11 | escritorio em cima, y 4 | maquinas x-26..-6 z-46..-28 | antecamara x-5.7..20.6 z-32..-28 | camara 3 x-5..20 z-50..-32.5 | escada x20.6..26 z-50..-28
r_f = np.random.default_rng(94)
def fig(nome, p, w, h, r=(0, 0, 0), g="fixo", borda=None):
    """igual ao fig comum, mas fatiado: a figura recebe luz no meio, e nao so nas quinas"""
    por("fig_" + nome, quadro(w, h), p, r, grupo=g, divide=.3)
    if borda:
        R = rot(*r); q = lambda x, y, z=0: tuple(np.array(p) + R @ np.array([x, y, z]))
        for x, y, a, b in [(0, h / 2 + .02, w + .08, .045), (0, -h / 2 - .02, w + .08, .045), (w / 2 + .02, 0, .045, h), (-w / 2 - .02, 0, .045, h)]: por(borda, caixa(a, b, .035, .006), q(x, y), r, grupo=g)
def parx(x0, x1, z, y0, y1, esp, vaos=(), frente=(), fundo=(), **k):
    """parede ao longo de x. frente = faixas do lado +z, fundo = do lado -z; vaos em x do mundo"""
    muro((x0, z), (x1, z), y0, y1, esp, [(a - x0, b - x0, c, d) for a, b, c, d in vaos], frente, fundo, **k)
def parz(x, z0, z1, y0, y1, esp, vaos=(), dir_=(), esq=(), **k):
    """parede ao longo de z. dir_ = lado +x, esq = lado -x; vaos em z do mundo"""
    muro((x, z1), (x, z0), y0, y1, esp, [(z1 - b, z1 - a, c, d) for a, b, c, d in vaos], dir_, esq, **k)
def rodx(x0, x1, z, lado, vaos=(), mat="concreto", y=0, h_=.2, p=.05):   # rodape abaulado, desses de lavar com mangueira
    us = sorted([(max(a, x0), min(b, x1)) for a, b, c, d in vaos if c <= y + .01]); u = x0
    for a, b in us + [(x1, x1)]:
        if a - u > .05: P = denso([(u, z), (a, z)] if lado > 0 else [(a, z), (u, z)], PASSO); por(mat, varre(P, [(p, y), (p * .9, y + .05), (p * .45, y + h_ * .6), (0, y + h_)]))
        u = b
def rodz(x, z0, z1, lado, vaos=(), mat="concreto", y=0, h_=.2, p=.05):
    us = sorted([(max(a, z0), min(b, z1)) for a, b, c, d in vaos if c <= y + .01]); u = z0
    for a, b in us + [(z1, z1)]:
        if a - u > .05: P = denso([(x, a), (x, u)] if lado > 0 else [(x, u), (x, a)], PASSO); por(mat, varre(P, [(p, y), (p * .9, y + .05), (p * .45, y + h_ * .6), (0, y + h_)]))
        u = b
def laje(x0, x1, z0, z1, y, mat, esp=.16, colide=True, div=None):
    por(mat, caixa(round(x1 - x0, 3), esp, round(z1 - z0, 3), 0), ((x0 + x1) / 2, y + esp / 2, (z0 + z1) / 2), divide=div or PASSO)
    if colide: sol(((x0 + x1) / 2, y + esp / 2, (z0 + z1) / 2), (x1 - x0, esp, z1 - z0))
def batente(eixo, c, a, b, y1, esp, mat="inox", y0=0):
    """marco de chapa em volta do vao; eixo x = parede ao longo de x"""
    for s_ in (-1, 1):
        for u in (a, b): por(mat, caixa(.09, y1 - y0 + .05, .03, .006), ((u, (y0 + y1) / 2 + .02, c + s_ * (esp / 2 + .012)) if eixo == "x" else (c + s_ * (esp / 2 + .012), (y0 + y1) / 2 + .02, u)), (0, 0 if eixo == "x" else 90, 0))
        por(mat, caixa(b - a + .09, .09, .03, .006), (((a + b) / 2, y1 + .04, c + s_ * (esp / 2 + .012)) if eixo == "x" else (c + s_ * (esp / 2 + .012), y1 + .04, (a + b) / 2)), (0, 0 if eixo == "x" else 90, 0))
AZ = lambda alt=2.4: [(.24, "concreto"), (alt, "azulejo_b"), (alt + .1, "azulejo_v"), (None, "desc_branco")]
EXT = [(.55, "concreto"), (1.55, "desc_verde"), (None, "desc_branco")]; PN = [(.3, "concreto"), (None, "painel")]
XV = lambda b: b
# ---- vaos (em coordenada do mundo)
VF = [(-19.7, -18.54, 0, 2.25), (-25.2, -22.4, 2.0, 2.9), (-16.8, -13.4, 2.0, 2.9), (-6.4, -3.4, 1.2, 2.9), (-1.4, 1.6, 1.2, 2.9), (6.2, 9.2, 1.2, 2.9), (13.2, 16.4, 1.1, 4.3), (18.4, 21.6, 1.1, 4.3)]
VR1 = [(-10.6, -9.2, 0, 2.4), (.2, 1.8, 0, 2.4), (5.0, 8.6, 1.1, 2.4), (23.6, 24.76, 4, 6.22)]
VDE = [(-15.8, -13.2, 0, 2.9), (-26.0, -23.6, 0, 2.9), (-21.6, -17.6, 1.1, 2.5)]
VR2 = [(-20.56, -19.4, 0, 2.22), (1.6, 4.2, 0, 2.9), (9.4, 10.8, 0, 2.5), (23.6, 24.76, 4, 6.22)]
HV, HB, HC, HQ, HD, HE, HO, HM, HG, HK, HS = 3.4, 3.2, 4.0, 8.0, 4.7, 7.6, 7.2, 5.2, 3.6, 4.2, 8.0
# ---- frente inteira (por fora) e os lados de dentro
parx(-26.3, 26.5, .15, 0, 5.4, .3, VF, EXT, ()); parx(11.3, 26.5, .15, 5.4, 8.6, .3, (), [(None, "desc_branco")], ())
de = lambda x0, x1, V_: [v for v in V_ if v[0] >= x0 - .01 and v[1] <= x1 + .01]
parx(-26, -12, .15, 0, HV, .3, de(-26, -12, VF), (), AZ(1.9), colide=False); parx(-11.7, -8, .15, 0, HB, .3, (), (), AZ(2.0), colide=False)
parx(-7.7, 11.1, .15, 0, HC, .3, de(-7.7, 11, VF), (), [(1.3, "desc_azul"), (None, "desc_branco")], colide=False); parx(11.5, 26.2, .15, 0, HQ, .3, de(11.5, 26, VF), (), [(2.6, "desc_verde"), (2.72, "amarelo"), (None, "desc_branco")], colide=False)
# ---- fileira 1 por dentro
VVB = [(-3.56, -2.4, 0, 2.22)]; VBC = [(-6.6, -5.44, 0, 2.22)]; VC = [(-8.2, -4.4, .9, 2.5)]
parz(-26.15, -11, 0, 0, HV, .3, VC, AZ(1.9), ()); parz(-11.85, -11, 0, 0, HV, .3, VVB, AZ(2.0), AZ(1.9)); parz(-7.85, -11, 0, 0, HC, .3, VBC, [(1.3, "desc_azul"), (None, "desc_branco")], AZ(2.0)); parz(11.3, -11, 0, 0, HQ, .4, (), [(2.6, "desc_verde"), (2.72, "amarelo"), (None, "desc_branco")], ()); parz(11.3, -11, 0, 0, HC, .4, (), (), [(1.3, "desc_azul"), (None, "desc_branco")], colide=False)
# ---- parede z = -11.15
parx(-26.3, 26.5, -11.15, 0, 8.2, .3, VR1); 
for x0, x1, H_, m_ in ((-26, -12, HV, AZ(1.9)), (-11.7, -8, HB, AZ(2.0)), (-7.7, 11.1, HC, [(1.3, "desc_azul"), (None, "desc_branco")]), (11.5, 26.2, HQ, [(2.6, "desc_verde"), (2.72, "amarelo"), (None, "desc_branco")])): parx(x0, x1, -11.15, 0, H_, .3, de(x0, x1, VR1), m_, (), colide=False)
for x0, x1, y0, H_, m_ in ((-26, -6, 0, HD, AZ(3.0)), (-5.7, 13, 0, HE, AZ(3.0)), (13.3, 26.2, 0, 3.3, PN), (13.3, 26.2, 4, HO, [(5.0, "madeira_escura"), (None, "creme")])): parx(x0, x1, -11.15, y0, H_, .3, [v for v in de(x0, x1, VR1) if v[2] >= y0 - .1 and v[3] <= H_], (), m_, colide=False)
# parte alta do galpao vista do patio, com telha de zinco
parx(-6.0, 13.4, -11.05, 4.4, 8.9, .1, (), [(None, "zinco")], (), colide=False)
# ---- desossa / trilho
parz(-26.15, -28, -11, 0, HD, .3, (), AZ(3.0), ()); parz(-5.85, -28.3, -11, 0, HE, .3, VDE, AZ(3.0), ()); parz(-5.85, -28.3, -11, 0, HD, .3, VDE, (), AZ(3.0), colide=False)
VC1 = [(-16.5, -14.7, 0, 2.5)]; VOF = [(-26.6, -12.6, 4.1, 7.0)]
parz(13.15, -28.3, -11, 0, 3.9, .3, VC1, (), AZ(3.0)); parz(13.15, -28.3, -11, 3.9, HE, .3, VOF, (), [(None, "desc_branco")]); parz(13.15, -19, -11, 0, 3.3, .3, VC1, PN, (), colide=False); parz(13.15, -28, -11, 4, HO, .3, VOF, [(5.0, "madeira_escura"), (None, "creme")], (), colide=False)
# ---- parede z = -28.15
parx(-26.3, 26.5, -28.15, 0, 8.2, .3, VR2)
for x0, x1, y0, H_, m_ in ((-26, -6, 0, HD, AZ(3.0)), (-5.7, 13, 0, HE, AZ(3.0)), (13.3, 26.2, 4, HO, [(5.0, "madeira_escura"), (None, "creme")])): parx(x0, x1, -28.15, y0, H_, .3, [v for v in de(x0, x1, VR2) if v[2] >= y0 - .1 and v[3] <= H_], m_, (), colide=False)
for x0, x1, H_, m_ in ((-26, -6, HM, [(1.6, "desc_verde"), (None, "tijolo")]), (-5.7, 20.6, HG, PN), (20.6, 26.2, HS, [(1.6, "desc_verde"), (None, "desc_branco")])): parx(x0, x1, -28.15, 0, H_, .3, [v for v in de(x0, x1, VR2) if v[3] <= H_], (), m_, colide=False)
# ---- maquinas
TM = [(1.6, "desc_verde"), (None, "tijolo")]; VMG = [(-30.86, -29.7, 0, 2.22)]; VVI = [(-40.7, -39.7, 1.15, 1.95)]
parz(-26.15, -46, -28, 0, HM, .3, [(-44, -41.4, 3.2, 4.6), (-38, -35.4, 3.2, 4.6)], TM, ()); parx(-26.3, -5.8, -46.15, 0, HM, .3, (), TM, ()); parz(-5.85, -32.5, -28.3, 0, HM, .3, VMG, PN, TM); parz(-5.4, -50.3, -32.5, 0, HM, .8, VVI, (), TM); parz(-5.4, -50, -32.5, 0, HK, .8, VVI, PN, (), colide=False)
# ---- antecamara e camara 3
VK = [(5.2, 7.2, 0, 2.7), (12.2, 13.0, 1.3, 1.9), (-1.0, -.2, 1.3, 1.9)]; VKS = [(-45.5, -44.34, 0, 2.22)]; VGS = [(-31.6, -28.7, 0, 2.7)]
parx(-6.0, 20.7, -32.25, 0, HK, .5, VK, PN, PN); parx(-6.0, 26.5, -50.15, 0, 8.2, .3, (), [(None, "painel")], ()); parz(20.3, -50.3, -32.5, 0, HS, .6, VKS, [(1.6, "desc_verde"), (None, "desc_branco")], ()); parz(20.3, -50, -32.5, 0, HK, .6, VKS, (), PN, colide=False)
parz(20.45, -32.5, -28.3, 0, HS, .3, VGS, [(1.6, "desc_verde"), (None, "desc_branco")], PN)
parz(26.35, -50.3, .3, 0, 8.6, .3, (), (), [(1.6, "desc_verde"), (None, "desc_branco")])
parx(13.0, 26.3, -19.15, 0, 3.6, .3, (), PN, ())
parz(26.19, -19, -11, 0, 3.3, .02, (), (), PN, colide=False); parz(26.19, -28, -11.3, 4, HO, .02, (), (), [(5.0, "madeira_escura"), (None, "creme")], colide=False)
# ---- tetos
laje(-26, -11.7, -11, 0, HV, "teto"); laje(-11.7, -7.7, -11, 0, HB, "teto"); laje(-7.7, 11.2, -11, 0, HC, "teto"); laje(-26, -5.9, -28, -11, HD, "teto"); laje(13.2, 26.3, -28, -11, 3.3, "painel", .4, div=.7); laje(13.2, 26.3, -28, -11, HO, "teto")
laje(-26, -5.9, -46, -28, HM, "concreto"); laje(-5.9, 20.6, -32.5, -28, HG, "painel"); laje(-5, 20.3, -50, -32.5, HK, "painel"); laje(20.5, 26.3, -50, -28, HS, "concreto"); laje(11.3, 26.3, -11, 0, HQ, "zinco", div=.7); laje(-5.9, 13.2, -28, -11, HE, "zinco", div=.7)
por("concreto", caixa(38, .12, 12, 0), (-7.4, 5.0, -5.6), divide=2)     # telhado baixo da frente
# ---- pisos de cima (os do terreo sao feitos no jogo, por causa do reflexo)
laje(13.3, 26.2, -28, -11.3, 3.7, "taco_g", .3); laje(11.5, 26.2, -11, .3, .9, "concreto", .2); sol((18.9, .45, -5.4), (14.8, .9, 11.4)); laje(20.6, 26.2, -33.4, -28.3, 3.8, "concreto", .2); laje(22.4, 26.2, -11.0, -9.2, 3.8, "concreto", .2)
# soleira das portas de cima
for z in (-11.15, -28.15): cx("concreto", (24.2, 3.96, z), (1.2, .08, .32), .004); sol((24.2, 3.85, z), (1.2, .3, .3))
# ---- escadas de concreto com corrimao de cano. a rampa que segura o pe e feita no jogo
def escada(x0, x1, za, ya, zb, yb, mat="concreto"):
    """degraus de (za, ya) em baixo ate (zb, yb) em cima"""
    n = round((yb - ya) / .182); dz = (zb - za) / n; dy = (yb - ya) / n
    for i in range(n): cx(mat, ((x0 + x1) / 2, ya + (i + 1) * dy - .09, za + (i + .5) * dz), (x1 - x0, .18, abs(dz) + .02), .012, div=PASSO); cx("aco_velho", ((x0 + x1) / 2, ya + (i + 1) * dy - .008, za + i * dz + .02 * np.sign(dz)), (x1 - x0, .022, .05), .006)
    ang = math.degrees(math.atan2(yb - ya, zb - za)); L = math.hypot(yb - ya, zb - za)
    por(mat, caixa(x1 - x0, .16, round(L, 2), .01), ((x0 + x1) / 2, (ya + yb) / 2 - .16, (za + zb) / 2), (-math.degrees(math.atan2(yb - ya, zb - za)), 0, 0), divide=PASSO)
def corrimao(pts, postes=1.1, mat="amarelo", alt=1.0):
    """pts = linha do pe do guarda-corpo"""
    P = np.array(pts, float)
    for h_ in (alt, alt * .55): tubo(mat, [tuple(p + [0, h_, 0]) for p in P], .024 if h_ == alt else .017, 8)
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, round(np.linalg.norm(b - a) / postes))
        for i in range(n + 1): p = a + (b - a) * i / n; tubo(mat, [tuple(p), tuple(p + [0, alt, 0])], .021, 7)
escada(23.4, 25.6, -41.0, 0, -33.4, 4.0); corrimao([(23.35, 0, -41.0), (23.35, 4.0, -33.4), (20.7, 4.0, -33.4)]); corrimao([(25.65, 0, -41.0), (25.65, 4.0, -33.4), (26.1, 4.0, -33.4)])
sol((23.35, 4.6, -33.4 - .0), (.08, 1.2, .1)); sol((22.0, 4.5, -33.42), (2.7, 1.0, .06))
escada(24.1, 26.0, -3.6, 1.1, -9.2, 4.0); corrimao([(24.05, 1.1, -3.6), (24.05, 4.0, -9.2), (22.45, 4.0, -9.2), (22.45, 4.0, -10.95)]); sol((23.25, 4.5, -9.2), (1.6, 1.0, .06)); sol((22.45, 4.5, -10.1), (.06, 1.0, 1.8))
for x, z0, z1 in ((22.6, -10.9, -9.3), (20.8, -33.2, -28.5)): cx("ferro", (x + .1, 3.7, (z0 + z1) / 2), (.14, .22, abs(z1 - z0)), .01)
for x, z, h0, h1 in ((22.6, -9.35, 1.1, 3.8), (20.9, -33.2, 0, 3.8), (23.2, -33.2, 0, 3.8)): cx("aco_velho", (x, (h0 + h1) / 2, z), (.14, h1 - h0, .14), .01); sol((x, (h0 + h1) / 2, z), (.14, h1 - h0, .14))
# ---- marcos e rodapes
batente("x", .15, -19.7, -18.54, 2.25, .3); batente("z", -11.85, -3.56, -2.4, 2.22, .3); batente("z", -7.85, -6.6, -5.44, 2.22, .3); batente("x", -11.15, -10.6, -9.2, 2.4, .3); batente("x", -11.15, .2, 1.8, 2.4, .3)
for a, b, h_ in ((-15.8, -13.2, 2.9), (-26, -23.6, 2.9)): batente("z", -5.85, a, b, h_, .3)
batente("x", -28.15, -20.56, -19.4, 2.22, .3); batente("x", -28.15, 1.6, 4.2, 2.9, .3); batente("x", -28.15, 9.4, 10.8, 2.5, .3); batente("z", 13.15, -16.5, -14.7, 2.5, .3); batente("z", -5.85, -30.86, -29.7, 2.22, .3); batente("x", -32.25, 5.2, 7.2, 2.7, .5); batente("z", 20.3, -45.5, -44.34, 2.22, .6); batente("x", -28.15, 23.6, 24.76, 6.22, .3, "madeira_escura", 4); batente("x", -11.15, 23.6, 24.76, 6.22, .3, "madeira_escura", 4)
for x0, x1, z, l, V_ in ((-26, -12, 0, -1, VF), (-26, -12, -11, 1, VR1), (-11.7, -8, 0, -1, VF), (-11.7, -8, -11, 1, VR1), (-26, -6, -11.3, -1, VR1), (-26, -6, -28, 1, VR2), (-5.7, 13, -11.3, -1, VR1), (-5.7, 13, -28, 1, VR2), (-7.7, 11.1, -11, 1, VR1), (-7.7, 11.1, 0, -1, VF)): rodx(x0, x1, z, l, V_)
for x, z0, z1, l, V_ in ((-26, -11, 0, 1, ()), (-12, -11, 0, -1, VVB), (-11.7, -11, 0, 1, VVB), (-8, -11, 0, -1, VBC), (-26, -28, -11.3, 1, ()), (-6, -28, -11.3, -1, VDE), (-5.7, -28, -11.3, 1, VDE), (13, -28, -11.3, -1, VC1)): rodz(x, z0, z1, l, V_)
# ---- janelas da frente: basculante de ferro com vidro aramado
for a, b, c, d in ((-25.2, -22.4, 2.0, 2.9), (-16.8, -13.4, 2.0, 2.9), (-6.4, -3.4, 1.2, 2.9), (-1.4, 1.6, 1.2, 2.9), (6.2, 9.2, 1.2, 2.9)):
    nx, ny = round((b - a) / .55), round((d - c) / .42)
    for i in range(nx + 1): cx("ferro", (a + (b - a) * i / nx, (c + d) / 2, .15), (.03, d - c, .045), .006)
    for j in range(ny + 1): cx("ferro", ((a + b) / 2, c + (d - c) * j / ny, .15), (b - a, .03, .045), .006)
    por("vidro", quadro(b - a, d - c), ((a + b) / 2, (c + d) / 2, .15)); cx("concreto", ((a + b) / 2, c - .05, .36), (b - a + .3, .09, .22), .02, seg=2); sol(((a + b) / 2, (c + d) / 2, .15), (b - a, d - c, .1))
def grade_ferro(eixo, c, a, b, y0, y1, passo=.12):
    for q in np.arange(a + passo / 2, b, passo): tubo("ferro", [(q, y0, c), (q, y1, c)] if eixo == "x" else [(c, y0, q), (c, y1, q)], .011, 6)
    for y in (y0 + .1, (y0 + y1) / 2, y1 - .1): por("ferro", caixa(b - a, .05, .02, .004), (((a + b) / 2, y, c) if eixo == "x" else (c, y, (a + b) / 2)), (0, 0 if eixo == "x" else 90, 0))
grade_ferro("z", 20.45, -31.6, -28.7, .03, 2.7); sol((20.45, 1.35, -30.15), (.08, 2.7, 2.9))
# ---- fachada: pilastras, faixa, marquise, calha
for x in (-26.1, -21.2, -12.2, -8.0, 3.8, 11.4, 26.3): cx("concreto", (x, 2.8 if x < 11 else 4.3, .36), (.34, 5.6 if x < 11 else 8.6, .16), .03, div=PASSO)
for y, e_ in ((3.35, .1), (3.62, .07), (5.36, .2)): cx("concreto", (-7.4, y, .36), (37.6, e_ if e_ > .1 else .09, .12 + e_ * .6), .025, seg=2, div=PASSO)
cx("lata_v", (-7.4, 3.485, .325), (37.4, .16, .04), .01, div=PASSO); cx("concreto", (18.9, 8.56, .3), (15.4, .2, .5), .03, div=PASSO)
for x in (-12.6, 3.4, 11.8): tubo("lata_cinza", [(x, 5.2, .5), (x, .35, .5), (x, .12, .66)], .055, 9); [cx("ferro", (x, y, .46), (.18, .04, .12), .006) for y in (1.4, 3.0, 4.6)]
# marquise da entrada de funcionario
cx("concreto", (-19.0, 2.78, 1.1), (3.6, .16, 1.9), .03, seg=2, div=PASSO); [tubo("ferro", [(-19 + d, 2.86, 1.9), (-19 + d, 4.1, .3)], .016, 6) for d in (-1.6, 1.6)]; cx("branco", (-19.0, 3.08, 1.98), (2.9, .4, .06), .01, seg=2); por("vermelho", texto("FUNCIONÁRIOS", "bebas", .36, .012, .002), (-19.0, 3.1, 2.02)); cx("concreto", (-19.0, .03, .9), (2.2, .06, 1.2), .02)
sol((-19, 2.8, 1.1), (3.6, .2, 1.9))
# letreiro em cima do galpao, em armacao de ferro
LX, LY, LZ = 1.0, 8.3, -7.6
por("tela_fri_placa", quadro(16.0, 4.38), (LX, LY, LZ + .16)); cx("ferro", (LX, LY, LZ), (16.2, 4.6, .24), .03); [cx("ferro", (LX, LY + s_ * 2.28, LZ + .17), (16.3, .1, .1), .01) for s_ in (-1, 1)]; [cx("ferro", (LX + s_ * 8.1, LY, LZ + .17), (.1, 4.6, .1), .01) for s_ in (-1, 1)]
for x in np.arange(-6, 8.4, 2.3): cx("ferro", (x, 5.6, LZ - .1), (.1, 1.3, .1), .01); tubo("ferro", [(x, 5.0, LZ - 2.0), (x, 10.0, LZ - .15)], .04, 6)
# caixa d'agua e chamine la atras
tx, tz = -17.5, -20.5
for a in (45, 135, 225, 315): c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); tubo("concreto", [(tx + 2.3 * c, 4.7, tz + 2.3 * s_), (tx + 1.7 * c, 13.4, tz + 1.7 * s_)], .2, 8)
for y in (7.4, 10.4): tubo("concreto", [(tx + (2.05 if y < 9 else 1.85) * math.cos(a), y, tz + (2.05 if y < 9 else 1.85) * math.sin(a)) for a in np.radians((45, 135, 225, 315))], .11, 7, fechado=True)
gira("desc_branco", [(0, 13.2), (2.3, 13.3), (2.5, 13.6), (2.5, 16.4), (2.35, 16.7), (.5, 17.4), (0, 17.4)], (tx, 0, tz), 28); tubo("ferro", [(tx, 17.4, tz), (tx, 19.2, tz)], .03, 5); por("luz_vermelha", esfera(.13, 8, 6), (tx, 19.3, tz))
por("vermelho", texto("BOI", "shrikhand", 1.7, .02, 0), (tx, 15.0, tz + 2.52))
gira("tijolo", [(.95, 5), (.72, 14.5), (.86, 14.7), (.86, 15.2), (.6, 15.2)], (-10.6, 0, -40), 18); por("luz_vermelha", esfera(.12, 8, 6), (-10.6, 15.4, -40))
# lanternim do galpao (o telhado alto que se ve por cima)
for x0 in (-5.9, .5, 6.9):
    por("zinco", (np.array([[x0, 7.75, -11], [x0 + 6.4, 7.75, -11], [x0, 9.9, -11], [x0, 7.75, -28], [x0 + 6.4, 7.75, -28], [x0, 9.9, -28]]), [[0, 1, 2], [3, 5, 4], [1, 4, 5, 2]], None), divide=1.5)
