# ---------------------------------------------------------------- balcao com ponta curva
BZ0, BZ1 = -4.0, -3.4
def pilula(x0, x1, z0, z1, n=12):
    r = (z1 - z0) / 2; zc = (z0 + z1) / 2
    return [(x0, z0), (x0, z1), (x1 - r, z1)] + [(x1 - r + r * math.sin(a), zc + r * math.cos(a)) for a in np.linspace(0, pi, n)][1:-1] + [(x1 - r, z0)]
frente = denso([(-6.9, BZ1), (1.2, BZ1)] + [(1.2 + .3 * math.sin(a), -3.7 + .3 * math.cos(a)) for a in np.linspace(0, pi, 14)][1:] + [(-6.9, BZ0)], .4)
por("madeira_escura", varre(frente, [(0, 0), (.02, 0), (.02, .14), (0, .16)] + sobe(.16, .98)))
por("granilite", varre(frente, [(-.02, .0), (.05, .0), (.05, .1), (.03, .13), (.0, .13)]))
# ripas roliças na frente
s = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(frente, frente[1:])])]); FX = np.array(frente)
for d in np.arange(.06, s[-1], .085):
    x, z = np.interp(d, s, FX[:, 0]), np.interp(d, s, FX[:, 1])
    if z < -3.95: continue
    por("madeira", torno([(.03, .15), (.034, .17), (.034, .9), (.03, .92)], 7, tampa=False), (x, 0, z))
por("madeira_escura", varre(frente, [(0, .88), (.05, .89), (.055, .93), (.03, .96), (.03, .98), (0, .98)]))
T_ = pilula(-7.0, 1.62, -4.1, -3.24); chapa_h(T_, 1.045, .07, "madeira", .5)
por("latao", varre(denso(T_[1:-1] + [T_[-1]], .4), [(-.01, 1.0), (.012, 1.005), (.016, 1.045), (.012, 1.085), (-.03, 1.088)]))
corr = denso([(-6.9, -3.2), (1.25, -3.2)] + [(1.25 + .5 * math.sin(a), -3.7 + .5 * math.cos(a)) for a in np.linspace(0, pi * .8, 10)][1:], .8); tubo("latao", [(x, .2, z) for x, z in corr], .022, 8)
for i in range(0, len(corr), 2): x, z = corr[i]; tubo("latao", [(x, .2, z), (x, .02, z)], .012, 6)

# prateleiras do fundo em tres nichos com arco e espelho velho
NX = [(-6.95, -4.55), (-4.35, -1.95), (-1.75, .05)]
for a, b in NX:
    w = b - a; c = (a + b) / 2; al = 3.0
    cont = [(-w / 2, 1.0), (w / 2, 1.0)] + [(w / 2 * math.cos(t), 2.55 + .42 * math.sin(t)) for t in np.linspace(0, pi, 18)]
    por("inox", placa(cont, .01, ch=0), (c, 0, -5.985)); moldura("madeira_escura", [(x + c, y) for x, y in cont], -5.94, .055); moldura("latao", [(x + c, y) for x, y in recuo(cont, .07)], -5.93, .012)
    for y in (1.35, 1.97, 2.59):
        ww = w - .1 if y < 2.5 else w - .5
        cx("madeira_escura", (c, y - .03, -5.79), (ww, .045, .34), .012, seg=2); tubo("latao", [(c - ww / 2, y + .05, -5.635), (c + ww / 2, y + .05, -5.635)], .006, 5)
        for l in (-1, 1): por("madeira_escura", placa([(0, 0), (.26, 0), (.2, -.05), (.06, -.18), (0, -.2)], .03, ch=.005), (c + l * (ww / 2 - .1), y - .05, -5.96), (0, -90, 0))
cx("madeira_escura", (-3.45, .5, -5.72), (7.1, 1.0, .5), .015, div=PASSO); cx("granilite", (-3.45, 1.02, -5.7), (7.2, .05, .58), .02, seg=2)
for i in range(9): cx("madeira", (-6.6 + i * .79, .5, -5.46), (.7, .82, .03), .012); gira("latao", [(0, 0), (.014, 0), (.018, .02), (0, .03)], (-6.32 + i * .79, .72, -5.445), 10, (90, 0, 0))

