# ---------------------------------------------------------------- patio dos caminhoes, balanca, curral, guarita e estrada  (x -30..30, z .3..36)
def caminhao(px, pz, ry, cor="pint_b", bau=True, boiadeiro=False, aberto=False, L=7.2, farol=False):
    """caminhao medio dos anos 80, cabine quadrada inventada; frente em +x. carroceria de bau frio ou gaiola de boi. fundo do bau em x=-L-.2"""
    Q = lambda M, p=(0, 0, 0), r=(0, 0, 0): aplica(aplica(M, p, r), (px, 0, pz), (0, ry, 0)); pp = lambda mt, M, p=(0, 0, 0), r=(0, 0, 0): por(mt, Q(M, p, r))
    # cabine: perfil de lado extrudado
    lado = [(.35, .62), (2.02, .62), (2.12, .8), (2.12, 1.5), (2.02, 1.62), (1.62, 2.62), (1.5, 2.72), (.42, 2.72), (.35, 2.64)]
    pp(cor, grade(placa(lado, 2.2, ch=.05, seg=2), .5)); jan = [(.62, 1.62), (1.82, 1.62), (1.5, 2.42), (.62, 2.42)]
    for l in (-1, 1): pp("preto", placa(jan, .02, ch=.004), (0, 0, l * 1.1)); pp("inox", cano([(a, b, l * 1.115) for a, b in jan], .016, 5, True)); pp("ferro", caixa(.16, .03, .03, .006), (.75, 1.42, l * 1.12)); pp("borracha", cano([(.52, .7, l * 1.112), (.52, 2.5, l * 1.112)], .008, 4)); pp("ferro", cano([(1.9, 1.7, l * 1.1), (2.05, 1.8, l * 1.38), (2.05, 2.2, l * 1.38)], .012, 5)); pp("preto", caixa(.05, .36, .2, .02, 2), (2.05, 2.02, l * 1.38))
    a = math.degrees(math.atan2(.4, 1.0)); pp("preto", caixa(.02, .86, 1.94, .01), (1.86, 2.1, 0), (0, 0, a)); [pp("ferro", cano([(2.06, 1.68, z), (1.82, 2.24, z + .3)], .01, 4)) for z in (-.6, .2)]
    pp("preto", caixa(.04, .42, 1.5, .02), (2.13, 1.12, 0)); [pp("inox", caixa(.03, .02, 1.44, 0), (2.155, .98 + i * .07, 0)) for i in range(5)]; pp("lata_cinza", caixa(.3, .26, 2.3, .06, 2), (2.2, .62, 0))
    for l in (-1, 1): pp("luz_lampada" if farol else "branco", torno([(0, 0), (.12, 0), (.1, .03), (0, .04)], 16), (2.14, 1.12, l * .92), (0, 0, -90)); pp("amarelo", caixa(.04, .1, .16, .01), (2.14, .9, l * .95))
    pp("preto", caixa(.012, .13, .42, .003), (2.36, .62, 0)); pp("ferro", caixa(L + 2.0, .2, .2, .02), (-L / 2 + .6, .78, .42)); pp("ferro", caixa(L + 2.0, .2, .2, .02), (-L / 2 + .6, .78, -.42))
    for x in (1.25, -L + 1.4, -L + 2.45):
        for l in (-1, 1): pp("borracha", torno([(.24, -.02), (.44, -.03), (.5, .02), (.5, .22), (.44, .27), (.24, .26)], 24), (x, .5, l * (.86 if x > 0 else .78)), (90 * l, 0, 0)); pp("lata_cinza", torno([(0, .16), (.08, .18), (.1, .1), (.2, .08), (.25, .2)], 18), (x, .5, l * (.86 if x > 0 else .78)), (90 * l, 0, 0)); 
    for l in (-1, 1): pp("borracha", caixa(2.2, .04, .5, .01), (-L + 1.9, 1.08, l * .95)); pp("lata_cinza", torno([(0, -.4), (.24, -.4), (.26, -.36), (.26, .36), (.24, .4), (0, .4)], 16), (-1.0, .72, l * .82), (0, 0, 90))
    if bau:
        y0, h_ = 1.1, 2.3; xc = -L / 2 + .1 - .2
        for (w, hh, d), p in (((L, .06, 2.4), (xc, y0, 0)), ((L, .06, 2.4), (xc, y0 + h_, 0)), ((.06, h_, 2.4), (xc + L / 2, y0 + h_ / 2, 0)), ((L, h_, .06), (xc, y0 + h_ / 2, 1.17)), ((L, h_, .06), (xc, y0 + h_ / 2, -1.17))): pp("painel", caixa(w, hh, d, .01), p) if hh < .1 or w < .1 else pp("painel", grade(caixa(w, hh, d, .01), .6), p)
        for l in (-1, 1): pp("fig_fri_bau", quadro(4.9, 2.04), (xc + .3, y0 + h_ / 2 + .02, l * 1.204), (0, 0 if l > 0 else 180, 0)); [pp("lata_cinza", caixa(L, .08, .05, .01), (xc, y0 + yy, l * 1.21)) for yy in (.02, h_ - .02)]; [pp("amarelo", caixa(.12, .07, .02, .01), (xc + dx, y0 + .05, l * 1.24)) for dx in (-3, 0, 3)]
        pp("pint_b", caixa(.5, .6, 1.4, .05, 2), (xc + L / 2 + .28, y0 + h_ - .4, 0)); [pp("preto", caixa(.01, .03, 1.2, 0), (xc + L / 2 + .535, y0 + h_ - .6 + i * .08, 0)) for i in range(6)]
        if not aberto:
            pp("painel", caixa(.06, h_ - .1, 2.3, .01), (xc - L / 2, y0 + h_ / 2, 0)); [pp("inox", cano([(xc - L / 2 - .06, y0 + .08, z), (xc - L / 2 - .06, y0 + h_ - .08, z)], .018, 6)) for z in (-.9, -.25, .25, .9)]; pp("ferro", caixa(.03, h_ - .1, .02, 0), (xc - L / 2 - .035, y0 + h_ / 2, 0)); pp("aco_velho", torno([(0, 0), (.03, 0), (.03, .02), (0, .02)], 10), (xc - L / 2 - .09, y0 + .9, .28), (0, 0, 90))
        [pp("vermelho", caixa(.04, .12, .24, .01), (xc - L / 2 - .05, .95, l * .95)) for l in (-1, 1)]; pp("ferro", caixa(.08, .1, 2.3, .02), (xc - L / 2 - .02, .66, 0))
        c = np.array((px, 0, pz)) + rot(0, ry, 0) @ np.array((xc + .02, 0, 0)); sol((c[0], 1.75, c[2]), (L, 3.5 if not aberto else 3.5, 2.45), ry)
    if boiadeiro:
        y0 = 1.15; xc = -L / 2 - .1; pp("tabua_crua", caixa(L, .1, 2.4, .01), (xc, y0, 0))
        for l in (-1, 1):
            for k in range(7): pp("tabua_crua", caixa(L, .15, .035, .005), (xc, y0 + .2 + k * .29, l * 1.18), (r_f.normal(0, .3), 0, 0))
            for i in range(7): pp("viga", caixa(.1, 2.2, .07, .008), (xc - L / 2 + .06 + i * (L - .12) / 6, y0 + 1.05, l * 1.23))
        for x in (xc - L / 2, xc + L / 2): [pp("tabua_crua", caixa(.035, .15, 2.36, .005), (x, y0 + .2 + k * .29, 0)) for k in range(7)]
        for i in range(4): pp("viga", caixa(.08, .1, 2.5, .008), (xc - L / 2 + .3 + i * (L - .6) / 3, y0 + 2.2, 0))
        c = np.array((px, 0, pz)) + rot(0, ry, 0) @ np.array((xc, 0, 0)); sol((c[0], 1.7, c[2]), (L, 3.4, 2.5), ry)
    c = np.array((px, 0, pz)) + rot(0, ry, 0) @ np.array((1.25, 0, 0)); sol((c[0], 1.4, c[2]), (2.0, 2.8, 2.3), ry)
