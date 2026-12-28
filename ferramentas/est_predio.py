# ---------------------------------------------------------------- Estacao: planta em metros, x pra direita, z pra frente (praca)
HH, HW, HP = 6.6, 3.9, 4.3      # pe-direito do saguao, das alas e da plataforma
def paredes(a, b, y1, esp, vaos=(), A="creme", B="creme", bar_a=None, bar_b=None, colide=True, y0=0.):
    """muro com barrado, roda-pe e friso dos dois lados"""
    def f(bar, cima):
        if bar is None: return [(None, cima)]
        return [(.16, "granilite"), (bar[0], bar[1]), (None, cima)]
    muro(a, b, y0, y1, esp, vaos, f(bar_a, A) if A else (), f(bar_b, B) if B else (), colide=colide)
    for bar, lado in ((bar_a, 1), (bar_b, -1)):
        if bar: friso("madeira_escura", a, b, [(0, bar[0] - .03), (.02, bar[0] - .025), (.032, bar[0]), (.03, bar[0] + .03), (.012, bar[0] + .045), (0, bar[0] + .05)], vaos, lado, esp); friso("granilite", a, b, [(.028, .0), (.028, .13), (.012, .16), (0, .16)], vaos, lado, esp)
def arcada(x0, x1, z, y0, y1, r, mat, esp, miolo=None):
    """preenche o canto quadrado do vao pra ele virar arco"""
    for l in (-1, 1):
        x = x0 if l < 0 else x1; c = [(0, 0)] + [(r - r * math.cos(a), -r + r * math.sin(a)) for a in np.linspace(pi / 2, 0, 9)]; c = [(-l * q[0], q[1]) for q in c]; por(mat, placa(c, esp - .006, ch=0), (x, y1, z))
BA = (1.35, "pastilha"); BO = (1.15, "tabua_verde")

# ------------------------------- saguao: x -7..7, z -11..0
PT = [(-4.6, -2.6), (-1.0, 1.0), (2.6, 4.6)]        # as tres portas da frente (e as tres da plataforma)
v_f = [(7 - b, 7 - a, 0, 3.1) for a, b in PT] + [(7 - b, 7 - a, 4.05, 6.1) for a, b in PT]
paredes((7, .2), (-7, .2), HH, .4, v_f, "desc_creme", None, BA); paredes((-7, -11.15), (7, -11.15), HH, .3, [(a + 7, b + 7, 0, 3.1) for a, b in PT], "desc_creme", None, BA)
# costas dessa parede, na plataforma
muro((-7, -11.15), (7, -11.15), 0, HP + .2, .3, [(a + 7, b + 7, 0, 3.1) for a, b in PT], (), [(.9, "granilite"), (None, "desc_branco")], colide=False)
v_o = [(6.7, 7.7, 0, 2.2)] + [(8.15 + .0 + i * 0, 8.15, 0, 0) for i in range(0)]
# parede oeste: porta da chefia em z -9.0..-8.0 e tres guiches em z -4.6..-.6
G = [(-4.5, -3.5), (-2.95, -1.95), (-1.4, -.4)]; vo = [(0 - b, 0 - a, 1.05, 2.25) for a, b in G] + [(7.9, 9.1, 0, 2.25)]      # u medido de z=0 pra tras
paredes((-7.15, 0), (-7.15, -11), HH, .3, vo, "desc_creme", None, BA); muro((-7.15, 0), (-7.15, -11), 0, HW, .3, vo, (), [(None, "desc_verde")], colide=False)
# parede leste: vao largo pra sala de espera
ve = [(3.4, 5.6, 0, 2.7)]; paredes((7.15, -11), (7.15, 0), HH, .3, [(11 - b, 11 - a, c, d) for a, b, c, d in ve], "desc_creme", None, BA); muro((7.15, -11), (7.15, 0), 0, HW, .3, [(11 - b, 11 - a, c, d) for a, b, c, d in ve], (), [(1.35, "pastilha"), (None, "desc_verde")], colide=False)
por("teto", caixa(14.4, .2, 11.6, 0), (0, HH + .1, -5.5), divide=PASSO); sol((0, HH + .1, -5.5), (14.4, .2, 11.6))
# vigas e sanca escalonada, bem deco
for z in (-3.0, -8.2): cx("creme", (0, HH - .2, z), (14, .4, .34), .03, seg=2, div=PASSO)
for x in (-3.6, 3.6): cx("creme", (x, HH - .17, -5.5), (.34, .34, 11), .03, seg=2, div=PASSO)
SG = [(-7, 0), (-7, -11), (7, -11), (7, 0), (-7, 0)]
for d, y in ((0, HH - .55), (.1, HH - .4), (.2, HH - .22)): P = denso(SG[::1], PASSO); por("creme", varre(P[:-1] if False else P, [(0, y - .1), (.09 + d, y - .08), (.1 + d, y - .04), (.1 + d, y + .13), (0, y + .15)]))
# colunas caneladas
def coluna(x, z, alt, r=.3, mat="creme"):
    gira("granilite", [(r + .14, 0), (r + .14, .22), (r + .1, .26), (r + .06, .28), (r + .06, .42), (r + .02, .46)], (x, 0, z), 24); k = 48; ys = np.linspace(.45, alt - .5, max(3, round(alt / PASSO))); V, F = [], []
    for y in ys: V += [(x + r * (1 - .05 * abs(math.sin(8 * a))) * math.cos(a), y, z + r * (1 - .05 * abs(math.sin(8 * a))) * math.sin(a)) for a in np.linspace(0, 2 * pi, k, endpoint=False)]
    for i in range(len(ys) - 1): F += [[i * k + (j + 1) % k, i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k] for j in range(k)]
    por(mat, (np.array(V), F, None)); por(mat, torno([(r, 0), (r + .05, .02), (r + .05, .08), (r + .01, .1), (r + .01, .16), (r + .1, .2), (r + .1, .28), (r + .18, .32), (r + .18, .5)], 24), (x, alt - .5, z)); cil((x, alt / 2, z), r + .03, alt)
