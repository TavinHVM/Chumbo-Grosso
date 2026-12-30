# ---------------------------------------------------------------- terreo: portaria, salao do cafe, copa e passagem de servico
YA, YB = NV["T"]
VN = [(-7.0, -4.5, 0, 2.6), (-3.9, -1.4, 0, 2.6), (2.6, 4.6, 0, 2.4), (5.5, 6.7, 0, 2.2)]
px(-10.1, -9.0, 7.0, "T", VN, "t", None); pz(-9.1, -10.2, 0, "T", (), None, "t"); pz(7.1, -13.2, 0, "T", [(-8.4, -2.4, 0, 3.3)], "t", "sal")
for a, b, c, d in VN: batente(((a + b) / 2, -10.1), b - a, d, e=.13)
batente((-5.4, 7.1), 6.0, 3.3, "z", e=.16); chapa(-9, 7, -10, 0, YB, "teto", False); chapa(7.2, XE, -13, 0, YB, "teto", False)
for x in (-3.6, 3.0): cx("creme", (x, YB - .14, -5), (.3, .28, 9.9), .03, seg=2, div=PASSO); coluna(x, -5.6, YB, .24, "creme")
for z in (-4.4, -8.8): cx("creme", (11.5, YB - .14, z), (8.6, .28, .3), .03, seg=2, div=PASSO)
def sanca(x0, x1, z0, z1, y, mat="creme"):
    P = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    for a, b in zip(P, P[1:] + P[:1]): friso(mat, a, b, [(0, y - .2), (.05, y - .19), (.06, y - .14), (.14, y - .05), (.14, y)], (), 1, 0)
sanca(-9, 7, -10, FU, YB); sanca(7.2, XE, -13, FU, YB)
# sereia de azulejo entre a escada e o elevador, com luz so pra ela
cx("creme", (.6, 1.95, -9.975), (2.8, 3.16, .05), .01); fig("sereia", (.6, 1.95, -9.945), 2.7, 3.06, borda="madeira_escura"); cx("latao", (.6, 3.66, -9.8), (1.3, .07, .09), .02, seg=2); [tubo("latao", [(.6 + d, 3.66, -9.98), (.6 + d, 3.72, -9.88), (.6 + d, 3.68, -9.8)], .012, 6) for d in (-.4, .4)]
cx("pastilha", (.6, .2, -9.75), (2.9, .4, .48), .02, seg=2, div=PASSO); cx("granilite", (.6, .42, -9.75), (3.0, .05, .54), .015, seg=2); sol((.6, .22, -9.75), (2.9, .44, .5))
for i in range(9): gira(("branco", "ocre_h", "papel")[i % 3], [(0, 0), (.05, .01), (.07, .03), (.03, .05), (0, .055)], (-.6 + i * .3 + .06 * sorte(), .445, -9.72 + .1 * sorte()), 9)
# balcao da portaria em L, com vao pra entrar por tras
def balcao(P, alt=1.08, frente="madeira_escura", tampo="madeira"):
    por(frente, varre(denso(P, .5), [(0, 0), (.02, 0), (.02, .12), (0, .14), (0, alt - .06), (.05, alt - .05), (.05, alt - .01)])); por("latao", varre(denso(P, .5), [(.02, .2), (.045, .21), (.045, .24), (.02, .25)]))
balcao([(-6.75, -5.9), (-6.75, -1.15), (-9.0, -1.15)][::-1]) if False else None
cx("madeira_escura", (-7.0, .52, -3.5), (.5, 1.04, 4.8), .015, div=PASSO); cx("madeira_escura", (-8.15, .52, -1.35), (1.8, 1.04, .5), .015, div=PASSO); cx("madeira", (-6.98, 1.07, -3.45), (.66, .06, 5.0), .025, seg=2, div=PASSO); cx("madeira", (-8.12, 1.07, -1.33), (1.78, .06, .66), .025, seg=2)
for z in np.arange(-5.6, -1.4, .62): por("madeira", placa(arred(-.26, .2, .26, .92, .03, 3), .02, [arred(-.2, .26, .2, .86, .02, 3)], ch=.006), (-6.74, 0, z + .3), (0, 90, 0))
tubo("latao", [(-6.62, .16, -5.85), (-6.62, .16, -1.2)], .022, 8); sol((-7.0, .55, -3.5), (.62, 1.1, 4.9)); sol((-8.1, .55, -1.35), (1.8, 1.1, .6))
# quadro de chaves na parede de tras
QZ = -3.6; cx("madeira", (-8.965, 1.95, QZ), (.05, 1.5, 2.5), .012, seg=2); cx("papel_t", (-8.945, 1.95, QZ), (.02, 1.34, 2.34), 0); cx("madeira_escura", (-8.86, 2.76, QZ), (.26, .07, 2.7), .015, seg=2)
def chave(x, y, z, num, pendura=True):
    por("latao", cano([(x, y + .02 * math.cos(a), z + .02 * math.sin(a)) for a in np.linspace(0, 2 * pi, 9, endpoint=False)], .004, 5, True)); cx("latao", (x, y - .055, z), (.006, .07, .009), .001); cx("latao", (x, y - .08, z + .008), (.005, .018, .014), 0); gira("latao", [(0, 0), (.018, .0), (.02, .015), (.02, .055), (.01, .07), (0, .072)], (x + .012, y - .1, z - .022), 9)