# encostado na doca 1, com o fundo pra dentro; os outros esperando
caminhao(14.8, 7.55, -90, "pint_b"); caminhao(-7.6, 8.6, -90 + 5, "pint_v", farol=True); caminhao(-12.2, 18.6, -90 - 3, "pint_a", bau=False, boiadeiro=True); caminhao(25.6, 13.6, 180 + 90 - 180, "pint_b"); 
# balanca rodoviaria: chapa no chao, beirada amarela, casinha do mostrador
BLX, BLZ = 0.0, 18.0
cx("aco_velho", (BLX, .02, BLZ), (3.3, .05, 11.0), .008, div=PASSO); [cx("aco_velho", (BLX, .052, BLZ - 5.2 + i * .52), (3.1, .012, .05), .003) for i in range(21)]; [cx("amarelo", (BLX + s_ * 1.72, .06, BLZ), (.14, .13, 11.2), .02, div=1) for s_ in (-1, 1)]; [cx("amarelo", (BLX, .02, BLZ + s_ * 5.65), (3.5, .05, .2), .01) for s_ in (-1, 1)]
for z in (BLZ - 3, BLZ + 3): cx("ferro", (BLX, .05, z), (3.3, .012, .03), 0)
tubo("aco_velho", [(-3.9, 0, 12.6), (-3.9, 4.3, 12.6)], .07, 10); cil((-3.9, 2, 12.6), .1, 4); cx("ferro", (-3.3, 4.1, 12.6), (2.5, .85, .22), .03, seg=2); cx("preto", (-3.3, 4.1, 12.72), (2.3, .66, .02), .005); cx("branco", (-3.3, 4.72, 12.62), (1.6, .32, .05), .01); por("preto", texto("PESO TOTAL", "bebas", .28, .006, 0), (-3.3, 4.73, 12.66))
# funil: mureta e cavalete empurram pra cima da chapa; quem olha acha a volta por fora
def mureta(x, z, ry, L=2.4): V = placa([(-.3, 0), (.3, 0), (.3, .12), (.13, .4), (.09, .85), (-.09, .85), (-.13, .4), (-.3, .12)], L, ch=.02); por("concreto", V, (x, 0, z), (0, ry, 0)); q = Q3(x, z, ry); [por("amarelo", caixa(.012, .16, .4, 0), q(s_ * .125, .62, d), (0, ry, -s_ * 5)) for s_ in (-1, 1) for d in (-.7, .2)]; sol((x, .42, z), (.55, .85, L), ry)
for x, z, ry in ((-3.0, 24.4, 6), (-3.4, 21.6, 10), (-4.4, 14.4, 85), (3.2, 24.8, -8), (3.0, 22.0, 3), (5.2, 13.2, 84), (7.8, 13.4, 96)): mureta(x, z, ry)
# guarita: casinha com vidro, luz e radio de pilha
GX, GZ = 6.6, 28.2
for a, b, w, d in ((0, -1.45, 3.0, .16), (0, 1.45, 3.0, .16)): cx("desc_verde", (GX + a, .55, GZ + b), (w, 1.1, d), .01, div=PASSO); cx("desc_branco", (GX + a, 2.6, GZ + b), (w, .5, d), .01, div=PASSO); sol((GX + a, .55, GZ + b), (w, 1.1, d)); [cx("tabua_branca", (GX + s_ * 1.42, 1.7, GZ + b), (.16, 1.4, .16), .01) for s_ in (-1, 1)]; cx("tabua_branca", (GX, 1.7, GZ + b), (.05, 1.3, .06), .006); por("vidro", quadro(2.8, 1.25), (GX, 1.72, GZ + b))
cx("desc_verde", (GX - 1.42, .55, GZ), (.16, 1.1, 2.9), .01, div=PASSO); cx("desc_branco", (GX - 1.42, 2.6, GZ), (.16, .5, 2.9), .01, div=PASSO); sol((GX - 1.42, .55, GZ), (.16, 1.1, 2.9)); por("vidro", quadro(2.7, 1.25), (GX - 1.42, 1.72, GZ), (0, 90, 0)); cx("desc_branco", (GX + 1.42, 1.4, GZ + .95), (.16, 2.8, .9), .01, div=PASSO); cx("desc_branco", (GX + 1.42, 2.5, GZ - .2), (.16, .6, 2.4), .01); sol((GX + 1.42, 1.4, GZ + .95), (.16, 2.8, .9)); cx("concreto", (GX, 2.92, GZ), (3.9, .16, 3.8), .03, seg=2, div=PASSO); sol((GX, 2.92, GZ), (3.9, .16, 3.8))
cx("madeira", (GX - .95, .95, GZ - .2), (.7, .05, 2.2), .012, seg=2); sol((GX - .95, .5, GZ - .2), (.7, .95, 2.2)); cx("preto", (GX - 1.0, 1.08, GZ - .7), (.32, .2, .1), .02, (0, 70, 0), seg=2); tubo("inox", [(GX - .95, 1.18, GZ - .8), (GX - .8, 1.6, GZ - 1.0)], .004, 4); cx("papel", (GX - .9, .98, GZ + .1), (.3, .006, .22), 0, (0, 12, 0)); copo_lagoinha(GX - .8, GZ + .45, .975, "cafe"); pendente(GX, GZ, 2.84, 2.3, "lata_verde", True, .24)
cx("branco", (GX, 2.62, GZ + 1.55), (1.8, .3, .03), .006); por("vermelho", texto("PORTARIA", "bebas", .28, .005, 0), (GX, 2.63, GZ + 1.57))
# cancela levantada
cx("lata_a", (3.6, .55, 30.4), (.34, 1.1, .34), .03, seg=2); sol((3.6, .55, 30.4), (.34, 1.1, .34)); R_ = rot(0, 0, 62)
for i in range(10): por("vermelho" if i % 2 else "branco", caixa(.46, .1, .05, .008), tuple(np.array((3.6, 1.0, 30.4)) + R_ @ np.array((-.3 - i * -.46 - .0, 0, 0))) if False else tuple(np.array((3.6, 1.0, 30.4)) + rot(0, 0, 118) @ np.array((.3 + i * .46, 0, 0))), (0, 0, 118))
# muro do patio, com pilar, cinta e concertina; portao da estrada fechado atras de quem entrou
def muro_patio(a, b, h_=3.0):
    (x0, z0), (x1, z1) = a, b; L = math.dist(a, b); ry = 0 if abs(z1 - z0) < .1 else 90; c = ((x0 + x1) / 2, (z0 + z1) / 2); por("concreto", caixa(round(L, 2), h_, .22, .01), (c[0], h_ / 2, c[1]), (0, ry, 0), divide=.8); por("concreto", caixa(round(L, 2), .12, .36, .03), (c[0], h_ + .04, c[1]), (0, ry, 0), divide=1.2); sol((c[0], 2.5, c[1]), (L, 5, .3), ry); n = max(1, round(L / 4)); u = np.array(((x1 - x0) / L, (z1 - z0) / L))
    for i in range(n + 1): p = np.array(a) + u * L * i / n; cx("concreto", (p[0], h_ / 2 + .1, p[1]), (.36, h_ + .2, .36), .03)
    P = []; nv = np.array((-u[1], u[0]))
    for t in np.arange(0, L, .075): f = t * 2 * pi / .55; k = np.array(a) + u * t + nv * .22 * math.cos(f); P.append((k[0], h_ + .34 + .22 * math.sin(f), k[1]))
    por("aco", cano(P, .006, 3))