# em cima do balcao
def copo_lagoinha(x, z, y=1.08, cheio=None, g="fixo"):
    por("branco", torno([(0, 0), (.026, 0), (.036, .09), (.033, .09), (.025, .008), (0, .008)], 10), (x, y, z), grupo=g)
    if cheio: por(cheio, torno([(0, .055), (.03, .055)], 10, tampa=False), (x, y, z), grupo=g)
for i, x in enumerate((-.25, -.02, .22, .5)): copo_lagoinha(x, -3.52 + .05 * (i % 2), 1.082, "cafe")   # quatro cafes
gira("branco", [(0, 0), (.07, 0), (.11, .015), (.105, .02), (.06, .008), (0, .008)], (.86, 1.082, -3.5), 20)
por("massa", placa(suave([(-.07, 0), (-.05, -.035), (.05, -.035), (.07, 0), (.03, .035), (-.03, .035)], 4, True), .025, ch=.011, seg=2), (.86, 1.106, -3.5), (-80, 20, 0))
cx("azul", (1.12, 1.093, -3.62), (.16, .022, .22), .004, (0, 14, 0)); cx("papel", (1.12, 1.093, -3.62), (.152, .017, .215), .002, (0, 14, 0)); tubo("amarelo", [(1.16, 1.109, -3.7), (1.21, 1.109, -3.55)], .004, 6)  # caderno do fiado e lapis
# cafeteira de botequim
kx, kz = -1.35, -5.62
gira("inox", [(0, 0), (.2, 0), (.2, .03), (.17, .05), (.17, .5), (.19, .52), (.19, .55), (.12, .62), (.05, .66), (.03, .7), (.045, .73), (0, .76)], (kx, 1.05, kz), 24); gira("cobre", [(.173, .16), (.18, .17), (.18, .2), (.173, .21)], (kx, 1.05, kz), 24)
for l in (-1, 1): tubo("latao", [(kx + l * .08, 1.16, kz + .15), (kx + l * .08, 1.16, kz + .24), (kx + l * .08, 1.11, kz + .25)], .012, 7); gira("preto", [(0, 0), (.02, 0), (.02, .03), (0, .03)], (kx + l * .08, 1.18, kz + .2), 8)
gira("branco", [(0, 0), (.045, 0), (.045, .01), (0, .01)], (kx, 1.45, kz + .172), 16, (90, 0, 0))
# registradora mecanica
rx, rz = -6.3, -3.7; por("lata_verde", placa([(-.21, 0), (.21, 0), (.21, .12), (.1, .2), (.02, .4), (-.18, .42), (-.21, .3)], .44, ch=.02, seg=2), (rx, 1.08, rz), (0, 0, 0)); cx("latao", (rx - .08, 1.55, rz), (.06, .12, .34), .02, seg=2); cx("branco", (rx - .045, 1.56, rz), (.01, .07, .28), .002)
for i in range(4):
    for j in range(6): por("branco", torno([(0, 0), (.013, 0), (.013, .012), (0, .016)], 8), (rx + .165 - i * .035, 1.225 + i * .052, rz - .15 + j * .06), (0, 0, -35))
tubo("ferro", [(rx, 1.3, rz + .24), (rx + .05, 1.42, rz + .27), (rx + .06, 1.55, rz + .27)], .011, 6); gira("preto", [(0, 0), (.02, .01), (.02, .05), (0, .06)], (rx + .06, 1.53, rz + .27), 10)
# baleiro giratorio de vidro
gira("ferro", [(0, 0), (.12, 0), (.12, .015), (.02, .03), (.012, .05), (.012, .46), (0, .47)], (-3.55, 1.082, -3.75), 16)
for k in range(3):
    a = k * 2 * pi / 3; q = (-3.55 + .12 * math.cos(a), 1.16, -3.75 + .12 * math.sin(a)); gira("inox", [(.05, .2), (.055, .2), (.05, .23), (0, .24)], q, 14); gira("branco", [(0, 0), (.055, .0), (.075, .04)], q, 12)
    for i in range(26): por(("vermelho", "amarelo", "branco", "verde")[i % 4], esfera(.013, 6, 4), (q[0] + (sorte() - .5) * .1, q[1] + .02 + sorte() * .14, q[2] + (sorte() - .5) * .1))