for r_ in range(4):
    cx("madeira_escura", (-8.92, 2.42 - r_ * .33, QZ), (.05, .02, 2.3), .003)
    for c_ in range(8):
        n_ = [f"{r_ + 1}{c_ + 1}", f"{r_ + 1}{c_ + 1}"][0]; z = QZ + 1.0 - c_ * .285; y = 2.33 - r_ * .33
        if r_ == 3: n_ = "0" + str(c_)
        por("branco", placa(arred(-.045, -.03, .045, .03, .012, 2), .006, ch=0), (-8.915, y + .15 - .045, z), (0, 90, 0)); por("preto", texto(n_, "bebas", .055, .002, 0, 1), (-8.911, y + .105, z), (0, 90, 0)); tubo("latao", [(-8.94, y + .03, z), (-8.89, y + .03, z), (-8.885, y + .045, z)], .005, 5)
        if n_ in ("12", "27", "34"): continue        # essas tres o jogo pendura
        if (r_ * 5 + c_ * 3) % 7 < 3 or r_ == 3: chave(-8.89, y + .01, z, n_)
KCH = {n_: (-8.87, 2.33 - (int(n_[0]) - 1) * .33, QZ + 1.0 - (int(n_[1]) - 1) * .285) for n_ in ("12", "27", "34")}
# em cima do balcao: livro de hospedes, radio, campainha, abajur, cinzeiro, fosforos
cx("couro", (-7.0, 1.115, -3.9), (.36, .03, .56), .006, (0, 4, 0)); [cx("papel", (-7.0, 1.137, -3.9 + d), (.32, .012, .255), .003, (0, 4, 0)) for d in (-.132, .132)]
for j in range(11): [cx("azul" if j % 4 else "preto", (-7.0 + .13 - j * .026, 1.1445, -3.9 + d + (sorte() - .5) * .03), (.004, .001, .16 + .05 * sorte()), 0, (0, 4, 0)) for d in (-.132, .132)]
tubo("preto", [(-6.86, 1.15, -4.0), (-6.96, 1.155, -3.86)], .006, 6)
def radio(x, y, z, ry): q = loc(x, z, ry, y); por("madeira", caixa(.44, .27, .17, .05, 4), q(0, .14, 0), (0, ry, 0)); por("couro", placa(arred(-.18, .05, .03, .23, .03, 3), .01, ch=.002), q(0, 0, .086), (0, ry, 0)); por("luz_relogio", placa(arred(.06, .14, .19, .22, .01, 2), .006, ch=0), q(0, 0, .087), (0, ry, 0)); [por("branco", aplica(torno([(0, 0), (.022, 0), (.02, .02), (0, .022)], 12), r=(90, 0, 0)), q(a, .09, .087), (0, ry, 0)) for a in (.09, .16)]; [por("madeira_escura", caixa(.004, .16, .004, 0), q(-.16 + i * .02, .14, .093), (0, ry, 0)) for i in range(9)]; tubo("inox", [q(.18, .27, -.05), q(.42, .62, -.09)], .003, 4)
radio(-7.05, 1.1, -2.35, 90)
gira("latao", [(0, 0), (.05, 0), (.05, .012), (.045, .02), (.03, .045), (0, .055)], (-6.86, 1.1, -4.6), 18); gira("inox", [(0, .055), (.006, .055), (.006, .066), (0, .068)], (-6.86, 1.1, -4.6), 8)
def abajur(x, y, z, aceso=True, cupula="lencol", k=1.): gira("latao", [(0, 0), (.08 * k, 0), (.085 * k, .012), (.03 * k, .03), (.02 * k, .1 * k), (.035 * k, .16 * k), (.015 * k, .22 * k), (.012 * k, .32 * k), (0, .32 * k)], (x, y, z), 14); V, F, UV = torno([(.17 * k, .26 * k), (.1 * k, .48 * k)], 20, tampa=False); por("luz_quente" if aceso else cupula, dois_lados(V, F, UV), (x, y, z)); [gira("latao", [(r_, h_), (r_ + .004, h_ + .004), (r_, h_ + .008)], (x, y, z), 20) for r_, h_ in ((.17 * k, .255 * k), (.1 * k, .475 * k))]
abajur(-7.05, 1.1, -5.35); gira("inox", [(0, 0), (.06, 0), (.07, .025), (.06, .025), (.05, .008), (0, .008)], (-6.9, 1.1, -3.2), 14)
for i, (a, b) in enumerate(((-6.85, -4.9), (-6.83, -4.98), (-6.9, -4.94))): cx("lata_azul", (a, 1.108 + i * .013, b), (.05, .012, .036), .002, (0, i * 31, 0))
fig("folhinha", (-8.985, 1.95, -5.6), .42, .62, (0, 90, 1)); relogio(-8.97, 2.95, QZ, .24, 90, (4, 52)); arquivo(-8.7, -.75, 90) if False else None; estante(-8.8, -6.3, 90, 1.0, 1.9, .34) if False else None
gira("couro", [(0, .44), (.2, .44), (.22, .47), (.19, .5), (0, .5)], (-7.95, 0, -2.75), 18); [tubo("madeira_escura", [(-7.95 + .15 * math.cos(a), .44, -2.75 + .15 * math.sin(a)), (-7.95 + .2 * math.cos(a), 0, -2.75 + .2 * math.sin(a))], .014, 6) for a in (.8, 2.4, 3.9, 5.5)]
# lista de precos e avisos
cx("madeira_escura", (-9.0 + .03, 1.9, -8.2), (.04, 1.1, .8), .01, seg=2); cx("preto", (-8.945, 1.9, -8.2), (.01, 1.0, .7), .002)
for i, t in enumerate(("DIÁRIA 18,00", "VISTA PRO MAR 20,00", "CAFÉ ATÉ AS 9", "TRAVADO PAGA MEIA", "FAVOR NÃO MERGULHAR")): por("creme", texto(t, "bebas", .085, .003, 0, 1), (-8.937, 2.25 - i * .17, -8.2), (0, 90, 0))
# poltronas, mesinha, palmeira de plastico, malas esquecidas, cinzeiro de pe
def poltrona_h(x, z, ry, mat="couro"):
    q = loc(x, z, ry); P = lambda t, a, b, c, ch=.05, rx=0: por(mat, caixa(*t, ch, 3), q(a, b, c), (rx, ry, 0))
    P((.62, .2, .62), 0, .34, .02); P((.7, .62, .18), 0, .62, -.36, rx=-12); [P((.16, .5, .72), l * .4, .36, -.02) for l in (-1, 1)]; [por("madeira_escura", torno([(.02, 0), (.03, .1), (0, .1)], 7), q(a, 0, b)) for a in (-.36, .36) for b in (-.32, .3)]; sol((x, .4, z), (.96, .8, .85), ry)