muro_patio((-30, 36), (-5.2, 36)); muro_patio((5.2, 36), (30, 36)); muro_patio((-30, .3), (-30, 36)); muro_patio((30, 36), (30, .3)); muro_patio((26.6, .3), (30, .3)); muro_patio((-30, .3), (-26.4, .3))
cx("lata_verde", (0, 1.45, 36), (10.4, 2.7, .07), .01, div=PASSO); [cx("ferro", (-5 + i * 1.25, 1.45, 35.93), (.07, 2.8, .06), .008) for i in range(9)]; [cx("ferro", (0, y, 35.93), (10.4, .08, .06), .008) for y in (.2, 1.45, 2.75)]; sol((0, 2.5, 36), (10.6, 5, .25))
# curral e brete de embarque, a esquerda
def cerca(x0, z0, x1, z1, h_=1.7):
    L = math.hypot(x1 - x0, z1 - z0); ry = -math.degrees(math.atan2(z1 - z0, x1 - x0)); n = max(1, round(L / 2)); 
    for i in range(n + 1): cx("viga", (x0 + (x1 - x0) * i / n, h_ / 2 + .08, z0 + (z1 - z0) * i / n), (.16, h_ + .16, .16), .015, (0, r_f.normal(0, 4), r_f.normal(0, 1)))
    for k in range(5): por("tabua_crua", caixa(round(L, 2), .16, .04, .006), ((x0 + x1) / 2, .3 + k * .33, (z0 + z1) / 2), (r_f.normal(0, .4), ry, r_f.normal(0, .25)), divide=1.2)
    sol(((x0 + x1) / 2, h_ / 2 + .5, (z0 + z1) / 2), (L, h_ + 1, .14), ry)
