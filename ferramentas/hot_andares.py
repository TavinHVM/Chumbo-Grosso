# ---------------------------------------------------------------- os tres andares de quarto
def corredor(k, x0, x1, vn, vs, tapete="carpete_v"):
    y, f = NV[k]; px(-10.1, x0, x1, k, vn, k, None); px(-7.7, x0, x1, k, vs, None, k); chapa(x0, x1, -10, -7.8, f, "teto", False)
    chapa(x0, x1, -10.2, -7.6, y, "taco_g"); chapa(x0, x1, -9.65, -8.15, y + .012, tapete); sol(((x0 + x1) / 2, y - .15, -8.9), (x1 - x0, .3, 2.6))
    for a, b, c, d in vn + vs:
        if b - a < 1.3: chapa(a, b, -10.2 if (a, b, c, d) in vn else -7.8, -10.0 if (a, b, c, d) in vn else -7.6, y + .004, "granilite")
def luz_corredor(x, k, acesa=True):
    y, f = NV[k]; gira("latao", [(0, 0), (.09, 0), (.1, -.03), (.03, -.05), (.03, -.12), (0, -.12)][::-1], (x, f, -8.9), 14); por("luz_globo" if acesa else "branco", esfera(.11, 14, 9), (x, f - .2, -8.9))
def arandela(x, y, z, ry, acesa=True): q = loc(x, z, ry, y); por("latao", caixa(.07, .2, .02, .008), q(0, 0, .01), (0, ry, 0)); tubo("latao", [q(0, -.04, .02), q(0, -.06, .1), q(0, .03, .13)], .009, 5, suaviza=3); por("luz_quente" if acesa else "branco", aplica(torno([(.03, 0), (.075, .13), (.068, .13), (.026, .006)], 12)), q(0, .03, .13))
def goteira(x, y, z): gira("lata_azul", [(0, 0), (.12, 0), (.15, .28), (.155, .28), (.143, .27), (.118, .2), (0, .2)], (x, y, z), 16)
# ------------------------------------------------ moveis de quarto
def cama(x, z, ry, y, colcha="colcha", feita=True, w=1.35, vira=False):
    """cabeceira pro lado -z do proprio eixo"""
    q = loc(x, z, ry, y); r = (0, ry, 0); L = 1.95
    por("madeira_escura", placa(arred(-w / 2 - .04, .1, w / 2 + .04, 1.05, .16, 6, (0, 0, 1, 1)), .05, ch=.014, seg=2), q(0, 0, -L / 2 - .02), r); por("madeira", placa(arred(-w / 2 + .08, .55, w / 2 - .08, .94, .1, 5), .012, ch=.004), q(0, 0, -L / 2 + .012), r); por("madeira_escura", placa(arred(-w / 2 - .04, .06, w / 2 + .04, .6, .1, 5, (0, 0, 1, 1)), .045, ch=.012), q(0, 0, L / 2 + .02), r)
    [por("madeira_escura", caixa(.03, .16, L, .006), q(l * (w / 2 + .01), .3, 0), r) for l in (-1, 1)]
    if vira: por("papelao", caixa(w - .04, .17, L - .06, .06, 3), q(.35, .62, 0), (0, ry, 32)); return sol((x, y + .4, z), (w, .8, L), ry)
    por("lencol", caixa(w - .02, .2, L - .04, .06, 3), q(0, .42, 0), r)
    n = 12; m_ = 9; V = []; amassa = .006 if feita else .05
    for i in range(n + 1):
        for j in range(m_ + 1): u, v = (j / m_ - .5), (i / n); e = max(0, abs(u) - .43) / .07; V.append((u * (w + .1), (.545 if feita else .60) - .26 * e ** 1.5 + amassa * (math.sin(i * 1.7 + j) * math.cos(j * 2.1 + i * .6)), -L / 2 + .5 + v * (L - .5)))
    por(colcha, aplica(dois_lados(np.array(V), [[i * (m_ + 1) + j, (i + 1) * (m_ + 1) + j, (i + 1) * (m_ + 1) + j + 1, i * (m_ + 1) + j + 1] for i in range(n) for j in range(m_)])), (x, y, z), r)
    if feita: por("lencol", caixa(w + .02, .02, .2, .008), q(0, .555, -L / 2 + .55), r)
    for l in ((-.3, .3) if w > 1.2 else (0,)): por("lencol", aplica(esfera(.2, 14, 8, .38), esc=(1.35, 1, .85)), q(l, .59, -L / 2 + .24 + (0 if feita else .08 * l)), (0, ry + (0 if feita else 14 * l), 0))
    sol((x, y + .3, z), (w, .6, L), ry)