def sofa_h(x, z, ry, mat="couro", L=1.9):
    q = loc(x, z, ry); P = lambda t, a, b, c, ch=.05, rx=0: por(mat, caixa(*t, ch, 3), q(a, b, c), (rx, ry, 0)); n = 3
    [P((L / n - .02, .2, .64), -L / 2 + (i + .5) * L / n, .35, .03) for i in range(n)]; [P((L / n - .02, .56, .18), -L / 2 + (i + .5) * L / n, .66, -.36, .06, -12) for i in range(n)]; [P((.17, .52, .76), l * (L / 2 + .08), .36, -.02) for l in (-1, 1)]; por("madeira_escura", caixa(L, .14, .7, .01), q(0, .17, -.03), (0, ry, 0)); sol((x, .4, z), (L + .34, .8, .9), ry)
def mesinha(x, z, r=.42, h_=.45): gira("madeira", [(0, h_ - .03), (r, h_ - .03), (r + .01, h_ - .015), (r, h_), (0, h_)], (x, 0, z), 26); gira("madeira_escura", [(.22, 0), (.23, .03), (.05, .06), (.04, .2), (.06, h_ - .06), (.16, h_ - .03)], (x, 0, z), 14); sol((x, h_ / 2, z), (r * 1.6, h_, r * 1.6))
def palmeira(x, z, alt=1.9, y=0, seed=1, vaso="pastilha"):
    r = np.random.default_rng(seed); gira(vaso, [(0, 0), (.2, 0), (.26, .36), (.28, .36), (.28, .42), (.23, .42), (.22, .34), (0, .34)], (x, y, z), 16); gira("terra", [(0, .35), (.22, .35)], (x, y, z), 12); tr = suave([(x, y + .3, z), (x + .04, y + alt * .5, z + .03), (x - .02, y + alt * .72, z)], 5); por("palha", cano(tr, np.linspace(.05, .03, len(tr)), 8)); V, F = [], []
    for i in range(11):
        a = i * 2.4 + r.random() * .4; L = .75 + .3 * r.random(); d = np.array([math.cos(a), 0, math.sin(a)]); b = np.array(tr[-1]); p = suave([b, b + d * L * .4 + [0, .32, 0], b + d * L * .85 + [0, .12, 0], b + d * L * 1.1 + [0, -.28, 0]], 4); lat = np.cross(d, [0, 1, 0])
        for j in range(1, len(p)):
            w = .2 * math.sin(pi * min(j / len(p), .97)) + .03
            for l in (-1, 1): n = len(V); q0 = p[j]; V += [q0, q0 + (p[j] - p[j - 1]) * .55, q0 + lat * l * w + d * .08 + [0, -.08 - .05 * r.random(), 0]]; F.append([n, n + 1, n + 2] if l > 0 else [n + 1, n, n + 2])
        por("planta", cano(p, .007, 4))
    por("planta", dois_lados(np.array(V), F)); cil((x, y + .25, z), .26, .5)