for x in (-3.6, 3.6): coluna(x, -3.0, HH); coluna(x, -8.2, HH)
# galeria do fundo, com guarda-corpo de ferro e relogio no meio
GY = 3.55; cx("creme", (0, GY - .14, -9.75), (14, .28, 2.5), .02, div=PASSO); sol((0, GY - .14, -9.75), (14, .28, 2.5)); cx("taco_g", (0, GY + .006, -9.75), (13.9, .014, 2.4), 0, div=PASSO)
for k, (h_, t) in enumerate(((.42, .1), (.3, .16), (.16, .2))): cx("creme", (0, GY - .2 - k * .02, -8.5 + k * .04), (14, h_ - k * .06, .1), .03, seg=2, div=PASSO)
for x in np.arange(-6.9, 6.95, .23): tubo("ferro", [(x, GY, -8.62), (x, GY + .92, -8.62)], .011, 5)
for x in np.arange(-6.79, 6.8, .46): por("ferro", cano([(x + .105 * math.cos(a), GY + .5 + .16 * math.sin(a), -8.62) for a in np.linspace(0, 2 * pi, 14, endpoint=False)], .008, 5, True))
tubo("madeira", [(-7, GY + .96, -8.62), (7, GY + .96, -8.62)], .034, 9); tubo("ferro", [(-7, GY + .1, -8.62), (7, GY + .1, -8.62)], .014, 6); sol((0, GY + .5, -8.62), (14, .98, .05))
for x in (-6.2, 6.2): cx("madeira_escura", (x, GY + 1.05, -10.97), (.95, 2.1, .06), .01); cx("tabua_verde", (x, GY + 1.02, -10.93), (.82, 1.96, .05), .008)
# relogio grande da galeria, parado
def relogio(x, y, z, r, ry=0, h_=(10, 8), luz_=False):
    q = lambda a, b, c: tuple(np.array((x, y, z)) + rot(0, ry, 0) @ np.array((a, b, c))); g = lambda m_, pf, n=36, c=0: por(m_, torno(pf, n), q(0, 0, c), (90, ry, 0))
    g("ferro", [(0, 0), (r + .05, 0), (r + .07, .03), (r + .06, .08), (r + .01, .09), (r - .01, .05), (0, .05)]); g("luz_relogio" if luz_ else "branco", [(0, .052), (r - .01, .052)])
    for i in range(12):
        a = math.radians(i * 30); L = r * (.16 if i % 3 == 0 else .09); por("preto", caixa(r * (.05 if i % 3 == 0 else .03), L, .006, 0), q(math.sin(a) * (r * .86 - L / 2), math.cos(a) * (r * .86 - L / 2), .058), (0, ry, 0)) if i % 6 == 0 else por("preto", aplica(caixa(r * (.05 if i % 3 == 0 else .03), L, .006, 0), r=(0, 0, -i * 30)), q(math.sin(a) * (r * .86 - L / 2), math.cos(a) * (r * .86 - L / 2), .058), (0, ry, 0))
    for ang, L, w in ((h_[0] * 30 + h_[1] / 2, .5, .055), (h_[1] * 6, .76, .035)): a = math.radians(ang); por("preto", aplica(caixa(r * w, r * L, .008, .001), r=(0, 0, -ang)), q(math.sin(a) * r * L * .42, math.cos(a) * r * L * .42, .066), (0, ry, 0))
    g("preto", [(0, .06), (.05 * r, .06), (.05 * r, .078), (0, .08)], 12)