def criado(x, z, ry, y): q = loc(x, z, ry, y); r = (0, ry, 0); por("madeira", caixa(.46, .5, .38, .012), q(0, .33, 0), r); por("madeira_escura", caixa(.5, .03, .42, .01), q(0, .6, 0), r); [por("madeira_escura", caixa(.38, .17, .015, .005), q(0, b, .195), r) for b in (.22, .44)]; [por("latao", esfera(.013, 7, 5), q(0, b, .212)) for b in (.22, .44)]; [por("madeira_escura", caixa(.035, .1, .035, .004), q(a, .05, b), r) for a in (-.19, .19) for b in (-.15, .15)]; sol((x, y + .3, z), (.48, .62, .4), ry)
def guarda_roupa(x, z, ry, y, w=1.3, mat="madeira", aberto=False):
    q = loc(x, z, ry, y); r = (0, ry, 0); por(mat, caixa(w, 1.95, .56, .012), q(0, 1.03, 0), r); por("madeira_escura", caixa(w + .08, .06, .62, .015, 2), q(0, 2.03, 0), r); por("madeira_escura", caixa(w + .03, .1, .58, .01), q(0, .06, 0), r)
    for l in (-1, 1): por(mat, placa(arred(-w / 4 + .02, .16, w / 4 - .02, 1.94, .02, 2), .02, [arred(-w / 4 + .1, .26, w / 4 - .1, 1.84, .05, 4)], ch=.006), q(l * w / 4, 0, .29), r); por("latao", caixa(.014, .12, .02, .005), q(l * .05, 1.0, .31), r)
    if aberto: por("inox", placa(arred(-w / 4 + .11, .27, w / 4 - .11, 1.83, .04, 4), .004, ch=0), q(-w / 4, 0, .285), r)
    sol((x, y + 1, z), (w, 2.05, .6), ry)
def pia(x, z, ry, y): q = loc(x, z, ry, y); r = (0, ry, 0); por("branco", aplica(torno([(0, -.12), (.1, -.11), (.22, -.03), (.26, 0), (.23, 0), (.17, -.05), (0, -.08)], 20), esc=(1, 1, .8)), q(0, .82, .2), r); gira("branco", [(.06, 0), (.08, .02), (.05, .3), (.06, .74)], q(0, 0, .16), 12); por("inox", cano([q(0, .84, .03), q(0, .93, .04), q(0, .92, .14)], .011, 6)); por("inox", quadro(.42, .56), q(0, 1.45, .012), r); por("madeira_escura", cano([q(a, b, .015) for a, b in arred(-.22, 1.16, .22, 1.74, .03, 3)], .013, 6, True)); chz = q(0, 1.2, .003); por("azulejo", caixa(.9, 1.3, .012, 0), chz, r, divide=PASSO); sol((x, y + .4, z), (.4, .8, .4), ry)
def tv(x, y, z, ry, ligada=True): q = loc(x, z, ry, y); r = (0, ry, 0); por("madeira_escura", caixa(.62, .46, .4, .035, 3), q(0, .23, 0), r); por("preto", placa(arred(-.27, .03, .17, .43, .05, 5), .02, ch=.008), q(0, 0, .2), r); por("luz_fria" if ligada == 2 else "tela_tv" if ligada else "preto", quadro(.38, .32), q(-.05, .23, .213), r); [por("inox", aplica(torno([(0, 0), (.02, 0), (.018, .02), (0, .022)], 10), r=(90, 0, 0)), q(.235, .34 - i * .08, .2), r) for i in range(2)]; [tubo("inox", [q(0, .46, 0), q(l * .22, .82, -.05)], .003, 4) for l in (-1, 1)]
def radiador(x, y, z): pass
def tapete(x0, x1, z0, z1, y, mat="carpete_v"): chapa(x0, x1, z0, z1, y + .011, mat)
def quarto(k, x0, x1, e, z0=-7.6, z1=FU, piso_="taco_g"):
    y, f = NV[k]; chapa(x0, x1, z0, z1, f, "teto", False); chapa(x0, x1, z0, z1, y, piso_); sol(((x0 + x1) / 2, y - .15, (z0 + z1) / 2), (x1 - x0 + .2, .3, z1 - z0 + .1))
def cortina(c, k, abre=(.35, .35), mat="lencol"):
    y = NV[k][0]; tubo("latao", [(c - .95, y + 2.62, -.28), (c + .95, y + 2.62, -.28)], .014, 6)
    for l, w in ((-1, abre[0]), (1, abre[1])):
        if w <= 0: continue
        n = 8; a = c + l * .9; V = [(a - l * w * i / n, yy, -.29 + .03 * (-1) ** i) for yy in (y + 2.6, y + 1.7, y + .6, y + .3) for i in range(n + 1)]; por(mat, dois_lados(np.array(V), [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(3) for i in range(n)]))
def lampada(x, z, k, acesa=True, desce=.6): f = NV[k][1]; tubo("preto", [(x, f, z), (x, f - desce, z)], .006, 5); gira("ferro", [(0, 0), (.02, 0), (.022, .06), (0, .07)], (x, f - desce - .03, z), 8); por("luz_lampada" if acesa else "branco", esfera(.04, 10, 7, 1.2), (x, f - desce - .07, z))
def papeis(x0, x1, z0, z1, y, n): [jornal(x0 + sorte() * (x1 - x0), z0 + sorte() * (z1 - z0), sorte() * 360, y + .016) for _ in range(n)]