sofa_h(-4.95, -.66, 180); poltrona_h(-3.05, -1.75, -72); poltrona_h(1.1, -2.7, -70) if False else None; mesinha(-4.75, -2.0); cx("papel", (-4.85, .46, -1.95), (.22, .012, .3), .002, (0, 20, 0)); cx("azul", (-4.65, .457, -2.1), (.2, .008, .28), .002, (0, -14, 0))
sofa_h(5.0, -9.4, 0, "couro_verde", 1.0) if False else None; poltrona_h(6.2, -1.0, 200, "couro_verde"); poltrona_h(4.4, -1.0, 170, "couro_verde"); mesinha(5.3, -.9, .3, .5); abajur(5.3, .5, -.9, False)
for x, z, a, s in ((-8.4, -9.4, 1.9, 1), (6.4, -8.95, 1.7, 2), (2.35, -.75, 2.1, 3), (-2.45, -.62, 1.8, 4)): palmeira(x, z, a, 0, s)
def mala(x, y, z, ry, t=(.62, .42, .18), mat="couro"): q = loc(x, z, ry, y); por(mat, caixa(*t, .03, 2), q(0, t[1] / 2, 0), (0, ry, 0)); por("latao", cano([q(-.08, t[1], 0), q(-.07, t[1] + .05, 0), q(.07, t[1] + .05, 0), q(.08, t[1], 0)], .011, 6)); [por("latao", caixa(.05, .05, .01, .003), q(l * t[0] * .3, t[1] * .8, t[2] / 2), (0, ry, 0)) for l in (-1, 1)]
mala(-4.3, 0, -9.2, 8) if False else None; mala(2.0, 0, -9.55, 4); mala(2.1, 0, -9.3, 14, (.5, .34, .16), "couro_verde"); mala(1.95, .42, -9.55, 8, (.44, .3, .16), "papelao")
gira("latao", [(0, 0), (.13, 0), (.13, .02), (.02, .04), (.016, .55), (.1, .58), (.11, .63), (.09, .63), (.08, .6), (0, .6)], (-3.72, 0, -1.0), 16)
# tapete da entrada e passadeira ate o elevador
chapa(-1.2, 1.2, -9.4, -.4, .012, "carpete_v"); chapa(1.2, 4.6, -9.95, -7.6, .011, "carpete_v")
# aquario vazio com um barquinho
q_ = (-3.2, -9.6)
fig("marinha", (6.985, 2.2, -1.25), 1.5, 1.05, (0, -90, 0), borda="madeira_escura"); fig("marinha", (-8.985, 2.35, -9.2), .9, .66, (0, 90, 2), borda="latao") if False else None
# aviso em cima dos vaos
for t, x, w in (("ESCADA", -5.75, 1.0), ("PISCINA", -2.65, 1.1), ("ELEVADOR", 3.6, 1.3), ("SERVIÇO", 6.1, .95)): cx("lata_azul", (x, 2.98 if x < 5 else 2.6, -9.96), (w, .26, .05), .012, seg=2); por("creme", texto(t, "bebas", .2, .01, 0), (x, 2.98 if x < 5 else 2.6, -9.93))
# lustre em leme de navio
def leme(x, z, y, alto, r=.62, acesos=(0, 2, 4)):
    tubo("ferro", [(x, y, z), (x, alto, z)], .012, 6); por("madeira", cano([(x + r * math.cos(a), y, z + r * math.sin(a)) for a in np.linspace(0, 2 * pi, 28, endpoint=False)], .032, 7, True)); gira("latao", [(0, -.06), (.09, -.05), (.1, .04), (0, .08)], (x, y, z), 14)
    for i in range(6): a = i * pi / 3; tubo("madeira", [(x, y, z), (x + (r + .2) * math.cos(a), y, z + (r + .2) * math.sin(a))], .018, 6); p = (x + r * math.cos(a), y - .06, z + r * math.sin(a)); gira("latao", [(0, .02), (.04, .02), (.045, -.02), (0, -.02)], p, 10); por("luz_globo" if i in acesos else "branco", esfera(.065, 12, 8), (p[0], p[1] - .07, p[2]))
leme(-.3, -5.4, 3.15, YB); leme(9.6, -3.4, 3.2, YB, .55, (0, 1, 2, 3, 4, 5)) if False else None