# telefone preto de disco
tx_, tz_ = -2.3, -3.8
por("preto", placa([(-.1, 0), (.1, 0), (.1, .03), (.045, .1), (-.045, .1), (-.09, .05)], .19, ch=.012, seg=2), (tx_, 1.082, tz_), (0, 90, 0)); gira("branco", [(0, 0), (.055, 0), (.055, .006), (.02, .008), (0, .012)], (tx_, 1.135, tz_ + .072), 20, (50, 0, 0))
for i in range(10): a = .6 + i * .55; por("preto", torno([(0, 0), (.008, 0), (0, .001)], 8), (tx_ + .04 * math.cos(a), 1.143 + .026 * math.sin(a), tz_ + .078 - .03 * math.sin(a)), (50, 0, 0))
tubo("preto", [(tx_ - .1, 1.185, tz_ - .01), (tx_ - .07, 1.215, tz_ - .01), (tx_ + .07, 1.215, tz_ - .01), (tx_ + .1, 1.185, tz_ - .01)], [.026, .017, .017, .026], 9)
# guardanapeiro, molhos, farinheira espalhados
def condimentos(x, z, y=1.082):
    por("inox", caixa(.11, .13, .08, .01, 2), (x, y + .065, z)); por("papel", caixa(.09, .1, .082, .004), (x, y + .065, z))
    for d, c in ((.13, "vermelho"), (.2, "amarelo")): gira(c, [(0, 0), (.03, 0), (.032, .02), (.03, .13), (.012, .15), (.005, .19), (0, .19)], (x + d, y, z + .02), 12)
    gira("branco", [(0, 0), (.03, 0), (.03, .07), (0, .075)], (x - .1, y, z + .03), 10); gira("inox", [(.031, .07), (.032, .08), (.02, .1), (0, .1)], (x - .1, y, z + .03), 10)
condimentos(-4.1, -3.42); condimentos(-.75, -3.45)
# radio e arvorezinha de natal de plastico
cx("madeira", (-5.95, 2.72, -5.8), (.42, .22, .14), .03, seg=2); por("couro", placa(arred(-.09, -.08, .09, .08, .03), .01, ch=.002), (-6.04, 2.72, -5.727)); gira("latao", [(0, 0), (.028, 0), (.028, .02), (0, .024)], (-5.82, 2.7, -5.73), 14, (90, 0, 0)); tubo("inox", [(-5.8, 2.8, -5.84), (-5.55, 3.05, -5.86)], .003, 4)
nx_, nz_ = .95, -5.7
gira("vermelho", [(0, 0), (.06, 0), (.08, .1), (0, .1)], (nx_, 1.05, nz_), 12)
cx("madeira_escura", (nx_, .5, -5.72), (1.3, 1.0, .5), .015); cx("granilite", (nx_, 1.02, -5.7), (1.36, .05, .58), .02, seg=2)
for k in range(5):
    for j in range(13):
        a = j * 2 * pi / 13 + k * .3; r_ = .24 - k * .045; y0 = 1.22 + k * .11; por("planta", caixa(r_, .012, .035, .004), (nx_ + r_ / 2 * math.cos(a), y0, nz_ + r_ / 2 * math.sin(a)), (0, -math.degrees(a), 12))
for i in range(16): a = i * 1.35; h_ = 1.2 + i * .032; r_ = .23 - i * .012; por(("luz_vermelha", "luz_quente", "luz_verde")[i % 3], esfera(.012, 6, 4), (nx_ + r_ * math.cos(a), h_, nz_ + r_ * math.sin(a)))