# ------------------------------------------------ primeiro andar: so um corredor curto e o quarto 12
v1 = [(-7.0, -4.5, 0, 2.6), (-3.9, -1.4, 0, 2.6), (.1, 1.22, 0, 2.15), (2.6, 4.6, 0, 2.4)]
corredor("1", -9.0, 10.0, v1, []); y = NV["1"][0]
pz(-9.1, -10.1, -7.7, "1", (), None, "1"); pz(10.1, -10.1, -7.7, "1", (), "1", None)
for a, b, c, d in v1: batente(((a + b) / 2, -10.1), b - a, d, y=y, e=.13 if b - a > 1.3 else .09)
for x, n_ in ((-7.6, "11"), (-3.4, "13"), (1.5, "15"), (6.2, "17"), (9.0, "19")): porta_fixa(x, -7.8, y, 180, n_, luz_=n_ == "17")
porta_fixa(7.9, -10.0, y, 0, "14"); fig("marinha", (6.2, y + 1.75, -9.985), .72, .54, (0, 0, 2), borda="latao"); fig("marinha", (-.7, y + 1.75, -9.985), .6, .45, (0, 0, -3), borda="latao"); plaqueta("12", 1.42, y + 1.7, -9.99, 0)
for x in (-6.0, 3.6, 8.6): luz_corredor(x, "1", x != -6.0)
escotilha(10.0, y + 1.6, -8.9, -90, .4); escotilha(-9.0, y + 1.6, -8.9, 90, .4)
quarto("1", -1.2, 2.0, "1", -15.0, -10.2); px(-15.1, -1.3, 2.1, "1", (), "1", None); pz(-1.28, -15.1, -10.2, "1", (), None, "1", .16, False); pz(2.08, -15.1, -10.2, "1", (), "1", None, .16, False); px(-10.21, -1.2, 2.0, "1", [(.1, 1.22, 0, 2.15)], None, "1", .02, False)
cama(-.45, -13.9, 0, y, "colcha", False); criado(.55, -14.75, 0, y); abajur(.55, y + .615, -14.75, False); cx("madeira", (1.72, y + .3, -12.4), (.5, .6, .8), .012); sol((1.72, y + .3, -12.4), (.5, .6, .8)); tv(1.7, y + .6, -12.4, -90, 1); lampada(.5, -12.0, "1", False); papeis(-.9, 1.2, -12.6, -10.6, y, 3); [lata_bebida(-.9 + .7 * sorte(), -11.6 + sorte(), y, True) for _ in range(5)]
[por("caroco", esfera(.02, 6, 4), (.42 + i * .03, y + .63, -14.62 + .02 * i)) for i in range(4)]

# ------------------------------------------------ segundo andar: corredor barrado, quartos que se ligam
v2 = [(-7.0, -4.5, 0, 2.6), (-3.9, -1.4, 0, 2.6), (.1, 1.22, 0, 2.15), (2.6, 4.6, 0, 2.4), (6.2, 7.32, 0, 2.15), (10.8, 11.92, 0, 2.15), (13.2, 14.32, 0, 2.15)]; s2 = [(.9, 2.02, 0, 2.15), (13.5, 14.62, 0, 2.15)]
corredor("2", -XE, XE, v2, s2); y = NV["2"][0]
pz(-16.0, -10.2, -7.6, "2", (), None, "2", .3, False); pz(16.0, -17.2, 0, "2", (), "2", None, .3, False)
for L_, z in ((v2, -10.1), (s2, -7.7)):
    for a, b, c, d in L_: batente(((a + b) / 2, z), b - a, d, y=y, e=.13 if b - a > 1.3 else .09)
for x, n_ in ((-14.6, "2A"), (-11.6, "2B"), (-8.4, "20"), (-5.2, "26"), (-2.2, "25"), (6.6, "22"), (9.6, "2C")): porta_fixa(x, -7.8, y, 180, n_, luz_=n_ in ("20", "26"))
for x, n_ in ((-13.2, "29"), (-9.6, "2D")): porta_fixa(x, -10.0, y, 0, n_)
for t, x, z, r in (("27", 1.42, -9.99, 0), ("28", 7.55, -9.99, 0), ("23", 2.25, -7.81, 180), ("21", 13.25, -7.81, 180)): plaqueta(t, x, y + 1.7, z, r)
for x, a in ((-13.6, 0), (-7.6, 1), (-1.0, 1), (5.6, 1), (11.8, 1)): luz_corredor(x, "2", a)
escotilha(-15.84, y + 1.6, -8.9, 90, .4); escotilha(15.84, y + 1.6, -8.9, -90, .4)
# tapume na subida pro terceiro, no vao A
for i in range(6): cx("tabua_crua", (-5.75 + (sorte() - .5) * .1, y + .22 + i * .42, -10.02 + (i % 2) * .03), (2.7, .3, .035), .005, (0, 0, sorte() * 7 - 3.5))
cx("tabua_branca", (-5.75, y + 1.62, -9.97), (1.5, .5, .02), .006, (0, 0, -3)); por("vermelho", texto("SUBIDA INTERDITADA", "bebas", .17, .004, 0), (-5.75, y + 1.7, -9.955), (0, 0, -3)); por("preto", texto("use o elevador ou a fé", "yellowtail", .13, .004, 0), (-5.75, y + 1.5, -9.955), (0, 0, -3)); sol((-5.75, y + 1.4, -10.1), (2.6, 2.8, .16))
# barricada de movel no corredor
guarda_roupa(8.55, -9.35, 90, y, 1.2); cama(8.5, -8.35, 90, y, vira=True) if False else None
por("papelao", caixa(1.3, 1.9, .18, .06, 3), (9.15, y + 1.0, -8.5), (14, 78, 0)); por("lencol", caixa(1.2, 1.85, .16, .06, 3), (9.0, y + .98, -9.4), (-10, 96, 0)); cx("madeira_escura", (8.7, y + .5, -8.2), (1.0, .06, .5), .01, (0, 12, 62)); cx("madeira", (8.3, y + .9, -8.3), (.5, 1.8, .7), .015, (0, 6, 8)); sol((8.75, y + 1.6, -8.9), (1.3, 3.2, 2.2)); cx("tabua_crua", (8.0, y + 1.3, -8.9), (.04, .22, 2.3), .005, (12, 0, 0)); cx("tabua_crua", (9.5, y + 1.5, -8.9), (.04, .22, 2.3), .005, (-9, 0, 0)); cx("madeira", (8.6, y + 2.25, -9.0), (.9, .5, 1.3), .015, (0, 20, 0))
# 27: o vendedor
quarto("2", -1.2, 2.0, "2", -15.0, -10.2); px(-15.1, -1.3, 2.1, "2", (), "2", None); pz(-1.28, -15.1, -10.2, "2", (), None, "2", .16, False); pz(2.08, -15.1, -10.2, "2", (), "2", None, .16, False); px(-10.21, -1.2, 2.0, "2", [(.1, 1.22, 0, 2.15)], None, "2", .02, False)
cama(-.5, -14.0, 0, y, "colcha", True, 1.1); criado(.45, -14.75, 0, y); abajur(.45, y + .615, -14.75); lampada(.5, -12.2, "2")
for i, (a, b, n_) in enumerate(((1.6, -13.9, 9), (1.62, -13.4, 7), (1.6, -12.9, 10), (-.85, -12.1, 6), (-.8, -11.6, 8))):
    for j in range(n_): cx(("couro", "couro", "couro_verde")[i % 3], (a + .015 * sorte(), y + .025 + j * .052, b), (.24, .048, .32), .004, (0, sorte() * 9 - 4, 0)); cx("papel", (a + .015, y + .025 + j * .052, b), (.225, .038, .326), 0)