cerca(-16.0, 14.0, -16.0, 24.0); cerca(-16.0, 26.2, -16.0, 34.0); cerca(-29.6, 14.0, -16.0, 14.0); cerca(-16, 34, -29.6, 34); cerca(-23.0, 14, -23.0, 22.0); cerca(-23, 24.4, -23, 34)
cx("concreto", (-19.6, .35, 30.6), (3.4, .7, .8), .06, seg=2, div=PASSO); cx("cafe", (-19.6, .66, 30.6), (3.1, .02, .55), 0); sol((-19.6, .35, 30.6), (3.4, .7, .8))
for i in range(9): cx("tabua_crua", (-27.8 + r_f.random() * 10, .06, 16 + r_f.random() * 16), (1.2 + r_f.random(), .05, .16), .006, (0, r_f.random() * 180, r_f.normal(0, 3)))
cx("branco", (-15.88, 1.7, 21.4), (.04, .5, 1.7), .01); por("preto", texto("CURRAL 1", "bebas", .3, .006, 0), (-15.85, 1.72, 21.4), (0, 90, 0)); por("preto", texto("EM DESCANSO", "bebas", .15, .006, 0), (-15.85, 1.53, 21.4), (0, 90, 0))
# garagem coberta e lavador, a direita, com o Moacir dentro
for x in (19.4, 29.4):
    for z in (3.4, 9.0, 14.6): pass