# geladeira alta de porta de vidro, quina redonda
gx, gz = 3.0, -5.55
por("lata_branca", caixa(.9, 1.98, .72, .06, 3), (gx, 1.0, gz)); cx("ferro", (gx, .06, gz + .3), (.84, .1, .16), .004); por("lata_v", caixa(.86, .28, .02, .008), (gx, 1.82, gz + .365))
por("ferro", placa(arred(-.41, .16, .41, 1.64, .06), .03, [arred(-.35, .22, .35, 1.58, .05)], ch=.008), (gx, 0, gz + .38)); por("luz_geladeira", placa(arred(-.355, .215, .355, 1.585, .05), .004, ch=0), (gx, 0, gz + .366)); tubo("inox", [(gx + .37, .75, gz + .42), (gx + .37, 1.15, gz + .42)], .012, 8)
for y in range(4):
    cx("inox", (gx, .26 + y * .34, gz + .374), (.7, .012, .03), .002)
    for i in range(8): gira("vermelho" if (i + y) % 5 == 0 else "preto", [(0, 0), (.034, 0), (.036, .14), (.014, .2), (.013, .25), (0, .25)], (gx - .305 + i * .087, .268 + y * .34, gz + .372), 8, esc=(1, 1, .25))
por("creme", texto("Tamanduá", "shrikhand", .2, .012, .002), (gx, 1.82, gz + .384))
# freezer deitado, com caixa em cima
por("lata_branca", caixa(1.5, .84, .66, .05, 3), (7.55, .46, -4.2), (0, 90, 0)); cx("lata_azul", (7.55, .9, -4.2), (.68, .06, 1.52), .025, seg=2); por("vermelho", texto("Tamanduá", "shrikhand", .24, .006, 0), (7.215, .5, -4.2), (0, -90, 0)); cx("inox", (7.2, .88, -4.2), (.03, .03, .3), .01)
# baiuca: barris
for x, z, y in ((7.4, -5.35, 0), (6.98, -5.45, 0)): gira("inox", [(0, 0), (.17, 0), (.18, .02), (.18, .1), (.19, .11), (.19, .14), (.18, .15), (.18, .4), (.19, .41), (.19, .44), (.18, .45), (.18, .55), (.17, .57), (.05, .57), (.04, .6), (0, .6)], (x, y, z), 22)

# ---------------------------------------------------------------- sinuca
sx, sz = 4.5, 2.2
por("madeira", placa(arred(-.76, -1.36, .76, 1.36, .13, 6), .2, ch=.02, seg=2), (sx, .72, sz), (-90, 0, 0)); por("madeira_escura", placa(arred(-.7, -1.3, .7, 1.3, .1, 6), .1, ch=.02), (sx, .58, sz), (-90, 0, 0))
por("feltro", placa(arred(-.64, -1.24, .64, 1.24, .02, 2), .02, ch=0), (sx, .826, sz), (-90, 0, 0))
AN = [arred(-.79, -1.39, .79, 1.39, .15, 7)]; por("madeira", placa(AN[0], .07, [arred(-.62, -1.22, .62, 1.22, .05, 4)], ch=.022, seg=2), (sx, .87, sz), (-90, 0, 0)); por("feltro", placa(arred(-.635, -1.235, .635, 1.235, .04, 4), .045, [arred(-.6, -1.2, .6, 1.2, .03, 4)], ch=.012), (sx, .862, sz), (-90, 0, 0))
for x in (-1, 1):
    for z in (-1, 0, 1):
        px, pz = sx + x * .62, sz + z * 1.21; gira("preto", [(0, 0), (.058, 0), (0, .001)], (px, .897, pz), 16); gira("latao", [(.056, 0), (.072, 0), (.07, .012), (.056, .012)], (px, .9, pz), 18); gira("couro", [(.02, -.2), (.05, -.16), (.06, -.04)], (px + x * .05, .8, pz), 10)
        if z: gira("madeira_escura", [(0, 0), (.05, 0), (.06, .02), (.06, .05), (.035, .08), (.05, .14), (.085, .24), (.095, .33), (.08, .42), (.05, .47), (.075, .5), (.075, .54), (.06, .56)], (sx + x * .56, 0, sz + z * 1.12), 18)