sol((1.62, y + .3, -13.4), (.4, .6, 1.4))
# 21, 22, 23: ligados por dentro
for a, b in ((0., 5.2), (5.4, 10.6), (10.8, XE)): quarto("2", a, b, "2")
pz(10.7, -7.7, 0, "2", [(-5.4, -4.28, 0, 2.15)], "2", "2"); pz(5.3, -7.7, 0, "2", [(-3.2, -2.08, 0, 2.15)], "2", "2"); pz(-.1, -7.7, 0, "2", (), None, "2"); batente((-4.84, 10.7), 1.12, 2.15, "z", y); batente((-2.64, 5.3), 1.12, 2.15, "z", y)
for a, b, L_ in ((0., 5.2, [(.9, 2.02, 0, 2.15)]), (5.4, 10.6, []), (10.8, XE, [(13.5, 14.62, 0, 2.15)])): px(-7.69, a, b, "2", L_, "2", None, .18, False)
# 21, familia que saiu correndo
cama(14.6, -1.5, 90, y, "colcha", False) if False else None; cama(14.85, -4.9, -90, y, "colcha", False); criado(15.5, -3.7, -90, y); abajur(15.5, y + .615, -3.7, True); cama(12.0, -1.5, 180, y, "lencol", False, .9); guarda_roupa(11.4, -6.9, 90, y, 1.3, aberto=True); mala(13.4, y, -3.1, 30); cx("lencol", (13.2, y + .03, -2.5), (.6, .05, .4), .02, (0, 40, 0)); cx("azul", (13.8, y + .03, -2.3), (.4, .05, .5), .02, (0, 10, 0)); cortina(12.2, "2", (.7, .2)); cortina(14.6, "2", (.4, .7)); tapete(12.2, 14.6, -4.4, -2.2, y); fig("marinha", (15.835, y + 1.8, -5.6), 1.0, .75, (0, -90, 0), borda="madeira_escura"); lampada(13.0, -3.9, "2", True, .5); papeis(11.4, 15, -7, -1, y, 5)
# 22, banho pingando, jogo de carta interrompido
cama(9.6, -6.6, 0, y, "colcha", False) if False else None; cama(8.55, -1.6, 180, y); criado(7.5, -.6, 180, y); abajur(7.5, y + .615, -.6, False); mesa_y = y
gira("madeira", [(0, .7), (.5, .7), (.51, .72), (.5, .74), (0, .74)], (8.4, y, -4.2), 24); gira("madeira_escura", [(.24, 0), (.25, .03), (.05, .07), (.04, .6), (.2, .7)], (8.4, y, -4.2), 14); sol((8.4, y + .37, -4.2), (.86, .74, .86))
for i in range(12): cx("papel", (8.4 + .3 * math.cos(i * 1.9), y + .744 + i * .0008, -4.2 + .28 * math.sin(i * 2.3)), (.06, .001, .09), 0, (0, i * 47, 0))
def cad(x, z, ry, yy, cai=False):
    global _cy; n0 = {k_: len(b[0]) for k_, b in baldes.items()}; s0 = len(SOL); cadeira_m(x, z, ry, cai=cai)
    for k_, b in baldes.items():
        for i in range(n0.get(k_, 0), len(b[0])): b[0][i] = b[0][i] + np.array([0, yy, 0])
    for s_ in SOL[s0:]: s_[1] += yy