cx("creme", (0, GY + .42, -8.5), (1.7, 1.5, .16), .06, seg=2); relogio(0, GY + .48, -8.42, .58, 0, (2, 47))

# ------------------------------- frente da Estacao vista da praca
muro((7.4, .2), (-7.4, .2), 0, 8.2, .4, [(a + .4, b + .4, c, d) for a, b, c, d in v_f], (), [(.95, "granilite"), (None, "desc_branco")], colide=False)
sol((0, 7.4, .2), (14.8, 1.6, .4))
for a, b in PT: arcada(a, b, .2, 0, 6.1, .5, "desc_branco", .4); moldura("creme", [(a - .03, 4.02), (b + .03, 4.02), (b + .03, 5.6)] + [((a + b) / 2 + (1.03) * math.cos(t), 5.6 + .53 * math.sin(t)) for t in np.linspace(0, pi, 14)] + [(a - .03, 5.6)], .42, .05)
def caixilho(x0, x1, y0, y1, z, nx, ny, mat="ferro", vid=True, e=.03):
    for i in range(nx + 1): cx(mat, (x0 + (x1 - x0) * i / nx, (y0 + y1) / 2, z), (e, y1 - y0, e * 1.6), .006)
    for j in range(ny + 1): cx(mat, ((x0 + x1) / 2, y0 + (y1 - y0) * j / ny, z), (x1 - x0, e, e * 1.6), .006)
    if vid: por("vidro", quadro(x1 - x0, y1 - y0), ((x0 + x1) / 2, (y0 + y1) / 2, z))
for a, b in PT: caixilho(a, b, 4.05, 6.1, .2, 4, 4)
# volume central com quinas em degrau e nervuras verticais
for l in (-1, 1):
    for k in range(4): cx("creme", (l * (7.25 - k * .24), 4.4 + k * .3, .46 - k * .0), (.12, 7.6 + k * .1, .14 + k * .05), .04, seg=2, div=PASSO)