for i, (c, a, b) in enumerate([("branco", .12, .7), ("vermelho", -.3, -.5), ("amarelo", .33, -.82), ("azul", -.1, -.92), ("preto", .05, -.3), ("verde", .42, .25), ("couro", -.45, .1), ("vermelho", .2, -.62)]): por(c, esfera(.028, 12, 8), (sx + a, .865, sz + b))
tubo("madeira", [(sx + .05, .93, sz + 1.5), (sx + .34, .9, sz + .1)], [.014, .007], 8); cx("azul", (sx - .7, .92, sz + .4), (.03, .03, .03), .004)
# taqueira e placar na parede da direita
cx("madeira_escura", (7.93, 1.65, 2.2), (.06, .07, .9), .015, seg=2); cx("madeira_escura", (7.9, .75, 2.2), (.12, .06, .9), .015, seg=2)
for i in range(5): tubo("madeira", [(7.88, .78, 1.84 + i * .18), (7.9, 2.25, 1.84 + i * .18)], [.015, .007], 7)
cx("preto", (7.95, 2.0, 1.15), (.03, .7, .5), .008); por("branco", texto("Quirino  II\nTião  IIII I", "yellowtail", .1, .002, 0), (7.93, 2.05, 1.15), (0, -90, 0))
# lustre de lata
gira("lata_verde", [(.05, .2), (.07, .2), (.1, .16), (.3, .02), (.33, 0), (.32, -.01), (.29, .015), (.09, .15), (.05, .18)][::-1], (sx, 1.98, sz), 28); gira("luz_quente", [(.285, .012), (.1, .14), (.05, .15)], (sx, 1.98, sz), 24); tubo("ferro", [(sx, 2.16, sz), (sx, 3.5, sz)], .008, 5)
gira("latao", [(0, .2), (.05, .2), (.05, .26), (.015, .3), (0, .3)], (sx, 1.98, sz), 12)

# ---------------------------------------------------------------- fliperama, TV, jukebox
fx_, fz_ = 7.45, 4.9
perfil = [(-.42, 0), (.4, 0), (.4, .85), (.5, .98), (.46, 1.04), (.2, 1.1), (.08, 1.58), (.26, 1.66), (.26, 1.88), (-.42, 1.92)]
for l in (-1, 1): V, F, _ = placa(perfil, .03, ch=.006); por("fig_fliper_lado", (V, F, [[((V[i][0] + .42) / .92, 1 - V[i][1] / 1.92) for i in f] for f in F]), (fx_, 0, fz_ + l * .33), (0, 180, 0))
por("preto", placa([(-.4, .02), (.36, .02), (.36, .84), (.46, .97), (.18, 1.05), (.05, 1.55), (.2, 1.64), (.2, 1.86), (-.4, 1.89)], .62, ch=.004), (fx_, 0, fz_), (0, 180, 0)); fig("tela_fliper", (fx_ - .125, 1.31, fz_), .5, .42, (-14, -90, 0)); por("tela_fliper", quadro(.58, .18), (fx_ - .215, 1.76, fz_), (0, -90, 0))
for k in range(2):
    zz = fz_ - .14 + k * .28; gira("ferro", [(0, 0), (.006, 0), (.006, .07), (0, .07)], (fx_ - .33, 1.03, zz), 8); por(("vermelho", "azul")[k], esfera(.02, 10, 6), (fx_ - .33, 1.11, zz))
    for j in range(3): gira(("amarelo", "branco", "vermelho")[j], [(0, 0), (.014, 0), (.012, .014), (0, .016)], (fx_ - .3 - .035 * (j % 2), 1.04 - .008 * (j % 2), zz + .06 + j * .032), 10, (0, 0, 14))
cx("inox", (fx_ - .365, .5, fz_), (.02, .3, .2), .006); cx("preto", (fx_ - .378, .56, fz_), (.004, .05, .008), 0)
# TV de tubo no suporte
vx, vz = -7.35, -4.9
RT = 48; cx("ferro", (vx - .3, 2.12, vz), (.5, .03, .4), .008, (0, RT, 0)); tubo("ferro", [(-7.98, 2.1, vz), (vx, 2.1, vz)], .025, 6); tubo("ferro", [(-7.98, 1.75, vz), (vx - .1, 2.1, vz)], .018, 6)
qtv = lambda a, b, c: tuple(np.array((vx, 2.42, vz)) + rot(6, RT, 0) @ np.array((a, b, c)))
por("madeira_escura", caixa(.74, .54, .42, .035, 3), qtv(0, 0, 0), (6, RT, 0)); por("preto", placa(arred(-.29, -.21, .23, .21, .06), .02, ch=.008), qtv(-.03, .0, .21), (6, RT, 0))
V = []; n_ = 10; Lx, Ly = .245, .18
for j in range(n_ + 1):
    for i in range(n_ + 1): u, v = i / n_ * 2 - 1, j / n_ * 2 - 1; V.append([u * Lx * (1 - .04 * v * v), v * Ly * (1 - .04 * u * u), .035 * (1 - .5 * (u * u + v * v))])