cad(8.4, -5.0, 0, y); cad(9.3, -4.3, -80, y); cad(7.9, -3.0, 200, y, True); copo_lagoinha(8.6, -4.35, y + .745, "cafe"); gira("inox", [(0, 0), (.05, 0), (.06, .02), (0, .01)], (8.2, y + .745, -4.4), 12); guarda_roupa(10.3, -1.6, -90, y, 1.2); pia(6.2, -7.58, 0, y); cortina(6.9, "2", (.2, .75)); cortina(9.2, "2", (.75, .3)); lampada(8.4, -4.2, "2", True, .9); tv(10.2, y + .72, -6.8, -60, 2); cx("madeira", (10.2, y + .36, -6.8), (.7, .72, .5), .012, (0, -60, 0)); sol((10.2, y + .5, -6.8), (.7, 1.1, .5), -60); fig("folhinha", (5.415, y + 1.7, -5.6), .4, .6, (0, 90, 2)); papeis(5.8, 10, -7, -1, y, 5)
# 23, quarto de casal, espelho de parede
cama(2.6, -1.35, 180, y, "colcha", False); criado(1.6, -.5, 180, y); criado(3.65, -.5, 180, y); abajur(3.65, y + .615, -.5); abajur(1.6, y + .615, -.5, False); guarda_roupa(.4, -3.4, 90, y, 1.5); cortina(1.6, "2", (.5, .2)); cortina(3.9, "2", (.2, .6)); tapete(1.6, 3.8, -5.2, -2.9, y); mesinha_ = None; tv(4.75, y + .72, -6.6, -90, 0); cx("madeira", (4.8, y + .36, -6.6), (.5, .72, .8), .012); sol((4.8, y + .5, -6.6), (.5, 1.1, .8)); fig("marinha", (.015, y + 1.8, -5.4), 1.2, .9, (0, 90, 1), borda="latao"); lampada(2.6, -4.6, "2", False, .4); papeis(.5, 4.6, -7, -3, y, 4); cad(3.9, -5.9, 130, y, True)
# 28: o outro caminho, quarto de rouparia
quarto("2", 5.3, 12.2, "2", -15.5, -10.2, "granilite"); px(-15.6, 5.2, 12.3, "2", (), "esc", None); pz(12.3, -17.1, -10.2, "2", (), "esc", "esc", y1=11.5); pz(5.2, -15.6, -10.2, "2", (), None, "esc", .04, False); px(-10.21, 5.2, 12.2, "2", [(6.2, 7.32, 0, 2.15), (10.8, 11.92, 0, 2.15)], None, "esc", .02, False)
def prateleira(x, z, ry, y, w=2.0, cheia=True):
    q = loc(x, z, ry, y); [por("ferro", caixa(.035, 2.1, .035, 0), q(a, 1.05, b), (0, ry, 0)) for a in (-w / 2, w / 2) for b in (-.22, .22)]
    for h_ in (.15, .7, 1.25, 1.8):
        por("tabua_crua", caixa(w, .03, .5, .004), q(0, h_, 0), (0, ry, 0)); a = -w / 2 + .22
        while cheia and a < w / 2 - .15:
            if sorte() < .8: n_ = 1 + int(sorte() * 4); [por(("lencol", "lencol", "colcha", "papel")[int(sorte() * 4)], caixa(.38, .07, .4, .025, 2), q(a, h_ + .055 + i * .075, .01), (0, ry + sorte() * 8 - 4, 0)) for i in range(n_)]
            a += .44
    sol((x, y + 1.05, z), (w, 2.1, .5), ry)