# ------------------------------------------------ salao do cafe
px(-13.1, 7.1, 16, "T", [(8.6, 10.2, 0, 2.3), (11.4, 14.4, 1.08, 2.3)], "sal", "cop"); batente((9.4, -13.1), 1.6, 2.3); batente((12.9, -13.1), 3.0, 1.22, y=1.08)
pz(16.0, -13.2, 0, "T", (), "sal", None, .3, True) ; cx("inox", (12.9, 1.06, -13.05), (3.1, .05, .6), .015, seg=2)
def mesa_cafe(x, z, ry=0, toalha="papel", posta=True, tomb=False):
    gira("ferro", [(0, 0), (.24, 0), (.24, .02), (.05, .05), (.03, .1), (.03, .7), (0, .7)], (x, 0, z), 14); por("madeira", caixa(.8, .03, .8, .01), (x, .725, z), (0, ry, 0))
    P = arred(-.42, -.42, .42, .42, .03, 2); n = len(P); r_ = [(p[0] * (1 + .03 * math.sin(i * 2.1)), .5 + .03 * math.sin(i * 1.3), p[1] * (1 + .03 * math.cos(i * 1.7))) for i, p in enumerate(P)]; Vs = np.array([(p[0], .745, p[1]) for p in P] + r_); por(toalha, caixa(.84, .008, .84, 0), (x, .747, z), (0, ry, 0), divide=.3); por(toalha, dois_lados(Vs, [[i, (i + 1) % n, n + (i + 1) % n, n + i][::-1] for i in range(n)]), (x, 0, z), (0, ry, 0)); sol((x, .38, z), (.78, .76, .78), ry)
    if posta:
        q = loc(x, z, ry, .748)
        for l in (-1, 1): por("branco", torno([(0, 0), (.05, 0), (.075, .012), (.07, .014), (0, .006)], 14), q(l * .22, 0, .05)); por("branco", torno([(.02, .008), (.03, .012), (.038, .055), (.034, .055), (.027, .014)], 12), q(l * .22, 0, .05))
        por("inox", caixa(.1, .12, .07, .008), q(0, .06, -.18), (0, ry, 0)); por("papel", caixa(.085, .09, .072, .002), q(0, .08, -.18), (0, ry, 0)); por("branco", torno([(0, 0), (.035, 0), (.035, .06), (.02, .08), (0, .085)], 12), q(.08, 0, -.12))
def cadeira_m(x, z, ry, mat="madeira", cai=False):
    q = loc(x, z, ry); r = (0, ry, 0)
    if cai: M = rot(0, ry, 0) @ rot(-90, 0, 0); q = lambda a, b, c: tuple(np.array((x, .02, z)) + M @ np.array((a, b, c)) + np.array((0, .25, 0))); r = None
    pr = lambda t, a, b, c, ch=.006: por(mat, aplica(caixa(*t, ch), (a, b, c)), (x, .27 if cai else 0, z), r or (-90, ry, 0))
    pr((.42, .035, .42), 0, .45, 0, .012); [pr((.036, .45, .036), a, .225, b) for a in (-.18, .18) for b in (-.18, .18)]; [pr((.036, .5, .032), a, .7, -.19) for a in (-.18, .18)]; pr((.4, .1, .025), 0, .9, -.19); pr((.36, .05, .02), 0, .68, -.19); [pr((.32, .025, .02), 0, .22, b) for b in (-.18, .18)]
    if not cai: sol((x, .4, z), (.4, .8, .4), ry)
MS = [(9.0, -2.3, 4), (11.6, -2.0, -6), (14.2, -2.4, 2), (9.1, -5.6, 0), (14.3, -5.8, 8), (9.2, -9.0, -4), (11.9, -9.2, 5)]
for i, (x, z, r_) in enumerate(MS):
    mesa_cafe(x, z, r_, "lencol", i % 3 != 2)
    for j, a in enumerate((0, 90, 180, 270)):
        if (i * 3 + j) % 5 == 2: continue
        d = .62 + .1 * sorte(); cadeira_m(x + d * math.sin(math.radians(a + r_)), z + d * math.cos(math.radians(a + r_)), a + 180 + r_ + sorte() * 20 - 10)