por("tela_tv", (np.array(V), [[j * 11 + i, j * 11 + i + 1, (j + 1) * 11 + i + 1, (j + 1) * 11 + i] for j in range(n_) for i in range(n_)], [[(i / n_, 1 - j / n_), ((i + 1) / n_, 1 - j / n_), ((i + 1) / n_, 1 - (j + 1) / n_), (i / n_, 1 - (j + 1) / n_)] for j in range(n_) for i in range(n_)]), qtv(-.03, 0, .208), (6, RT, 0))
for y in (.12, .02): por("latao", torno([(0, 0), (.022, 0), (.022, .02), (0, .024)], 12), qtv(.3, y, .21), (96, RT, 0))
tubo("inox", [qtv(-.02, .27, 0), qtv(-.25, .62, 0)], .0035, 4); tubo("inox", [qtv(.02, .27, 0), qtv(.22, .6, 0)], .0035, 4); por("inox", esfera(.028, 7, 5), qtv(-.22, .57, 0)); por("inox", esfera(.022, 7, 5), qtv(-.18, .53, .01))
# jukebox arredondada, perto da janela
jx, jz = -7.52, 1.15
jc = [(-.42, 0), (.42, 0)] + [(.42 * math.cos(a), .98 + .46 * math.sin(a)) for a in np.linspace(0, pi, 22)]
por("madeira_escura", placa(jc, .5, ch=.03, seg=2), (jx, .02, jz), (0, 90, 0)); 
for d, mt, rr in ((.045, "luz_vermelha", .022), (.1, "latao", .012), (.15, "luz_quente", .018)): por(mt, cano([(jx + .265, y + .02, jz - x) for x, y in recuo(jc, d)[1:]], rr, 8))
por("preto", placa(recuo(jc, .19), .02, ch=.004), (jx + .25, .02, jz), (0, 90, 0)); por("luz_quente", quadro(.4, .16), (jx + .264, 1.12, jz), (0, 90, 0)); cx("papel", (jx + .268, .92, jz), (.004, .16, .42), 0)
for i in range(11): cx("latao", (jx + .27, .45, jz - .2 + i * .04), (.012, .5, .012), .003)
for i in range(8): cx("branco", (jx + .3, .77, jz - .16 + i * .045), (.05, .014, .03), .004)
# ---------------------------------------------------------------- paredes
fig("quadro", (1.05, 2.35, -5.95), 1.5, 1.1, borda="madeira_escura"); fig("folhinha", (3.98, 1.95, -5.97), .42, .64, (0, 0, -2)); fig("cartaz_baile", (-7.965, 2.0, -1.9), .62, .9, (0, 90, 1.5)); fig("cartaz_circo", (7.965, 2.1, -1.8), .6, .86, (0, -90, -2)); fig("tamandua", (-7.96, 2.15, 3.6), .75, .75, (0, 90, 0), borda="ferro")
por("vermelho", texto("Fiado só amanhã", "yellowtail", .36, .006, 0), (-7.985, 2.3, -.35), (0, 90, 2)); por("azul", texto("PROIBIDO BRIGAR\nAQUI DENTRO", "bebas", .22, .004, 0), (7.985, 2.3, -.35), (0, -90, -1)); por("vermelho", texto("BANHEIRO", "bebas", .2, .02, .003), (5.9, 2.46, -5.98))
# relogio parado, chifre, berrante, lampiao
gira("ferro", [(0, 0), (.2, 0), (.21, .02), (.2, .05), (.18, .05), (.18, .03), (0, .03)], (-.85 + 5.05, 2.72, -5.97), 28, (90, 0, 0)); gira("papel", [(0, .031), (.18, .031)], (4.2, 2.72, -5.97), 28, (90, 0, 0)); cx("preto", (4.2, 2.77, -5.935), (.01, .11, .004), 0, (0, 0, -10)); cx("preto", (4.235, 2.73, -5.935), (.01, .08, .004), 0, (0, 0, -72))
for l in (-1, 1): tubo("osso", [(-3.15 + l * .05, 3.13, -5.9), (-3.15 + l * .22, 3.1, -5.88), (-3.15 + l * .42, 3.14, -5.82), (-3.15 + l * .5, 3.3, -5.74)], list(np.linspace(.045, .003, 17)), 9, suaviza=4)
cx("couro", (-3.15, 3.12, -5.94), (.18, .14, .06), .03, seg=2)
tubo("osso", [(7.9, 2.62, .5), (7.88, 2.58, .8), (7.86, 2.7, 1.1), (7.8, 2.95, 1.25)], [.055 - .0035 * i for i in range(13)], 10, suaviza=4)
# fotos na parede
for i, (z, y, w, h_) in enumerate(((-3.0, 2.25, .3, .24), (-3.4, 2.05, .22, .3), (-2.95, 1.9, .24, .2))): fig(("cartaz_ouro", "cartaz_circo", "cartaz_baile")[i], (7.97, y, z), w, h_, (0, -90, 0), borda="madeira_escura")
# canos, conduites e quadro de luz
tubo("cobre", [(-7.9, .0, 4.9), (-7.9, 3.05, 4.9), (-7.82, 3.12, 4.7), (-7.82, 3.12, -5.2)], .022, 7); tubo("lata_cinza", [(7.9, 3.05, -5.3), (7.9, 3.05, 4.2), (7.9, 1.75, 4.2)], .016, 6); por("lata_cinza", caixa(.1, .42, .34, .02, 2), (7.94, 1.55, 4.2)); cx("ferro", (7.885, 1.55, 4.2), (.01, .34, .26), .004)
for z in np.arange(-4.5, 4.2, 1.3): cx("ferro", (-7.86, 3.12, z), (.06, .02, .05), .004)
tubo("lata_cinza", [(-4.2, 3.44, -4), (-4.2, 3.44, 5)], .012, 5); tubo("lata_cinza", [(-4.2, 3.44, -2.2), (.2, 3.44, -2.2)], .012, 5)
# varal de luzinha de natal e bandeirinha atravessando o salao
def catenaria(a, b, q, n=24): a, b = np.array(a), np.array(b); return [tuple(a + (b - a) * t - np.array([0, q * 4 * t * (1 - t), 0])) for t in np.linspace(0, 1, n + 1)]
for a, b, q in (((-7.7, 3.05, 5.2), (-2.4, 3.0, 1.9), .28), ((-2.4, 3.0, 1.9), (1.9, 3.0, -.9), .3), ((1.9, 3.0, -.9), (7.7, 3.05, -4.2), .3), ((-2.4, 3.0, 1.9), (-7.7, 3.05, -2.8), .35), ((1.9, 3.0, -.9), (7.7, 3.05, 4.4), .4)):
    c = catenaria(a, b, q, 26); tubo("preto", c, .005, 4)
    for i, p in enumerate(c[1:-1]): por(("luz_vermelha", "luz_quente", "luz_quente", "luz_verde")[i % 4], esfera(.017, 6, 4, 1.5), (p[0], p[1] - .025, p[2]))