for x in (-6.1, -5.55, 5.55, 6.1): cx("creme", (x, 6.2, .44), (.16, 4.0, .1), .04, seg=2, div=PASSO)
for k in range(3): cx("creme", (0, 7.55 + k * .24, .44 + k * .03), (14.9 - k * .5, .09, .14 + k * .05), .035, seg=2, div=PASSO)
por("concreto", caixa(15, .16, 12.2, .04), (0, 8.24, -5.4), divide=1.2)
for l in (-1, 1): por("desc_branco", caixa(.3, 8.2 - HW, 11.4, .01), (l * 7.3, (8.2 + HW) / 2, -5.5), divide=PASSO)
por("desc_branco", caixa(14.8, 8.2 - HP, .3, .01), (0, (8.2 + HP) / 2, -11.2), divide=.8)
# torre do relogio
TX, TZ = 2.15, -1.6
def torre(w, d, y0, y1, mat, z): por(mat, caixa(w, y1 - y0, d, .05, 2), (0, (y0 + y1) / 2, z), divide=.8)
torre(5.2, 4.2, 8.2, 13.2, "desc_branco", TZ); torre(4.5, 3.6, 13.2, 14.1, "desc_branco", TZ); torre(3.7, 3.0, 14.1, 14.9, "creme", TZ); torre(2.6, 2.1, 14.9, 15.5, "creme", TZ)
tubo("ferro", [(0, 15.5, TZ), (0, 18.6, TZ)], .035, 6); por("luz_vermelha", esfera(.09, 8, 6), (0, 18.65, TZ))
for x in (-2.3, -1.9, 1.9, 2.3): cx("creme", (x, 10.4, TZ + 2.14), (.17, 5.2, .16), .05, seg=2, div=PASSO)
for k in range(5): cx("creme", (0, 12.72 + k * .11, TZ + 2.12), (3.4 - k * .3, .055, .1), .02, seg=2)
relogio(0, 11.55, TZ + 2.12, .95, 0, (2, 47), True); relogio(-2.62, 11.55, TZ, .95, -90, (2, 47), True); relogio(2.62, 11.55, TZ, .95, 90, (2, 47), True)
por("ferro", texto("GOIÂNIA", "bebas", 1.05, .1, .01), (0, 9.55, TZ + 2.16)); por("creme", texto("1950", "bebas", .42, .06, .008), (0, 8.72, TZ + 2.13))
# marquise de cantos redondos com frisos
MQ = [(-6.6, .4), (-6.6, 2.0)] + [(-6.6 + .9 - .9 * math.cos(a), 2.0 + .9 * math.sin(a)) for a in np.linspace(0, pi / 2, 9)][1:] + [(6.6 - .9 + .9 * math.sin(a), 2.0 + .9 * math.cos(a)) for a in np.linspace(0, pi / 2, 9)] + [(6.6, .4)]
por("creme", varre(denso(MQ, .6), [(-.4, 3.42), (-.02, 3.42), (0, 3.44), (0, 3.5), (-.03, 3.52), (-.03, 3.55), (0, 3.57), (0, 3.63), (-.03, 3.65), (-.03, 3.68), (.03, 3.7), (.04, 3.74), (.03, 3.78), (-.1, 3.8), (-.4, 3.8)]))
def chapa_h(P, y, e, mat, passo=.6): por(mat, grade(aplica(placa([(x, -z) for x, z in P], e, ch=0), r=(-90, 0, 0)), passo), (0, y, 0))
chapa_h(MQ, 3.47, .08, "teto"); chapa_h(MQ, 3.77, .04, "concreto"); sol((0, 3.6, 1.6), (13.2, .36, 2.5))
for x in (-5.4, 5.4): tubo("ferro", [(x, 3.8, 2.4), (x, 5.6, .42)], .02, 6)
por("ferro", texto("ESTAÇÃO  FERROVIÁRIA", "bebas", .44, .05, .006), (0, 4.02, 2.72)); [cx("ferro", (x, 3.84, 2.68), (.03, .16, .03), .004) for x in np.arange(-2, 2.1, .5)]
# folhas de porta: a do meio aberta, as laterais fechadas com tabua pregada
def folha(x, z, ry, w=.98, h_=3.05, mat="tabua_verde", g="fixo"):
    q = lambda a, b, c: tuple(np.array((x, 0, z)) + rot(0, ry, 0) @ np.array((a, b, c))); por(mat, placa([(0, .01), (w, .01), (w, h_), (0, h_)], .05, [arred(.14, 1.25, w - .14, h_ - .16, .02, 2)], ch=.004), q(0, 0, 0), (0, ry, 0), grupo=g)
    for l in (-1, 1): por(mat, placa(arred(.14, .2, w - .14, 1.08, .02, 2), .012, [arred(.2, .26, w - .2, 1.02, .02, 2)], ch=.004), q(0, 0, l * .03), (0, ry, 0), grupo=g); por("latao", cano([q(w - .07, .98, l * .03), q(w - .07, .98, l * .08), q(w - .07, 1.24, l * .08), q(w - .07, 1.24, l * .03)], .011, 6), grupo=g)
    for i in (1, 2): por(mat, caixa(.03, h_ - 1.42, .04, .004), q(.14 + (w - .28) * i / 3, (1.25 + h_ - .16) / 2, 0), (0, ry, 0), grupo=g)
    for j in (1, 2, 3): por(mat, caixa(w - .28, .03, .04, .004), q(w / 2, 1.25 + (h_ - 1.41) * j / 4, 0), (0, ry, 0), grupo=g)