prateleira(7.0, -15.15, 0, y, 2.6); prateleira(10.6, -15.15, 0, y, 2.4); prateleira(9.0, -12.2, 90, y, 1.7); prateleira(5.7, -12.6, 90, y, 2.0)
def carrinho_roupa(x, z, ry, y): q = loc(x, z, ry, y); por("lona", placa(arred(-.45, .25, .45, .95, .06, 4), .62, ch=.03, seg=2), q(0, 0, 0), (0, ry, 0)); por("ferro", cano([q(a, .97, b) for a, b in ((-.46, -.32), (.46, -.32), (.46, .32), (-.46, .32))], .016, 6, True)); [por("lencol", esfera(.2, 9, 6, .6), q(-.25 + i * .24, .98, .08 * (-1) ** i), (0, i * 50, 0)) for i in range(3)]; [por("borracha", aplica(torno([(0, -.02), (.06, -.02), (.06, .02), (0, .02)], 12), r=(90, 0, 0)), q(a, .06, b), (0, ry, 0)) for a in (-.38, .38) for b in (-.24, .24)]; [tubo("ferro", [q(a, .06, b), q(a, .3, b)], .012, 5) for a in (-.38, .38) for b in (-.24, .24)]; sol((x, y + .5, z), (.95, 1, .66), ry)
carrinho_roupa(11.2, -13.2, 70, y); carrinho_roupa(7.4, -13.4, 12, y); lampada(8.0, -11.4, "2", True, .3); lampada(10.6, -13.6, "2", True, .3)
for t in range(3): V = [(6.4, y + 2.35, -13.9 + t * .01), (11.6, y + 2.35, -13.9)]
tubo("ferro", [(5.4, y + 2.3, -14.1), (12.2, y + 2.3, -14.1)], .005, 4); [por("lencol", dois_lados(np.array([(x - .55, y + 2.3, -14.1), (x + .55, y + 2.3, -14.1), (x + .53, y + 1.2, -14.06), (x - .52, y + 1.25, -14.13)]), [[0, 1, 2, 3]])) for x in (8.7, 9.9)]
# escada de servico, do terceiro pro segundo
y3 = NV["3"][0]
for k in ("2", "3"): pz(16.0, -17.2, -10.1, k, (), "esc", None, .3, False, y0=NV[k][0], y1=NV[k][0] + (3.5 if k == "2" else 3.2)); px(-17.1, 12.2, 16, k, (), "esc", None, y0=NV[k][0], y1=NV[k][0] + (3.5 if k == "2" else 3.2)); pz(14.12, -15.4, -11.6, k, (), "esc", "esc", .2, y0=NV[k][0], y1=NV[k][0] + (3.5 if k == "2" else .95))
pz(12.3, -17.1, -10.2, "3", (), None, "esc", colide=True); pz(12.3, -10.6, -10.2, "2", (), None, "esc", y0=11.0, y1=11.5) if False else None; px(-10.21, 12.4, XE, "2", [(13.2, 14.32, 0, 2.15)], None, "esc", .02, False); px(-10.21, 12.4, XE, "3", [(13.2, 14.32, 0, 2.15)], None, "esc", .02, False)
def pat2(x0, x1, z0, z1, y): cx("granilite", ((x0 + x1) / 2, y - .1, (z0 + z1) / 2), (x1 - x0, .2, z1 - z0), .01, div=PASSO); chapa(x0, x1, z0, z1, y - .21, "desc_creme", False); sol(((x0 + x1) / 2, y - .15, (z0 + z1) / 2), (x1 - x0, .3, z1 - z0))
pat2(12.4, XE, -11.6, -10.2, y3); pat2(12.4, XE, -17.0, -15.4, 9.75); pat2(12.4, XE, -11.6, -10.2, 8.0); lance(12.4, 14.0, -11.6, y3, -15.4, 9.75, corrimao=(1, 0)); lance(14.24, XE, -11.6, 8.0, -15.4, 9.75, corrimao=(0, 1)); chapa(12.3, XE, -17, -10.2, NV["3"][1], "teto", False)
cx("ferro", (15.0, y3 + .95, -11.62), (1.75, .05, .05), .01); [tubo("ferro", [(14.3 + i * .22, y3, -11.62), (14.3 + i * .22, y3 + .95, -11.62)], .01, 5) for i in range(8)]; sol((15.0, y3 + .55, -11.62), (1.8, 1.1, .1))
# descida daqui pro primeiro: entupida de colchao
sol((13.2, 9.0, -11.75), (1.7, 2.0, .3)); por("preto", caixa(1.6, .02, 1.9, 0), (13.2, 7.35, -12.6)); [por(m_, caixa(1.35, 1.9, .17, .06, 3), p, r) for m_, p, r in (("papelao", (13.15, 8.7, -11.95), (12, 4, 5)), ("lencol", (13.3, 8.55, -12.2), (18, -6, -8)), ("papelao", (13.0, 8.3, -12.45), (30, 10, 3)))]; cx("madeira_escura", (13.5, 8.35, -11.72), (1.3, .5, .05), .01, (8, 0, 38)); cx("madeira", (12.8, 8.2, -11.7), (.5, .45, .4), .012, (0, 24, 10))
lampada(14.8, -10.9, "2", True, .35); lampada(14.0, -16.3, "3", True, 2.2); por("vermelho", texto("2", "bebas", .9, .006, 0), (15.0, 9.6, -10.23) if False else (12.9, 9.7, -10.225), (0, 180, 0)); por("branco", texto("SAÍDA", "bebas", .3, .006, 0), (15.835, 12.9, -13.0), (0, -90, 0))

# ------------------------------------------------ terceiro andar
v3 = [(2.6, 4.6, 0, 2.4), (13.2, 14.32, 0, 2.15)]; s3 = [(-11.5, -10.38, 0, 2.15), (.7, 4.7, 0, 2.6), (7.2, 8.32, 0, 2.15)]      # o vao largo e a sala de recreio, em frente ao elevador
corredor("3", -XE, XE, v3, s3, "carpete_m"); y = y3; pz(-16.0, -10.2, 0, "3", (), None, "3", .3, False); pz(16.0, -10.2, -7.6, "3", (), "3", None, .3, False)
for L_, z in ((v3, -10.1), (s3, -7.7)):
    for a, b, c, d in L_: batente(((a + b) / 2, z), b - a, d, y=y, e=.13 if b - a > 1.3 else .09)
