# ---------------------------------------------------------------- rua da frente, linha do trem e vizinhanca. z .15..26
# marquise de quina redonda com o letreiro em cima
MQ_ = [(-4.6, .15), (-4.6, 1.9)] + [(-4.6 + .9 - .9 * math.cos(a), 1.9 + .9 * math.sin(a)) for a in np.linspace(0, pi / 2, 9)][1:] + [(4.6 - .9 + .9 * math.sin(a), 1.9 + .9 * math.cos(a)) for a in np.linspace(0, pi / 2, 9)] + [(4.6, .15)]
por("creme", varre(denso(MQ_, .6), [(-.4, 3.32), (-.02, 3.32), (0, 3.34), (0, 3.44), (-.03, 3.46), (-.03, 3.5), (0, 3.52), (0, 3.62), (.04, 3.66), (.04, 3.72), (-.1, 3.74), (-.4, 3.74)])); chapa_h(MQ_, 3.36, .06, "teto"); chapa_h(MQ_, 3.7, .04, "concreto"); sol((0, 3.54, 1.45), (9.2, .36, 2.7))
for x in (-3.2, -1.05, 1.05, 3.2): por("luz_quente", gx_ := torno([(0, 0), (.09, 0), (.1, .02)], 14), (x, 3.31, 1.6), (180, 0, 0)); por("latao", torno([(.09, 0), (.12, .0), (.12, .025), (.09, .02)], 14), (x, 3.305, 1.6))
for x in (-3.9, 3.9): tubo("lata_azul", [(x, 0, 2.3), (x, 3.34, 2.3)], .06, 10); gira("latao", [(.06, 0), (.11, 0), (.1, .06), (.06, .1)], (x, 0, 2.3), 14); cil((x, 1.6, 2.3), .1, 3.2)
def neon(t, p, tam, mat, ry=0, fonte="chango", r=.028, fundo_=None, passo=.09, dupla=True):
    """tubo de neon seguindo o contorno da letra, com a caixa de lata por tras"""
    por(fundo_ or "lata_azul", texto(t, fonte, tam, .12, .01, 2), p, (0, ry, 0)); R = rot(0, ry, 0)
    for c in contornos(t, fonte, tam, 3, -.02 * tam):
        P = reamostra(c, passo)
        if len(P) < 4: continue
        por(mat, cano([tuple(np.array(p) + R @ np.array((a, b, .1))) for a, b in P], r, 4, True)); [por("ferro", caixa(.02, .02, .06, 0), tuple(np.array(p) + R @ np.array((a, b, .075))), (0, ry, 0)) for a, b in P[::12]]
neon("HOTEL", (-3.9, 4.55, 2.3), 1.35, "luz_neon_h"); neon("BEIRA", (.75, 4.4, 2.3), 1.0, "neon_morto"); neon("MAR", (4.55, 4.55, 2.3), 1.35, "luz_neon_h")
cx("preto", (2.86, 4.35, 2.3), (.34, .13, .1), .01) if False else None
[tubo("ferro", [(x, 3.74, 2.2), (x, 5.3, 2.2)], .025, 6) for x in np.arange(-6.2, 6.5, 1.55)]; [tubo("ferro", [(-6.3, y, 2.2), (6.4, y, 2.2)], .02, 6) for y in (3.9, 5.2)]; [tubo("ferro", [(x, 5.2, 2.2), (x, 6.0, .2)], .018, 5) for x in (-4.6, 0, 4.6)]; [tubo("ferro", [(x, 3.9, 2.2), (x * .72, 3.75, 1.6)], .02, 5) for x in (-6.2, 6.3)]
# onda e coqueiro de neon por cima da marquise
on = [(-6.0 + i * .16, 3.98 + .09 * math.sin(i * .9), 2.5) for i in range(76)]; tubo("luz_neon_b", on, .022, 5)
# lamina vertical HOTEL na quina, perto do 34
cx("lata_azul", (-9.6, 10.6, 1.05), (.34, 6.4, 1.3), .05, seg=2, div=1.); [tubo("ferro", [(-9.6, y, .15), (-9.6, y, .5)], .04, 6) for y in (8, 10.6, 13.2)]
for l in (-1, 1):
    for i, c in enumerate("HOTEL"): neon(c, (-9.6 + l * .2, 12.95 - i * 1.18, 1.05), .95, "luz_neon_h", 90 * l, "bebas", .026, "creme", .08)
    por("luz_neon_h", cano([(-9.6 + l * .19, y, 1.05 + z) for z, y in arred(-.58, 7.5, .58, 13.7, .12, 4)], .022, 5, True))