for x, z in ((23.2, 18.6), (23.2, 24.4), (23.2, 30.2), (29.6, 18.6), (29.6, 24.4), (29.6, 30.2)): cx("aco_velho", (x, 2.0, z), (.16, 4.0, .16), .012); sol((x, 2, z), (.18, 4, .18))
por("zinco", caixa(7.4, .06, 13.0, 0), (26.4, 4.1, 24.4), (0, 0, 3), divide=.9); [cx("aco_velho", (26.4, 3.95, z), (7.2, .18, .1), .01, (0, 0, 3)) for z in (18.6, 24.4, 30.2)]; cx("branco", (23.05, 3.5, 24.4), (.04, .5, 2.6), .01); por("vermelho", texto("GARAGEM", "bebas", .44, .008, 0), (23.02, 3.52, 24.4), (0, -90, 0))
caminhao(27.6, 21.4, 90, "pint_g", L=6.2); [tambor(29.0, z, m_) for z, m_ in ((28.4, "lata_azul"), (29.1, "lata_v"), (29.7, "lata_azul"))]
for i in range(4): por("borracha", torno([(.24, -.1), (.46, -.12), (.52, -.06), (.52, .06), (.46, .12), (.24, .1)], 22), (24.6, .12 + i * .23, 30.0), (0, 40 * i, 0))
sol((24.6, .5, 30.0), (1.0, 1.0, 1.0)); fluor(26.4, 3.75, 22.0, 90); fluor(26.4, 3.75, 28.0, 90, False)
# frente da doca por fora: batente de borracha, marquise, escadinha, poste
for x0, x1 in ((13.2, 16.4), (18.4, 21.6)):
    [cx("borracha", (x, .85, .42), (.3, .5, .24), .04, seg=2) for x in (x0 + .1, x1 - .1)]; cx("aco_velho", ((x0 + x1) / 2, 1.08, .33), (3.4, .12, .1), .01); por("preto", texto("DOCA " + ("1" if x0 < 14 else "2"), "bebas", .55, .012, 0), ((x0 + x1) / 2, 4.95, .32)); cx("luz_quente", ((x0 + x1) / 2, 4.62, .4), (.5, .06, .1), .02)