cadeira_m(11.0, -7.0, 40, cai=True); cadeira_m(12.9, -11.6, 200, cai=True)
# vitrine do Comendador, encostada na parede leste: a Thompson o jogo poe, a vidraca tambem
VX, VZ_ = 15.4, -7.6
cx("madeira_escura", (VX, .42, VZ_), (.8, .84, 2.0), .02, seg=2, div=PASSO); cx("madeira_escura", (VX + .36, 1.6, VZ_), (.06, 1.55, 2.0), .01); cx("couro", (VX + .32, 1.58, VZ_), (.02, 1.4, 1.84), 0); cx("madeira_escura", (VX, 2.4, VZ_), (.84, .1, 2.08), .03, seg=2); [cx("madeira_escura", (VX + a, 1.6, VZ_ + b), (.05, 1.56, .05), .008) for a in (-.36, .34) for b in (-.97, .97)]; cx("feltro", (VX, .85, VZ_), (.72, .02, 1.9), 0); sol((VX, .42, VZ_), (.8, .84, 2.0)); sol((VX, 2.0, VZ_ - 1), (.7, .8, .06)) if False else None
cx("latao", (VX - .405, .62, VZ_), (.02, .16, .9), .004); por("preto", texto("COMENDADOR ALOÍSIO FRAGA\nMONTE CASTELO  1945", "bebas", .06, .003, 0, 1), (VX - .418, .62, VZ_), (0, -90, 0))
fig("quadro", (VX + .3, 1.95, VZ_ + .55), .42, .52, (0, -90, 0), borda="latao"); gira("latao", [(0, 0), (.035, 0), (.035, .006), (0, .007)], (VX + .29, 1.75, VZ_ - .5), 18, (0, 0, 90)); cx("vermelho", (VX + .295, 1.86, VZ_ - .5), (.006, .16, .05), 0); cx("verde", (VX + .29, 1.86, VZ_ - .5), (.006, .16, .016), 0)
gira("couro_verde", [(0, .13), (.08, .125), (.12, .07), (.125, .01), (.15, 0), (.145, .012), (.118, .02), (.11, .07), (0, .118)], (VX + .02, .86, VZ_ + .68), 20)   # capacete
# bufe com garrafa termica, buque de plastico, toca-discos; retrato de Santos
cx("madeira", (12.2, .46, -12.6), (3.6, .92, .55), .02, seg=2, div=PASSO) if False else None
cx("madeira", (15.45, .46, -11.4), (.6, .92, 2.4), .02, seg=2, div=PASSO); sol((15.45, .46, -11.4), (.6, .92, 2.4)); [por("madeira_escura", placa(arred(-.33, .1, .33, .82, .02, 2), .02, [arred(-.27, .16, .27, .76, .02, 2)], ch=.005), (15.145, 0, -12.2 + i * .78), (0, -90, 0)) for i in range(3)]
for i in range(5): gira("branco", [(0, 0), (.05, 0), (.09, .014), (.085, .018), (0, .006)], (15.4, .925 + i * .012, -12.2), 16)
for i in range(8): copo_lagoinha(15.3 + .09 * (i % 2), -11.8 + i * .09, .925)
gira("inox", [(0, 0), (.13, 0), (.135, .03), (.12, .3), (.05, .36), (0, .38)], (15.45, .925, -10.7), 18); fig("marinha", (15.835, 2.3, -11.4), 1.7, 1.2, (0, -90, 0), borda="madeira_escura"); fig("marinha", (15.835, 2.3, -3.6), 1.5, 1.05, (0, -90, -2), borda="madeira_escura")
palmeira(7.7, -12.3, 1.9, 0, 6); palmeira(15.2, -.8, 2.1, 0, 7); palmeira(7.75, -.75, 1.7, 0, 8)
for x, z, ac in ((10.2, -4.4, 1), (13.2, -4.4, 0), (10.2, -8.8, 1), (13.2, -8.8, 1)): gira("latao", [(0, .5), (.05, .5), (.05, .46), (.012, .44), (.012, .1), (.05, .08), (.06, .02), (0, .02)], (x, YB - .78, z), 12); por("luz_globo" if ac else "branco", esfera(.14, 16, 10), (x, YB - .84, z))
for x0, x1 in ((8.2, 11.2), (12.2, 15.2), (3.4, 6.2), (-6.4, -3.4)):    # cortina de renda pesada, meio aberta, e caixilho
    caixilho(x0, x1, .9, 3.2, .02, 3, 3, "ferro")
    for l, w in ((-1, .55), (1, .42)):
        a = x0 - .12 if l < 0 else x1 + .12; n = 9; V = [(a - l * w * k / n, y, -.3 + .035 * (-1) ** k) for y in (3.4, 2.3, 1.2, .5) for k in range(n + 1)]; F = [[j * (n + 1) + k, j * (n + 1) + k + 1, (j + 1) * (n + 1) + k + 1, (j + 1) * (n + 1) + k] for j in range(3) for k in range(n)]; por("lencol" if x0 > 7 else "colcha", dois_lados(np.array(V), F))
    tubo("latao", [(x0 - .3, 3.42, -.28), (x1 + .3, 3.42, -.28)], .018, 7)
for x, y, z, t, r in ((11.5, 3.5, -12.985, "BOM DIA, VERANISTA", 0),): por("azul", texto(t, "yellowtail", .55, .012, .002), (x, y, z), (0, r, 0))