# porta da frente: folhas de vidro abertas, capacho, floreira, menu na parede
for l in (-1, 1): x = l * 1.45; q = loc(x, .3, 90 - l * 8 if l < 0 else 90 + 8); por("madeira_escura", placa(arred(-.72, .02, .72, 2.9, .02, 2), .05, [arred(-.56, .5, .56, 2.75, .3, 6)], ch=.008), q(-.75, 0, 0), (0, 98 if l > 0 else 82, 0)); por("vidro", quadro(1.1, 2.2), q(-.75, 1.62, 0), (0, 98 if l > 0 else 82, 0)); por("latao", cano([q(-1.2, .95, .03), q(-1.2, .95, .09), q(-1.2, 1.4, .09), q(-1.2, 1.4, .03)], .013, 6)); sol((x, 1.5, 1.05), (.12, 3, 1.4))
chapa(-1.0, 1.0, .3, 1.6, .02, "borracha"); por("creme", aplica(texto("BEIRA-MAR", "bebas", .34, .004, 0, 1), r=(-90, 0, 0)), (0, .024, .95))
for x in (-2.7, 2.6): cx("pastilha", (x, .28, .62), (1.5, .56, .6), .03, seg=2, div=PASSO); cx("terra", (x, .57, .62), (1.36, .02, .46), 0); sol((x, .3, .62), (1.5, .6, .6)); [palmeira(x + d, .62, .9, .15, int(10 + d * 3 + x), "pastilha") if False else None for d in (-.4, .4)]
V, F = [], []
for i in range(150): x = (-2.7, 2.6)[i % 2] + (sorte() - .5) * 1.2; a = sorte() * 6.28; L = .3 + .35 * sorte(); d = np.array([math.cos(a) * .4, 1, math.sin(a) * .4]); b = np.array([x, .56, .62 + (sorte() - .5) * .3]); lt = np.array([-math.sin(a), 0, math.cos(a)]) * .025; n = len(V); V += [b - lt, b + lt, b + d * L * .7 + lt, b + d * L + np.array([math.cos(a), -.1, math.sin(a)]) * L * .5]; F.append([n, n + 1, n + 2, n + 3])
por("planta", dois_lados(np.array(V), F))
cx("madeira_escura", (2.4, 1.75, .19), (.7, 1.0, .06), .012, seg=2); cx("luz_letra", (2.4, 1.75, .222), (.6, .88, .01), 0); [por("preto", texto(t, "bebas", s_, .003, 0, 1), (2.4, y, .23)) for t, s_, y in (("QUARTOS", .13, 2.05), ("DIÁRIA 18,00", .085, 1.9), ("VISTA PRO MAR", .085, 1.78), ("20,00", .085, 1.68), ("PISCINA", .085, 1.52), ("(EM OBRAS)", .06, 1.44))]
# portao da garagem: moldura; a folha e do jogo
cx("lata_azul", (-13.2, 3.6, .22), (4.6, .55, .1), .02, seg=2); por("creme", texto("GARAGEM", "bebas", .42, .02, .003), (-13.2, 3.58, .28)); [cx("creme", (x, 1.65, .2), (.2, 3.3, .14), .03, seg=2) for x in (-15.4, -11.0)]; [cx("amarelo", (x + l * .003, .35 + i * .28, .285), (.2, .13, .01), 0, (0, 0, 20)) for x in (-15.4, -11.0) for i in range(4) for l in (1,)]
# calcada: meio-fio, faixa, bueiro, orelhao, postes
for z in (3.3, 12.4): cx("concreto", (0, .02, z), (66, .1, .16), .02, div=1.4)
for x in np.arange(-31, 32, 4.4): chapa(x, x + 2.0, 7.75, 7.88, .008, "creme")
for x, z in ((4.0, 3.65), (-18, 12.0)): cx("ferro", (x, .012, z), (.9, .02, .4), .004); [cx("preto", (x - .36 + i * .09, .024, z), (.045, .003, .3), 0) for i in range(9)]
poste(-9.0, 13.3, -1); poste(9.5, 2.9, 1); poste(-27, 13.3, -1); poste(27, 13.3, -1)
for a, b in (((-27, 8.2, 13.3), (-9, 8.2, 13.3)), ((-9, 8.2, 13.3), (27, 8.2, 13.3)), ((-9, 7.5, 13.3), (9.5, 7.5, 2.9))): fios(a, b, 4, .7)
OX, OZ = -13.4, 13.6
def orelhao(x, z, ry):
    q = loc(x, z, ry); gira("lata_cinza", [(0, 0), (.16, 0), (.16, .04), (.045, .07), (.045, 1.9), (0, 1.92)], (x, 0, z), 14); n, m_ = 18, 11; V = []; Vi = []
    for i in range(m_ + 1):
        for j in range(n + 1):
            a = -2.35 + 4.7 * j / n; f = pi * (.04 + .74 * i / m_); r_ = .52 * (math.sin(f) ** .75); y = 1.62 + .56 * math.cos(f); V.append((r_ * math.sin(a), y, -r_ * math.cos(a) + .12)); Vi.append((r_ * .955 * math.sin(a), y - .015, -r_ * .955 * math.cos(a) + .12))
    F = [[i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j] for i in range(m_) for j in range(n)]; V, Vi = np.array(V), np.array(Vi); f = F[60]; nn = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); fora = np.dot(nn, V[f[0]] - np.array([0, 1.6, .12])) > 0
    por("azul", (V, F if fora else [g[::-1] for g in F], None), (x, 0, z), (0, ry, 0)); por("lata_a", (Vi, [g[::-1] for g in F] if fora else F, None), (x, 0, z), (0, ry, 0)); bor = [V[i * (n + 1)] for i in range(m_ + 1)] + [V[m_ * (n + 1) + j] for j in range(n + 1)] + [V[i * (n + 1) + n] for i in range(m_, -1, -1)] + [V[j] for j in range(n, -1, -1)]; por("azul", aplica(cano(bor, .018, 6, True), (x, 0, z), (0, ry, 0)))
    por("lata_cinza", caixa(.26, .42, .16, .03, 3), q(0, 1.42, -.16), (0, ry, 0)); por("preto", caixa(.05, .2, .05, .01), q(-.17, 1.45, -.12), (0, ry, 0)); [por("inox", caixa(.03, .022, .012, .003), q(-.03 + (i % 3) * .042, 1.47 - (i // 3) * .035, -.075), (0, ry, 0)) for i in range(12)]; por("creme", texto("TELEGOIÁS", "bebas", .13, .004, 0, 1), q(0, 2.02, .43), (0, ry, 0)) if False else None; por("luz_fria", caixa(.3, .02, .08, .004), q(0, 2.02, .0), (0, ry, 0)); cil((x, 1, z), .2, 2)
orelhao(OX, OZ, 180)
for i in range(4): cx("papel", (OX - .3 + i * .19, .008, OZ - .75 + .1 * (i % 2)), (.05, .003, .07), 0, (0, i * 43, 0))
arvore(4.5, 13.7, 6.4, 41, 2.8, 620); arvore(-20.5, 13.8, 6.0, 42, 2.6, 560); arvore(17.5, 13.7, 6.6, 43, 2.8, 600)
def banco_c(x, z, ry): q = loc(x, z, ry); por("concreto", caixa(1.7, .08, .45, .02), q(0, .44, 0), (0, ry, 0)); [por("concreto", caixa(.14, .42, .4, .02), q(a, .21, 0), (0, ry, 0)) for a in (-.6, .6)]; sol((x, .24, z), (1.7, .48, .45), ry)
banco_c(0.8, 13.7, 180); banco_c(-24.5, 13.6, 180)
# carros
carro(12.6, 4.6, 180, "lata_verde"); sol((12.6, .6, 4.6), (4.3, 1.3, 1.75)); carro(20.5, 4.5, 178, "lata_v"); sol((20.5, .6, 4.5), (4.3, 1.3, 1.75)); carro(-22.5, 4.7, 2, "lata_a"); sol((-22.5, .6, 4.7), (4.3, 1.3, 1.75))
onibus(29.6, 8.0, 84, "SETOR NORTE", "vagao_c", "vagao_a")
# ponta oeste: obra da rua com tapume e cavalete
for i in range(15): x = -32.6 + sorte() * .06; cx("tabua_crua" if i % 4 else "tabua_azul", (x, 1.15, .8 + i * .92), (.04, 2.3 + sorte() * .1, .88), .006, (0, 0, sorte() * 3 - 1.5))
[cx("viga", (-32.7, y, 7.2), (.07, .1, 14), .01) for y in (.5, 1.9)]; pixo("OBRA PARADA", .8, "vermelho", (-32.55, 1.45, 5.2), (0, 90, 0)); pixo("desde sempre", .42, "preto", (-32.55, .85, 6.4), (0, 90, 3))
for z in (3.4, 6.8, 10.4): q = loc(-30.6, z, 82 + z * 2); [por("lata_a", caixa(1.5, .16, .03, .006), q(0, y, 0), (0, 82 + z * 2, 0)) for y in (.95, .65)]; [tubo("ferro", [q(a, 0, b), q(a, 1.05, 0)], .016, 5) for a in (-.6, .6) for b in (-.25, .25)]; por("luz_vermelha", esfera(.05, 9, 6), q(-.6, 1.12, 0)); sol((-30.6, .5, z), (1.5, 1, .4), 82 + z * 2)
entulho(-29.4, 8.6, 1.8, 2.4, 60, .5); tambor(-28.6, 5.2, "lata_a")
# vizinhos: deposito de cereal a oeste, sobrados a leste
def fachada_v(x0, x1, alt, mat, vaos, esp=.3, barra=(.9, "concreto")): muro((x0, 0), (x1, 0), 0, alt, esp, [(a - x0, b - x0, c, d) for a, b, c, d in vaos], [barra, (None, mat)], ()); cx("creme", ((x0 + x1) / 2, alt - .1, .2), (x1 - x0, .2, .24), .03, seg=2, div=PASSO); [por(*(_vj(b - a, d - c, a + c * 7) if c > .5 else ("preto", quadro(b - a, d - c))), ((a + b) / 2, (c + d) / 2, .02)) for a, b, c, d in vaos]; sol(((x0 + x1) / 2, alt / 2, -.2), (x1 - x0, alt, .5))
def enrolar(x0, x1, h_, mat="lata_cinza"): n = 22; por(mat, varre(denso([(x0, .06), (x1, .06)], .8), [(.02 * abs(math.sin(i * pi / 3)), i * h_ / (n * 3)) for i in range(n * 3 + 1)][:])); cx("ferro", ((x0 + x1) / 2, h_ + .1, .18), (x1 - x0 + .1, .2, .2), .015)
fachada_v(-33, -16.4, 5.4, "desc_verde", [(-31, -27, 0, 3.4), (-24.4, -20.4, 0, 3.4)]); enrolar(-31, -27, 3.4, "lata_verde"); enrolar(-24.4, -20.4, 3.4, "lata_verde"); por("creme", texto("CEREAIS AROEIRA", "bebas", .95, .05, .006), (-24.8, 4.35, .19)); fig("muro_pintado", (-18.2, 1.9, .165), 3.0, 1.9); por("telha", caixa(17, .08, 6, 0), (-24.7, 6.2, -2.6), (-14, 0, 0), divide=1.4)
fachada_v(16.4, 24.6, 7.6, "ocre", [(17.2, 20.0, 0, 3.0), (21.4, 22.5, 0, 2.5), (17.6, 18.9, 4.3, 6.1), (21.2, 22.5, 4.3, 6.1)]); enrolar(17.2, 20.0, 3.0); porta_fixa(21.95, .02, 0, 0, None, "tabua_verde", 1.0); [caixilho(a, a + 1.3, 4.3, 6.1, .12, 2, 3, "tabua_verde", False) for a in (17.6, 21.2)]; por("lata_a", placa(arred(-1.5, -.35, 1.5, .35, .1, 4), .08, ch=.012), (18.6, 3.5, .5)); por("vermelho", texto("Bar do Trilho", "yellowtail", .5, .02, .002), (18.6, 3.48, .55)); fig("cartaz_baile", (20.7, 1.7, .165), .55, .8, (0, 0, 3)); fig("cartaz_circo", (20.7, 2.55, .165), .55, .8, (0, 0, -2))
fachada_v(24.6, 33.4, 5.0, "desc_azul", [(25.4, 29.2, 0, 3.2), (30.4, 32.4, 1.0, 2.6)]); enrolar(25.4, 29.2, 3.2, "lata_azul"); caixilho(30.4, 32.4, 1.0, 2.6, .12, 4, 3); por("branco", texto("RETÍFICA SÃO JORGE", "bebas", .6, .04, .004), (28.4, 4.1, .19)); por("concreto", caixa(8.4, .1, 6, 0), (20.5, 7.6, -3), divide=1.4); por("concreto", caixa(9, .1, 6, 0), (29, 5.0, -3), divide=1.4)
muro((33.3, .2), (33.3, 15), 0, 5.5, .3, (), (), [(1, "concreto"), (None, "tijolo")]) if False else None; cx("tijolo", (33.6, 2.6, 7.4), (.4, 5.2, 14.6), .02, div=1.) ; cx("tijolo", (-33.4, 1.5, 7.4), (.3, 3.0, 14.6), .02, div=1.)
# ferrovia: muro baixo com alambrado, dois trilhos, vagoes parados, caixa-d'agua, sinal
cx("tijolo", (0, .45, 14.9), (67, .9, .24), .02, div=1.); cx("concreto", (0, .93, 14.9), (67, .07, .32), .02, div=1.4); [tubo("concreto", [(x, .9, 14.9), (x, 2.7, 14.9), (x, 3.05, 14.65)], .05, 6) for x in np.arange(-32, 33, 3.2)]; [tubo("ferro", [(-33, y, 14.9), (33, y, 14.9)], .006, 4) for y in (1.3, 1.7, 2.1, 2.5)]; sol((0, 2, 14.9), (67, 4, .24))
pixo("CAROÇO MATA PARADO", .55, "branco", (-3.5, .47, 14.77), (0, 180, 0)); pixo("volta logo, trem", .5, "vermelho", (13.5, .5, 14.77), (0, 180, 2))
por("brita", caixa(90, .1, 22, 0), (0, -.12, 26.2), divide=2.4)
for zt in (19.0, 24.4):
    for z in (zt - .6, zt + .6): cx("aco_velho", (0, .03, z), (90, .13, .07), .01)
    for x in np.arange(-34, 35, .72): cx("caixote", (x, -.06, zt), (.22, .12, 2.1), 0)
def vagao_h(x0, x1, z, mat, num, tipo=0):
    c, L = (x0 + x1) / 2, x1 - x0
    if tipo == 0: por(mat, caixa(L, 2.6, 2.6, .05, 2), (c, 2.2, z), divide=1.2); [cx(mat, (x, 2.2, z + l * 1.33), (.09, 2.6, .07), 0) for x in np.arange(x0 + .1, x1, L / 9) for l in (-1,)]; por("lata_cinza", caixa(L + .1, .3, 2.2, .1, 2), (c, 3.6, z)); cx(mat, (c, 2.15, z - 1.4), (2.2, 2.4, .08), .01)
    else: gira(mat, [(0, -L / 2), (1.0, -L / 2 + .02), (1.25, -L / 2 + .25), (1.25, L / 2 - .25), (1.0, L / 2 - .02), (0, L / 2)], (c, 2.25, z), 26, (0, 0, 90)); gira("ferro", [(.4, 0), (.42, .3), (0, .34)], (c, 3.4, z), 14); [gira("ferro", [(1.26, -.03), (1.29, -.03), (1.29, .03), (1.26, .03)], (c + d, 2.25, z), 26, (0, 0, 90)) for d in (-L * .3, L * .3)]
    cx("ferro", (c, .8, z), (L, .26, 2.0), .02); [por("aco_velho", torno([(0, -.05), (.42, -.05), (.44, .02), (0, .05)], 18), (c + d + e, .46, z + l * .7), (90, 0, 0)) for d in (-L * .34, L * .34) for e in (-.8, .8) for l in (-1, 1)]; por("creme", texto(num, "bebas", .5, .006, 0), (x0 + 1.6, 2.9, z - 1.31 if tipo == 0 else z - 1.27), (0, 180, 0))
vagao_h(-30, -19, 19.0, "vagao_v", "GO-131"); vagao_h(-18, -7.4, 19.0, "vagao_a", "GO-094"); vagao_h(8.0, 18.6, 19.0, "lata_cinza", "TQ-22", 1); vagao_h(19.6, 30.2, 19.0, "vagao_v", "GO-118"); vagao_h(-8, 3, 24.4, "vagao_c", "GO-077"); vagao_h(4, 14, 24.4, "vagao_v", "GO-080")
def caixa_dagua(x, z): [tubo("ferro", [(x + a * 1.5, 0, z + b * 1.5), (x + a * 1.1, 8, z + b * 1.1)], .09, 7) for a in (-1, 1) for b in (-1, 1)]; [tubo("ferro", [(x - 1.4 * a, y, z + b * 1.35), (x + 1.4 * a, y + 2.6, z + b * 1.35)], .035, 5) for y in (.4, 3.2) for a in (-1, 1) for b in (-1, 1)]; gira("aco_velho", [(0, 7.6), (1.0, 7.8), (1.9, 8.3), (1.95, 11), (2.0, 11.05), (0, 12.2)], (x, 0, z), 26); por("branco", texto("RFFSA", "bebas", .9, .02, 0), (x, 9.7, z - 1.96), (0, 180, 0)); por("luz_vermelha", esfera(.08, 8, 6), (x, 12.3, z))
caixa_dagua(-2.5, 30.5) if False else caixa_dagua(6.5, 30.0)
tubo("ferro", [(-5.6, 0, 16.6), (-5.6, 5.2, 16.6)], .06, 8); cx("preto", (-5.6, 5.0, 16.5), (.4, 1.0, .16), .04, seg=2); por("luz_vermelha", esfera(.09, 12, 8), (-5.6, 5.25, 16.4)); por("preto", esfera(.09, 12, 8), (-5.6, 4.8, 16.42))
arvore(-20, 31, 8, 51, 3.2, 420); arvore(18, 32, 8, 53, 3.2, 500)
predios(((-44, 62, 13, 12, 44, 0), (-24, 78, 12, 11, 60, 1), (4, 88, 13, 12, 52, 2), (30, 74, 12, 11, 66, 0), (52, 64, 13, 12, 50, 1)))
for i in range(16): jornal(-28 + sorte() * 54, 1.0 + sorte() * 12.6, sorte() * 360)
for i in range(16): lata_bebida(-28 + sorte() * 54, .8 + sorte() * 12.6, deitada=sorte() < .7)
for x, z, s in ((-17.0, 1.0, 1.1), (-17.8, .9, .9), (-17.4, 1.6, 1.), (15.4, .8, 1.), (16.0, 1.2, .9)): saco(x, z, s)
for t_, x_, y_, tm_, c_ in (("KBÇA", -22.0, .5, .42, "preto"), ("ZÓIO 94", 5.6, .5, .4, "azul"), ("PINGO", 22.4, .5, .42, "preto")): pixo(t_, tm_, c_, (x_, y_, 14.771), (0, 180, float(rng.uniform(-3, 3))), "reto")
pixo("ZÓIO", .8, "preto", (-32.551, 2.6, 8.8), (0, 90, 3), "reto")

# o vao entre o hotel e os vizinhos: parede recuada, pra nao ver a noite pela fresta
for s_ in (-1, 1): por("concreto", caixa(.62, 6.4, .3, 0), (s_ * 16.2, 3.2, -.28)); sol((s_ * 16.2, 1.6, -.1), (.6, 3.2, .3))