for x, n_ in ((-14.4, "3A"), (-7.6, "33"), (-4.6, "35"), (-1.4, "36"), (10.0, "3C"), (12.2, "3D")): porta_fixa(x, -7.8, y, 180, n_)
for x, n_ in ((-12.8, "38"), (-9.6, "39"), (-1.0, "37"), (6.6, "3E"), (9.8, "3F")): porta_fixa(x, -10.0, y, 0, n_)
for t, x, z, r in (("34", -10.15, -7.81, 180), ("32", 8.55, -7.81, 180)): plaqueta(t, x, y + 1.7, z, r)
for i in range(6): cx("tabua_crua", (-5.2 + (sorte() - .5) * .1, y + .22 + i * .42, -9.97 + (i % 2) * .03), (2.6, .3, .035), .005, (0, 0, sorte() * 7 - 3.5))
for x, a in ((-13.4, 1), (-8.2, 0), (-3.0, 1), (3.6, 1), (8.4, 0), (13.7, 1)): luz_corredor(x, "3", a)
escotilha(-15.84, y + 1.6, -8.9, 90, .42); escotilha(15.84, y + 1.6, -8.9, -90, .42); cx("tabua_branca", (13.76, y + 2.4, -9.97), (1.5, .24, .03), .008); por("vermelho", texto("ESCADA DE SERVIÇO", "bebas", .17, .004, 0), (13.76, y + 2.39, -9.95))
for x, z in ((-6.4, -8.4), (.9, -9.5), (10.9, -8.4), (-2.6, -9.3)): goteira(x, y, z)
fig("marinha", (8.2, y + 1.7, -9.985), .8, .6, (0, 0, 7), borda="latao"); fig("marinha", (-7.2, y + 1.7, -9.985), .8, .6, (0, 0, -2), borda="latao"); papeis(-15, 15, -9.8, -8, y, 9); mala(5.6, y, -9.75, 0); carrinho_roupa(-13.0, -9.5, 5, y) if False else None
# pedaco de forro caido no meio do corredor
[cx("teto", (6.0 + sorte() * 1.6, y + .03 + sorte() * .05, -9.4 + sorte() * 1.2), (.2 + .4 * sorte(), .025, .2 + .3 * sorte()), .004, (sorte() * 16 - 8, sorte() * 180, sorte() * 16 - 8)) for _ in range(14)]; por("preto", placa([(.9, 0), (.6, .5), (0, .6), (-.5, .45), (-.95, .1), (-.7, -.4), (-.1, -.55), (.6, -.45)], .004, ch=0), (6.8, NV["3"][1] - .004, -8.9), (90, 0, 0)); [cx("caixote", (6.8 + d, NV["3"][1] + .0, -8.9), (.05, .05, 1.0), 0, (0, 10, 0)) for d in (-.4, 0, .4)]
# ------------------------------- 34
A0, A1 = -XE, -9.6; quarto("3", A0, A1, "3"); pz(-9.5, -7.7, 0, "3", (), "3", None); px(-7.69, A0, A1, "3", [(-11.5, -10.38, 0, 2.15)], "3", None, .18, False)
cama(-14.75, -5.6, 90, y, "colcha", True); criado(-15.55, -4.45, 90, y); abajur(-15.5, y + .615, -4.5, True); cortina(-14.1, "3", (.35, .3)); cortina(-11.3, "3", (.3, .5)); tapete(-14.6, -11.2, -4.0, -1.6, y)
# mesa junto da janela, telefone, dois cafes, acucar
cx("madeira", (-12.65, y + .74, -.75), (1.5, .045, .75), .015, seg=2); [cx("madeira_escura", (-12.65 + a, y + .36, -.75 + b), (.055, .72, .055), .006) for a in (-.68, .68) for b in (-.3, .3)]; cx("madeira_escura", (-12.65, y + .65, -.75), (1.36, .12, .64), .006); sol((-12.65, y + .38, -.75), (1.5, .76, .75)); cad(-12.2, -1.75, 170, y); cad(-13.5, -1.65, 200, y)
for x in (-12.95, -12.5):
    gira("branco", [(0, 0), (.045, 0), (.07, .012), (.066, .015), (0, .006)], (x, y + .765, -.62), 16); por("branco", torno([(0, .01), (.024, .01), (.036, .06), (.032, .06), (.02, .016)], 14, tampa=False), (x, y + .765, -.62)); por("cafe", torno([(0, .048), (.031, .048)], 12, tampa=False), (x, y + .765, -.62))
    for i in range(4): cx("papel", (x - .1 + .028 * i, y + .767, -.5 + .02 * (i % 2)), (.04, .002, .055), 0, (0, i * 41 + x * 90, 0)); cx("vermelho", (x - .1 + .028 * i, y + .7685, -.5 + .02 * (i % 2)), (.03, .001, .012), 0, (0, i * 41 + x * 90, 0))