cx("lata_cinza", (17.4, 5.55, 1.3), (10.8, .1, 2.6), .02, div=PASSO); [tubo("ferro", [(x, 5.6, 2.5), (x, 6.9, .32)], .02, 6) for x in (12.4, 17.4, 22.4)]; sol((17.4, 5.5, 1.3), (10.8, .2, 2.6))
for i in range(6): cx("concreto", (23.4, 1.1 - .183 * (i + .5) + .0, .55 + i * .28), (1.2, 1.1 - .183 * i if False else .183, .3), .01)
cx("concreto", (23.4, .5, 1.3), (1.2, .06, 2.0), .01, (32, 0, 0)); sol((23.4, .5, 1.2), (1.2, 1.0, 1.8)); cx("lata_verde", (23.4, 2.2, .33), (.95, 2.1, .06), .01)
# postes, fios, arvores, silo e o resto da estrada pra la do muro
for x, z, p in ((-4.6, 6.2, 1), (9.6, 20.6, -1), (-14.6, 12.2, 1), (20.4, 14.8, 1), (-7.4, 29.2, 1)): poste(x, z, p, 7.4)
fios((-14.6, 6.9, 12.2), (-4.6, 6.9, 6.2)); fios((-4.6, 6.9, 6.2), (9.6, 6.9, 20.6), barriga=.9); fios((9.6, 6.9, 20.6), (20.4, 6.9, 14.8)); fios((9.6, 6.9, 20.6), (13, 7.6, 44), barriga=1); fios((-14.6, 6.9, 12.2), (-44, 7.4, 20), barriga=1.2)
for i, (x, z, a) in enumerate(((-33.5, 9, 8.5), (-34, 19, 10), (-33, 29, 7.5), (-20, 40, 9), (-11, 41, 8), (14, 40.5, 9.5), (25, 41, 8), (34, 27, 9), (33.6, 12, 8))): arvore(x, z, a, 40 + i, 2.8, 300)
gira("lata_cinza", [(0, 0), (3.4, 0), (3.4, 12), (.3, 14.4), (0, 14.4)], (44, 0, 4), 24); gira("lata_cinza", [(0, 0), (3.4, 0), (3.4, 12), (.3, 14.4), (0, 14.4)], (51.4, 0, 2), 24); cx("lata_cinza", (47.7, 15.2, 3), (9, .5, .8), .05); cx("concreto", (47.6, 8.4, 3.2), (1.4, 16.8, 1.4), .05); por("luz_vermelha", esfera(.2, 8, 6), (47.6, 17.1, 3.2))
cx("ferro", (-24.0, 9.6, 47), (12, 4.2, .3), .05); fig("cartaz_ouro", (-27.2, 9.6, 46.8), 3.0, 3.8, (0, 180, 0)); fig("muro_pintado", (-21.6, 9.6, 46.8), 7.4, 3.6, (0, 180, 0)); [cx("aco_velho", (x, 4, 47.2), (.24, 8, .24), .02) for x in (-28.6, -24, -19.4)]
for i in range(26): jornal(-14 + r_f.random() * 40, 1.6 + r_f.random() * 32, r_f.random() * 360)
for i in range(16): lata_bebida(-14 + r_f.random() * 40, 1.6 + r_f.random() * 32, deitada=r_f.random() < .8)
for x, z, w, h_, d, ry in ((9.8, 3.0, 1.1, 1.0, 1.0, 8), (8.6, 2.2, .9, .8, .9, -12), (9.7, 3.1, .8, .6, .8, 30), (-13.6, 2.0, 1.1, 1.0, 1.0, 4)): caixote(x, 1.0 if w == .8 else 0, z, (w, h_, d), ry)
palete(7.0, 1.6, 12); palete(7.02, 1.62, 4, .13); palete(6.98, 1.6, 15, .26); palete(7.0, 1.6, 8, .39); sol((7, .25, 1.6), (1.25, .52, 1.0))
for x, z in ((-22.6, 3.2), (-23.4, 2.6), (-22.9, 2.3), (4.9, 1.2), (5.5, 1.0)): saco(x, z)
tambor(-24.6, 2.0, "lata_azul"); tambor(-25.2, 2.6, "lata_v"); tambor(11.0, 9.6, "pint_v"); carro(-20.6, 7.6, 14, "pint_a"); sol((-20.6, .7, 7.6), (4.3, 1.4, 1.7), 14)
carro(5.4, 6.4, 172, "pint_g"); sol((5.4, .7, 6.4), (4.3, 1.4, 1.7), 172)