for a, b, q in [((-7.7, 3.12, 2.4), (7.7, 3.12, 2.9), .3)]:
    c = catenaria(a, b, q, 60); tubo("branco", c, .003, 3)
    for i, p in enumerate(c[1:-1]): por(("papel", "vermelho", "papel", "azul")[i % 4], (np.array([[-.09, 0, 0], [.09, 0, 0], [.02, -.2, .01], [-.09, 0, -.002], [.09, 0, -.002], [.02, -.2, .008]]), [[0, 2, 1], [3, 4, 5]], None), p, (0, sorte() * 16 - 8, 0))
# botijao, vassoura, rodo, balde, caixas e engradados
gira("lata_azul", [(0, 0), (.15, 0), (.15, .04), (.17, .06), (.19, .12), (.19, .36), (.16, .44), (.08, .48), (.08, .5), (0, .5)], (-7.5, 0, -5.4), 22)
for a in range(3): b = a * 2.1; tubo("lata_azul", [(-7.5 + .1 * math.cos(b), .46, -5.4 + .1 * math.sin(b)), (-7.5 + .11 * math.cos(b), .58, -5.4 + .11 * math.sin(b))], .01, 5)
por("lata_azul", torno([(.1, .56), (.12, .57), (.12, .6), (.1, .6)], 18, tampa=False), (-7.5, 0, -5.4))
tubo("madeira", [(4.62, .12, -6.9), (4.5, 1.5, -6.72)], .012, 7); cx("amarelo", (4.63, .08, -6.92), (.26, .16, .05), .015, (0, 60, 0)); gira("azul", [(0, 0), (.11, 0), (.14, .26), (.15, .26), (.15, .28), (.135, .28), (.105, .02), (0, .02)], (4.7, 0, -7.5), 18)
def engradado(x, y, z, mat, ry=0, g="fixo"):
    q = lambda a, b, c: tuple(np.array((x, y, z)) + rot(0, ry, 0) @ np.array((a, b, c)))
    fur = [arred(-.17, .19, .17, .25, .03, 3), arred(-.2, .05, -.02, .15, .02, 2), arred(.02, .05, .2, .15, .02, 2)]
    for c in (-.18, .18): por(mat, placa(arred(-.245, 0, .245, .3, .03, 3), .014, fur, ch=.004), q(0, 0, c), (0, ry, 0), grupo=g)
    for a in (-.245, .245): por(mat, placa(arred(-.18, 0, .18, .3, .03, 3), .014, [arred(-.1, .19, .1, .25, .03, 3), arred(-.14, .05, .14, .15, .02, 2)], ch=.004), q(a, 0, 0), (0, ry + 90, 0), grupo=g)
    por(mat, caixa(.48, .012, .35, 0), q(0, .02, 0), (0, ry, 0), grupo=g)
    for i in range(6):
        for j in range(4):
            if sorte() < .8: por("preto" if sorte() < .7 else "couro", torno([(0, .03), (.034, .03), (.034, .17), (.014, .24), (.013, .3), (0, .305)], 7), q(-.2 + i * .08, 0, -.12 + j * .08), grupo=g)