folha(-1.0, .3, 100); folha(1.0, .3, 80); sol((-1.06, 1.5, .75), (.1, 3, .95)); sol((1.06, 1.5, .75), (.1, 3, .95))
for a, b in (PT[0], PT[2]):
    folha(a, .22, 0); folha(b, .22, 180); sol(((a + b) / 2, 1.5, .22), (2, 3.1, .1)); [cx("tabua_crua", ((a + b) / 2 + sorte() * .1, y, .3), (2.3, .19, .03), .004, (0, 0, sorte() * 12 - 6)) for y in (.8, 1.6, 2.4)]
for i, (a, b) in enumerate(PT):     # as da plataforma: corrente e tapume
    folha(a, -11.13, 0); folha(b, -11.13, 180); sol(((a + b) / 2, 1.5, -11.13), (2, 3.1, .1)); [cx("tabua_crua", ((a + b) / 2 + sorte() * .2 - .1, y, -11.04), (1.9 + sorte() * .5, .19, .03), .004, (0, 0, sorte() * 16 - 8)) for y in ((.7, 1.5, 2.3) if i != 1 else (2.35,))]
co = [(-.09 + .18 * (i % 2) * 0 + .16 * math.sin(i * .9), 1.1 + .1 * math.cos(i * 1.7), -11.0) for i in range(10)]
for i in range(16): a = i / 15; p = (-.14 + .28 * a, 1.12 - .16 * math.sin(a * pi), -11.0); por("aco", aplica(cano([(.022 * math.cos(t), .014 * math.sin(t), 0) for t in np.linspace(0, 2 * pi, 9, endpoint=False)], .005, 5, True), r=(0, 90 * (i % 2), 0)), p)
cx("latao", (0, .9, -10.99), (.06, .07, .03), .01, seg=2)