# ------------------------------------------------ passagem de servico e copa
pz(5.1, -16.2, -13.3, "T", (), None, "ser"); pz(5.12, -13.3, -10.2, "T", (), None, "ser", .16, False); pz(7.1, -16.2, -13.2, "T", [(-15.4, -14.28, 0, 2.15)], "ser", "cop"); pz(7.02, -13.2, -10.2, "T", (), "ser", None, .04, False); px(-16.1, 5.0, 7.2, "T", (), "ser", None); batente((-14.84, 7.1), 1.12, 2.15, "z"); chapa(5.2, 7.0, -16, -10.2, 3.0, "teto", False); px(-10.21, 5.2, 7.0, "T", [(5.5, 6.7, 0, 2.2)], None, "ser", .02, False)
px(-19.6, 7.1, 16, "T", (), "cop", None); pz(7.1, -19.7, -16.1, "T", (), None, "cop"); pz(16.0, -19.7, -13.1, "T", (), "cop", None, .3); chapa(7.2, XE, -19.5, -13.2, 3.6, "teto", False); 
for a, b in ((-12.9, .0), (-11.5, .4)): gira("lata_cinza", [(0, 0), (.13, 0), (.14, .03), (.14, 1.1), (.1, 1.25), (.05, 1.3), (.05, 1.4), (0, 1.4)], (5.45, 0, a), 18); cil((5.45, .7, a), .16, 1.4)   # botijoes altos de gas
tubo("latao", [(5.45, 1.42, -12.9), (5.3, 1.7, -12.9), (5.24, 2.4, -13.2), (5.24, 2.4, -15.9), (7.3, 2.4, -15.95), (7.3, 2.4, -19.3), (10.4, 2.4, -19.4), (10.4, .9, -19.45)], .016, 6)
cx("tabua_crua", (6.75, .9, -11.8), (.32, .03, 1.5), .006); [cx("tabua_crua", (6.75, y, -11.8), (.32, .03, 1.5), .006) for y in (1.35, 1.8)]; [cx("ferro", (6.75 + a, .92, -11.8 + b), (.03, 1.84, .03), .004) for a in (-.14, .14) for b in (-.73, .73)]; sol((6.75, .9, -11.8), (.34, 1.8, 1.5)); [cx(("papelao", "lencol", "papelao")[i % 3], (6.75, y + .13, -12.3 + (i % 3) * .5), (.26, .22, .36), .01, (0, sorte() * 12 - 6, 0)) for i, y in enumerate((.92, .92, .92, 1.37, 1.37, 1.82))]
def fogao(x, z, ry=0):
    q = loc(x, z, ry); por("lata_branca", caixa(1.7, .84, .72, .02, 2), q(0, .44, 0), (0, ry, 0)); por("ferro", caixa(1.7, .04, .72, .008), q(0, .88, 0), (0, ry, 0)); por("lata_branca", caixa(1.7, .5, .04, .01), q(0, 1.12, -.34), (0, ry, 0))
    for i in range(4):
        for j in range(2): c = q(-.63 + i * .42, .905, -.17 + j * .34); gira("ferro", [(0, 0), (.05, 0), (.05, .015), (0, .018)], c, 12); [tubo("ferro", [(c[0] + .15 * math.cos(a), c[1] + .02, c[2] + .15 * math.sin(a)), (c[0] + .03 * math.cos(a), c[1] + .02, c[2] + .03 * math.sin(a))], .007, 4) for a in np.arange(0, 6.2, pi / 2)]
    for i in range(9): por("preto", aplica(torno([(0, 0), (.022, 0), (.018, .025), (0, .028)], 10), r=(90, 0, 0)), q(-.72 + i * .18, .8, .36), (0, ry, 0))
    [por("lata_branca", placa(arred(-.38, .12, .38, .7, .03, 3), .03, [arred(-.22, .32, .22, .56, .03, 3)], ch=.008), q(l * .42, 0, .37), (0, ry, 0)) for l in (-1, 1)]; [por("preto", quadro(.44, .24), q(l * .42, .44, .366), (0, ry, 0)) for l in (-1, 1)]; [por("inox", caixa(.6, .02, .03, .006), q(l * .42, .72, .41), (0, ry, 0)) for l in (-1, 1)]; sol((x, .5, z), (1.7, 1.0, .75), ry)