for x, z, n_, ry in ((-7.4, 4.9, 3, 4), (-7.4, 4.42, 2, -6), (3.92, -5.55, 4, 2), (7.05, -9.95, 3, 8), (1.6, 7.0, 2, 12), (-6.95, 3.95, 1, 30)):
    for i in range(n_): engradado(x + (sorte() - .5) * .03, i * .302, z + (sorte() - .5) * .02, "lata_v" if (i + int(x)) % 2 == 0 else "lata_a", ry + (sorte() - .5) * 5)
for p, t, ry in (((7.05, .17, -8.9), (.4, .34, .3), 6), ((7.0, .48, -8.95), (.34, .26, .28), -9), ((7.1, .15, -9.5), (.34, .3, .4), 3)): cx("papelao", p, t, .006, (0, ry, 0)); cx("papel", (p[0], p[1] + t[1] / 2 + .001, p[2]), (.05, .003, t[2]), 0, (0, ry, 0))
# calha das fluorescentes, ventilador fica em peca separada
for x, z in ((-4.2, .6), (.2, -2.2)): por("lata_branca", placa([(-.075, .03), (.075, .03), (.04, .075), (-.04, .075)], 1.34, ch=.004), (x, ALT - .32, z), (0, 90, 0)); [tubo("ferro", [(x + d, ALT - .25, z), (x + d, ALT - .02, z)], .006, 4) for d in (-.5, .5)]
# plaquinha do banheiro, lixeira, cinzeiros
gira("lata_cinza", [(0, 0), (.13, 0), (.16, .4), (.17, .4), (.17, .42), (.15, .42), (.125, .02), (0, .02)], (2.35, 0, -2.6), 20)
for x, z in ((-1.7, -3.45), (-5.9, -3.5)): gira("branco", [(0, 0), (.05, 0), (.06, .025), (.052, .025), (.045, .008), (0, .008)], (x, 1.082, z), 14); tubo("papel", [(x + .03, 1.105, z), (x + .07, 1.112, z + .02)], .004, 5)