# ------------------------------- alas baixas
# oeste: bilheteria z -5..0 e chefia z -11..-5.3, x -14..-7.3
JN = [(a, a + 1.3, 1.1, 2.7) for a in (1.0, 3.0, 4.9)]
paredes((-7.3, .2), (-14, .2), HW, .4, JN, "desc_verde", None, (1.15, "tabua_verde")); muro((-7.3, .2), (-14.3, .2), 0, 5.0, .4, JN, (), [(.95, "granilite"), (None, "desc_branco")], colide=False)
paredes((-14.15, 0), (-14.15, -11), HW, .3, [(6.6, 8.0, 1.1, 2.6)], "desc_verde", "desc_branco", (1.15, "tabua_verde"))
paredes((-14, -5.15), (-7.3, -5.15), HW, .3, [(3.8, 5.0, 0, 2.2)], "desc_verde", "desc_verde", (1.15, "tabua_verde"), (1.15, "tabua_verde"))
paredes((-14, -11.15), (-7.0, -11.15), HW, .3, [(1.1, 2.3, 0, 2.25), (3.6, 5.4, 1.1, 2.5)], "desc_verde", "desc_branco", (1.15, "tabua_verde"), (.9, "granilite"))
por("teto", caixa(7, .12, 11.4, 0), (-10.65, HW + .04, -5.5), divide=PASSO); por("concreto", caixa(7.2, .1, 11.8, .02), (-10.7, 5.0, -5.4), divide=1.2); sol((-10.65, HW + .05, -5.5), (7, .12, 11.4)); por("desc_branco", caixa(.3, 1.1, 11.4, .01), (-14.15, 4.45, -5.5), divide=PASSO)
# leste: sala de espera x 7.3..13.5, z -8..0
paredes((13.5, .2), (7.3, .2), HW, .4, [(1.1, 2.4, 1.1, 2.7), (3.6, 4.9, 1.1, 2.7)], "desc_verde", None, BA); muro((13.8, .2), (7.3, .2), 0, 5.0, .4, [(1.4, 2.7, 1.1, 2.7), (3.9, 5.2, 1.1, 2.7)], (), [(.95, "granilite"), (None, "desc_branco")], colide=False)
paredes((13.65, -11), (13.65, .4), HW, .3, (), "desc_verde", None, BA); paredes((7.3, -8.15), (13.5, -8.15), HW, .3, [(4.4, 5.3, 0, 2.2)], "desc_verde", "desc_verde", BA)
por("teto", caixa(6.5, .12, 8.4, 0), (10.4, HW + .04, -4), divide=PASSO); sol((10.4, HW + .05, -4), (6.5, .12, 8.4)); por("concreto", caixa(6.8, .1, 11.8, .02), (10.5, 5.0, -5.4), divide=1.2)
porta_ = lambda x, z, ry, mat="tabua_verde", w=.88: (por(mat, caixa(w, 2.18, .05, .008), (x, 1.09, z), (0, ry, 0)), [por(mat, placa(arred(-w * .36, -h_ / 2, w * .36, h_ / 2, .02, 2), .02, [arred(-w * .29, -h_ / 2 + .06, w * .29, h_ / 2 - .06, .02, 2)], ch=.005), tuple(np.array((x, y, z)) + rot(0, ry, 0) @ np.array((0, 0, s * .03))), (0, ry, 0)) for y, h_ in ((.6, .85), (1.6, .9)) for s in (-1, 1)], por("latao", esfera(.03, 10, 6), tuple(np.array((x, 1.02, z)) + rot(0, ry, 0) @ np.array((w * .4, 0, .06)))))
porta_(12.15, -8.12, 0); sol((12.15, 1.1, -8.15), (.9, 2.2, .1)); por("branco", caixa(.5, .15, .014, .004), (12.15, 2.36, -7.985)); por("preto", texto("SENHORAS", "bebas", .1, .004, 0), (12.15, 2.36, -7.975))
# caixilhos das alas
for a, b, c, d in JN: caixilho(-7.3 - b, -7.3 - a, c, d, .2, 3, 3, "tabua_branca")
for a, b in ((11.1, 12.4), (8.6, 9.9)): caixilho(a, b, 1.1, 2.7, .2, 3, 3, "tabua_branca")
for a, b, c, d in ((-12.2 + .0 + 1.8, -8.6 , 1.1, 2.5),): caixilho(-10.4, -8.6, c, d, -11.15, 4, 3, "tabua_branca")
for i in range(2): cx("tabua_branca", (-14.15, 1.1 + 1.5 * i, -7.3), (.06, .04, 1.4), .006)
[cx("tabua_branca", (-14.15, 1.85, -6.6 - 1.4 * i / 3), (.05, 1.5, .03), .006) for i in range(4)]; por("vidro", quadro(1.4, 1.5), (-14.15, 1.85, -7.3), (0, 90, 0))
# frisos horizontais das alas por fora
for x0, x1 in ((-14.4, -7.4), (7.4, 13.8)):
    for y in (3.3, 3.5, 3.7, 4.75): cx("creme", ((x0 + x1) / 2, y, .45), (x1 - x0, .08, .12), .03, seg=2, div=PASSO)
    for y in (.98, 2.8): cx("creme", ((x0 + x1) / 2, y, .44), (x1 - x0, .1, .14), .03, seg=2, div=PASSO)