TEL = (-12.05, y + .765, -.72); q = loc(TEL[0], TEL[2], 180, TEL[1]); por("preto", placa([(-.1, 0), (.1, 0), (.1, .03), (.045, .1), (-.045, .1), (-.09, .05)], .19, ch=.012, seg=2), q(0, 0, 0), (0, 270, 0)); por("branco", torno([(0, 0), (.055, 0), (.055, .006), (.02, .008), (0, .012)], 20), q(0, .06, .075), (50, 180, 0)); tubo("preto", [q(-.09, .02, -.05), q(-.2, .0, -.1), q(-.3, .0, .02), q(-.32, -.02, -.1)], .005, 4, suaviza=4)
# parede de fotos, folhinhas de 89 a 94 e barbante
FX_ = -9.62
def foto(k, x, yy, z, w, h_, ry, rz):
    u = (k % 4) / 4; v = (k // 4) / 2; por("branco", aplica(caixa(w + .03, h_ + .03, .004, 0), r=(0, 0, rz)), (x, yy, z), (0, ry, 0)); V, F, UV = aplica(quadro(w, h_), (0, 0, .0045), (0, 0, rz)); UV = [[(u + a / 4, v + b / 2) for a, b in UV[0]]]; por("fig_fotos", (V, F, UV), (x, yy, z), (0, ry, 0)); por("vermelho", esfera(.008, 6, 4), tuple(np.array((x, yy, z)) + rot(0, ry, 0) @ np.array((0, h_ / 2 - .005, .01))))
_rf = np.random.default_rng(34); PF = []
for l in range(5):
    for c in range(12):
        if _rf.random() < .14: continue
        k = int(_rf.integers(8)); gr_ = 1.25 if (l, c) in ((2, 5), (1, 8), (3, 3)) else 1.; p = (FX_, y + .8 + l * .36 + _rf.normal(0, .025), -6.75 + c * .46 + _rf.normal(0, .03)); PF.append(p); foto(k, *p, .34 * gr_, .255 * gr_, -90, _rf.normal(0, 4))
for i in range(0, len(PF) - 9, 7): a, b = PF[i], PF[i + 8]; tubo("vermelho", [(a[0] - .02, a[1] + .12, a[2]), (b[0] - .02, b[1] + .12, b[2])], .0035, 4)
for i in range(6): z = -6.1 + i * .0; xx = -15.835; zz = -3.55 + i * .5; fig("folhinha", (xx, y + 1.62, zz), .4, .58, (0, 90, (i * 37) % 5 - 2)); por("branco", caixa(.3, .13, .006, 0), (xx + .006, y + 2.0, zz), (0, 90, 0)); por("preto", texto(str(1989 + i), "bebas", .13, .003, 0, 1), (xx + .012, y + 1.995, zz), (0, 90, 0)); por("vermelho", cano([(xx + .012, y + 1.47 + .045 * math.sin(a), zz - .03 + .055 * math.cos(a)) for a in np.linspace(0, 6.28, 16, endpoint=False)], .005, 5, True))
guarda_roupa(-14.4, -7.25, 0, y, 1.3, aberto=True) if False else None; guarda_roupa(-13.0, -7.25, 0, y, 1.1); pia(-9.9, -1.2, -90, y) if False else None
gira("lata_cinza", [(0, 0), (.13, 0), (.16, .3), (.165, .3), (.15, .29), (.12, .02), (0, .02)], (-11.45, y, -1.0), 16); [por("papel", esfera(.045 + .015 * sorte(), 7, 5), (-11.45 + .1 * math.cos(i * 1.9), y + (.27 if i < 5 else .045), -1.0 + (.1 if i < 5 else .32) * math.sin(i * 1.9)), (i * 40, 0, 0)) for i in range(8)]
gira("latao", [(0, .5), (.05, .5), (.05, .46), (0, .3)], (-12.7, y + 2.6, -4.2), 10); lampada(-12.7, -4.2, "3", False, .3); cx("papel", (-15.42, y + .622, -4.3), (.15, .003, .21), 0, (0, 70, 0))
# ------------------------------- 32: forro no chao, chuva dentro
quarto("3", 5.4, 10.6, "3"); pz(5.3, -7.7, 0, "3", [(-3.4, -2.28, 0, 2.15)], "3", "3"); batente((-2.84, 5.3), 1.12, 2.15, "z", y); pz(10.7, -7.7, 0, "3", (), "3", None); px(-7.69, 5.4, 10.6, "3", [(7.2, 8.32, 0, 2.15)], "3", None, .18, False)
cama(9.4, -1.6, 180, y, vira=True); entulho(7.6, -3.6, 1.4, 1.2, 40, .22) if False else None
[cx(("teto", "caixote", "concreto")[i % 3], (7.9 + r_ent.normal(0, .8), y + .05 + sorte() * .16, -3.6 + r_ent.normal(0, .7)), (.15 + .45 * sorte(), .03 + .05 * sorte(), .15 + .4 * sorte()), .006, (sorte() * 40 - 20, sorte() * 180, sorte() * 40 - 20)) for i in range(46)]
por("preto", placa([(1.2, 0), (.9, .8), (0, 1.0), (-.9, .6), (-1.3, 0), (-.9, -.7), (-.1, -.95), (.8, -.7)], .004, ch=0), (7.9, NV["3"][1] - .005, -3.6), (90, 0, 0)); [cx("caixote", (7.9 + d, NV["3"][1] - .01, -3.6), (.07, .09, 1.9), 0, (6 * d, 4, 0)) for d in (-.7, -.1, .5)]; [cx("teto", (7.9 + a, NV["3"][1] - .28, -3.6 + b), (.5, .02, .6), 0, (rx, 0, rz)) for a, b, rx, rz in ((1.1, .2, 10, 60), (-.9, -.6, -50, -30), (.1, 1.0, 62, 8))]
guarda_roupa(10.2, -5.8, -90, y, 1.3); cad(6.2, -1.4, 160, y); cortina(6.9, "3", (.5, 0)); cortina(9.2, "3", (0, .4)); papeis(5.8, 10, -7, -1, y, 7); goteira(6.4, y, -4.6); fig("marinha", (5.415, y + 1.8, -5.0), 1.0, .75, (0, 90, -9), borda="madeira_escura")
# ------------------------------- sala de recreio, em frente ao elevador: o corredor respira aqui e da a volta pelo 32. Os moveis estao em hot_folga.py
quarto("3", -.4, 5.2, "3"); pz(-.4, -7.7, 0, "3", (), None, "3"); px(-7.69, -.3, 5.2, "3", [(.7, 4.7, 0, 2.6)], "3", None, .18, False)