def panela(x, y, z, r, h_, mat="inox", tampa=True): gira(mat, [(0, 0), (r * .95, 0), (r, .02), (r, h_), (r + .012, h_ + .004), (r - .01, h_)] + ([(r * .6, h_ + .03), (0, h_ + .045)] if tampa else [(r - .012, .02), (0, .02)]), (x, y, z), 20); [tubo(mat, [(x + l * r, y + h_ * .8, z - .04), (x + l * (r + .05), y + h_ * .8, z), (x + l * r, y + h_ * .8, z + .04)], .007, 5) for l in (-1, 1)]
fogao(10.4, -19.08); fogao(12.2, -19.08); panela(9.75, .93, -19.2, .17, .24); panela(10.6, .93, -18.95, .13, .16, "aco"); panela(12.0, .93, -19.2, .2, .32); panela(12.75, .93, -18.95, .12, .1, "aco", False)
por("inox", placa([(-1.9, 0), (1.9, 0), (1.5, .55), (-1.5, .55)], .9, ch=.01), (11.3, 2.2, -19.02)); por("preto", caixa(3.6, .02, .8, 0), (11.3, 2.195, -19.0)); cx("inox", (11.3, 3.2, -19.2), (.6, 1.0, .5), .01)
cx("inox", (11.0, .87, -16.3), (3.4, .05, 1.1), .012, seg=2, div=PASSO); cx("inox", (11.0, .25, -16.3), (3.2, .03, 1.0), .006); [tubo("inox", [(11 + a, 0, -16.3 + b), (11 + a, .86, -16.3 + b)], .022, 8) for a in (-1.6, 0, 1.6) for b in (-.48, .48)]; sol((11.0, .45, -16.3), (3.4, .9, 1.1))
for i, (a, b) in enumerate(((10.0, .1), (10.16, -.16), (10.3, .12), (9.9, -.25))): por("planta", esfera(.12, 12, 8, 1.15), (a, 1.02, -16.3 + b), (20 * i, 40 * i, 0))      # cocos verdes
cx("madeira", (11.4, .91, -16.3), (.55, .04, .36), .01, (0, 8, 0)); gira("planta", [(0, 0), (.1, .02), (.13, .1), (.125, .1), (.095, .03), (0, .02)], (11.45, .93, -16.25), 14); gira("branco", [(.05, .035), (.09, .05), (.115, .1), (.105, .1)], (11.45, .93, -16.25), 14)
panela(12.2, .9, -16.5, .16, .22, "aco"); panela(10.7, .27, -16.3, .24, .3, "aco"); panela(11.6, .27, -16.2, .2, .24, "aco")
cx("inox", (14.9, .87, -18.9), (1.8, .06, 1.1), .012, seg=2); cx("inox", (14.9, .7, -18.9), (.9, .3, .6), .02); cx("preto", (14.9, .903, -18.9), (.8, .004, .5), 0); tubo("inox", [(14.9, .9, -19.35), (14.9, 1.3, -19.35), (14.9, 1.34, -19.1), (14.9, 1.24, -19.05)], .014, 7, suaviza=4); sol((14.9, .45, -18.9), (1.8, .9, 1.1)); [gira("branco", [(0, 0), (.06, 0), (.11, .016), (.105, .02), (0, .008)], (14.3, .9 + i * .014, -18.7), 16) for i in range(9)]
por("lata_branca", caixa(.95, 1.95, .8, .05, 3), (15.35, .98, -15.6), (0, -90, 0)); [cx("inox", (14.92, y, -15.25), (.03, .3, .03), .008) for y in (.9, 1.6)]; cx("ferro", (14.945, 1.25, -15.6), (.006, .015, .9), 0); sol((15.35, 1, -15.6), (.82, 2, .96))
cx("tabua_branca", (7.42, 1.9, -17.9), (.36, .8, 2.4), .012, seg=2, div=PASSO); cx("tabua_branca", (7.5, .45, -17.9), (.55, .9, 2.4), .012, seg=2, div=PASSO); sol((7.5, .45, -17.9), (.55, .9, 2.4)); cx("granilite", (7.5, .92, -17.9), (.6, .05, 2.45), .012, seg=2)
for i in range(4): cx("madeira_escura", (7.61, 1.9, -18.8 + i * .6), (.01, .7, .01), 0); por("latao", esfera(.012, 6, 5), (7.61, 1.66, -18.65 + i * .6))
# quadro de comandas perto do passa-prato
cx("papelao", (15.4, 1.75, -13.23), (.8, .9, .03), .006) if False else None; cx("madeira_escura", (10.8, 1.75, -13.23), (.9, 1.0, .04), .01, seg=2); cx("papelao", (10.8, 1.75, -13.255), (.8, .9, .02), .002)
for i in range(9): cx(("papel", "papel", "amarelo")[i % 3], (10.5 + (i % 4) * .2, 2.0 - (i // 4) * .26, -13.27), (.13, .2, .003), 0, (0, 0, sorte() * 10 - 5)); por("vermelho", esfera(.008, 6, 4), (10.5 + (i % 4) * .2, 2.08 - (i // 4) * .26, -13.274))
por("preto", texto("COMANDAS", "bebas", .1, .003, 0, 1), (10.8, 2.32, -13.21), (0, 180, 0))
tubo("ferro", [(9.2, 2.0, -16.3), (12.8, 2.0, -16.3)], .016, 7); [tubo("ferro", [(x, 2.0, -16.3), (x, 3.6, -16.3)], .01, 5) for x in (9.4, 12.6)]; [(tubo("ferro", [(x, 1.98, -16.3), (x, 1.85, -16.3)], .004, 4), por("aco", aplica(torno([(0, 0), (r_, 0), (r_, .05), (r_ - .01, .05), (0, .01)], 18), r=(90, 0, 0)), (x, 1.85 - r_, -16.3), (0, 90 * (i % 2), 0))) for i, (x, r_) in enumerate(((9.7, .13), (10.2, .16), (12.0, .11), (12.4, .15)))]
pendente(11.0, -15.4, 3.6, 2.35, "lata_branca"); pendente(8.6, -17.6, 3.6, 2.5, "lata_branca", False)
# chao: papel, bituca, jornal, balde
for a, b, c, d, n in ((-8, 6, -9, -.5, 9), (7.6, 15, -12.5, -1, 8), (7.6, 15, -18, -13.6, 5), (5.4, 6.6, -15.6, -10.5, 4)): [jornal(a + sorte() * (b - a), c + sorte() * (d - c), sorte() * 360) for _ in range(n)]
gira("lata_azul", [(0, .0), (.12, 0), (.15, .28), (.155, .28), (.145, .27), (.115, .02), (0, .02)], (6.5, 0, -8.0) if False else (2.2, 0, -6.6), 16)