# ------------------------------- plataforma coberta: x -14.5..31, z -17..-11.3
PX0, PX1 = -14.5, 31.0
por("teto", caixa(PX1 - PX0, .16, 6.4, .02), ((PX0 + PX1) / 2, HP + .08, -14.3), divide=.7); sol(((PX0 + PX1) / 2, HP + .1, -14.3), (PX1 - PX0, .2, 6.4)); [cx("creme", ((PX0 + PX1) / 2, HP - .06 + k * .16, -17.42 - k * .03), (PX1 - PX0, .46 - k * .3, .12), .03, seg=2, div=.8) for k in range(2)]
for x in np.arange(-12, 30, 5.25):
    # pilar em Y, com misulas curvas dos dois lados
    coluna(x, -14.4, HP - .3, .2, "desc_verde"); mis = [(0, 0), (2.4, 0), (2.4, -.1)] + [(2.4 - 2.2 * math.sin(a), -.1 - .85 * (1 - math.cos(a))) for a in np.linspace(.1, pi / 2, 9)] + [(0, -.95)]
    for l in (-1, 1): por("creme", placa(mis, .2, ch=.02), (x, HP, -14.4), (0, 90 * l, 0))
    cx("creme", (x, HP - .12, -14.4), (.26, .24, 5.6), .02)
paredes((PX0 + .15, -11), (PX0 + .15, -17.4), HP, .3, (), None, "desc_branco", None, (.9, "granilite")) if False else muro((PX0 + .15, -17.4), (PX0 + .15, -11.2), 0, HP, .3, (), [(.9, "granilite"), (None, "desc_branco")], [(None, "desc_branco")])
muro((PX1 - .15, -11.2), (PX1 - .15, -17.4), 0, HP, .3, (), [(.9, "granilite"), (None, "desc_branco")], [(None, "desc_branco")])
# trecho entre a ala leste e o armazem
muro((7.0, -11.15), (13.8, -11.15), 0, 5.0, .3, [(2.0, 3.0, 0, 2.2)], [(1.35, "pastilha"), (None, "desc_verde")], [(.9, "granilite"), (None, "desc_branco")]); porta_(9.5, -11.2, 0); sol((9.5, 1.1, -11.2), (.9, 2.2, .1))
por("amarelo", caixa(PX1 - PX0, .004, .12, 0), ((PX0 + PX1) / 2, .003, -16.5), divide=1.5); cx("concreto", ((PX0 + PX1) / 2, -.5, -17.0), (PX1 - PX0, 1.0, .1), .01, div=1.5)

# ------------------------------- armazem de carga: x 13.8..31, z -11..3
AX0, AX1, AZ0, AZ1, AH = 13.95, 31.0, -11.0, 3.0, 5.6
TJ = lambda c: [(1.2, "desc_azul"), (None, "tijolo")]
muro((13.8, -11.15), (AX1, -11.15), 0, AH, .3, [(6.35, 9.55, 0, 3.4)], TJ(0), [(.9, "granilite"), (None, "desc_branco")]); muro((AX1 - .15, -11), (AX1 - .15, 3), 0, AH, .3, [(2 + i * 3.2, 4 + i * 3.2, 3.4, 4.7) for i in range(4)], TJ(0), [(None, "desc_branco")])
muro((AX1, 3.15), (AX0 - .3, 3.15), 0, AH, .3, [(4.0, 8.0, 0, 3.6), (10.6, 12.2, 3.2, 4.6), (13.4, 15.0, 3.2, 4.6)], TJ(0), [(.95, "granilite"), (None, "desc_branco")]); muro((AX0 - .01, 3), (AX0 - .01, -11), 0, AH, .28, (), TJ(0), (), colide=False); muro((13.8, .4), (13.8, 3.3), 0, AH, .3, (), (), [(.95, "granilite"), (None, "desc_branco")]) if False else None
muro((AX0 - .15, 3.3), (AX0 - .15, .4), 0, AH, .02, (), (), [(.95, "granilite"), (None, "desc_branco")], colide=False); sol((AX0 - .1, 2.8, 1.8), (.3, AH, 2.9)); sol((AX0 - .1, 4.7, -5.4), (.3, 2, 11.5))
for i in range(4): z = -11 + 3 + i * 3.2; [cx("ferro", (AX1 - .15, 4.05, z + d), (.04, 1.3, .03), .005) for d in (-.99, -.33, .33, .99)]; [cx("ferro", (AX1 - .15, y, z), (.04, .03, 2), .005) for y in (3.42, 4.05, 4.68)]
for a in (AX1 - 12.2, AX1 - 15.0): caixilho(a, a + 1.6, 3.2, 4.6, 3.15, 3, 2)
# telhado de duas aguas com tesoura de madeira, telha a vista
CZ, TOP = (AZ0 + AZ1) / 2, AH + 2.6
for l in (-1, 1):
    L = math.hypot(7.4, 2.6); ang = math.degrees(math.atan2(2.6, 7.4)); por("telha", caixa(AX1 - AX0 + .6, .06, L, 0), ((AX0 + AX1) / 2, (AH + TOP) / 2 + .1, CZ + l * 3.7), (l * ang, 0, 0), divide=.8)
    for k in range(5): cx("viga", ((AX0 + AX1) / 2, AH + .02 + 2.6 * k / 5 + .04, CZ + l * (7.2 - 7.4 * k / 5)), (AX1 - AX0, .12, .1), .01, (l * ang, 0, 0))
for l in (-1, 1): V = np.array([[0, AH, AZ0 - .1], [0, AH, AZ1 + .1], [0, TOP + .1, CZ]]); x = AX0 if l < 0 else AX1 - .3; por("tijolo", dois_lados(V + [x, 0, 0], [[0, 1, 2]]))
for x in np.arange(16.2, 30, 3.3):
    cx("viga", (x, AH + .1, CZ), (.18, .26, 14.2), .015, div=1.2); cx("viga", (x, AH + 1.35, CZ), (.16, 2.5, .18), .015)
    for l in (-1, 1): cx("viga", (x, AH + 1.32, CZ + l * 3.6), (.16, .22, L), .015, (l * ang, 0, 0), div=1.2); tubo("viga", [(x, AH + .2, CZ + l * .1), (x, AH + 1.35, CZ + l * 3.4)], .08, 6)
sol(((AX0 + AX1) / 2, AH + 1.4, CZ), (AX1 - AX0, .3, 14.4))
# portao de correr da plataforma, aberto, e porta de enrolar da rua, fechada
n = 40
def correr(x, z, w, h_, mat="tabua_azul"): cx(mat, (x, h_ / 2 + .05, z), (w, h_, .06), .008, div=PASSO); [cx(mat, (x, y, z + l * .045), (w, .18, .03), .006) for y in (.25, h_ / 2, h_ - .15) for l in (-1, 1)]; [cx(mat, (x, h_ / 2, z + l * .045), (.14, math.hypot(w, h_) * .52, .025), .005, (0, 0, s * math.degrees(math.atan2(w, h_ / 1.0)) * .8)) for l in (-1, 1) for s in (1,)]
correr(18.35, -11.4, 3.3, 3.5); sol((18.35, 1.7, -11.42), (3.3, 3.5, .1)); tubo("ferro", [(16.6, 3.62, -11.38), (23.6, 3.62, -11.38)], .03, 7); [gira("ferro", [(0, 0), (.07, 0), (.07, .03), (0, .03)], (x, 3.62, -11.35), 14, (90, 0, 0)) for x in (17.2, 19.5)]
# a folha que o jogo abre (peca solta) fecha x 20.15..23.35
por("lata_cinza", varre(denso([(AX1 - 4.0, 3.12), (AX1 - 8.0, 3.12)], .8), [(.022 * abs(math.sin(i * pi / 3)), i * 3.6 / (n * 3)) for i in range(n * 3 + 1)])); por("lata_verde", varre(denso([(AX1 - 8.0, 3.2), (AX1 - 4.0, 3.2)], .8), [(.022 * abs(math.sin(i * pi / 3)), i * 3.6 / (n * 3)) for i in range(n * 3 + 1)])); sol((AX1 - 6, 1.8, 3.15), (4, 3.6, .2))
