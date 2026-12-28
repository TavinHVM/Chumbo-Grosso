# ---------------------------------------------------------------- o trem que ficou na plataforma: carro de passageiro (se anda por dentro) e dois vagoes de carga
VZ, VW, VX0, VX1, VH = -18.5, 2.84, -14.2, 4.6, 2.62
ZA, ZB = VZ + VW / 2, VZ - VW / 2      # lado da plataforma, lado da noite
# portas no lado da plataforma: x -12.9..-11.9 e 2.3..3.3. janelas a cada 1.35
JX = [VX0 + 3.15 + i * 1.25 for i in range(11)]; vaos_v = [(1.2, 2.4, 0, 2.1), (16.4, 17.6, 0, 2.1)] + [(x - VX0, x - VX0 + .85, .95, 1.8) for x in JX if x + .85 < 2.1]
vaos_n = [(VX1 - x - .85, VX1 - x, .95, 1.8) for x in JX if x + .85 < 2.1]
dentro_v = [(.82, "tabua_verde"), (None, "tabua_branca")]
muro((VX0, ZA), (VX1, ZA), 0, VH, .09, vaos_v, [(.82, "vagao_v"), (1.95, "vagao_c"), (None, "vagao_v")], dentro_v, reveste="madeira_escura"); muro((VX1, ZB), (VX0, ZB), 0, VH, .09, vaos_n, [(.82, "vagao_v"), (1.95, "vagao_c"), (None, "vagao_v")], dentro_v, reveste="madeira_escura")
muro((VX0, ZB), (VX0, ZA), 0, VH, .09, (), [(None, "vagao_v")][:0] or [(None, "vagao_v")], dentro_v); muro((VX1, ZA), (VX1, ZB), 0, VH, .09, [(.97, 1.87, 0, 2.05)], [(None, "vagao_v")], dentro_v, reveste="madeira_escura")
[cx("tabua_verde", (VX1 + .0, 1.02, VZ), (.05, 2.04, .9), .006)]; sol((VX1, 1, VZ), (.1, 2, 1))
# teto abobadado por dentro e por fora
k = 14; A_ = np.linspace(0, pi, k + 1); arco_t = lambda r, h_: [(VZ + r * math.cos(a), VH + h_ * math.sin(a) ** .8) for a in A_]; xs = np.arange(VX0, VX1 + .01, (VX1 - VX0) / 24)
def abobada(mat, r, h_, x_, dentro):
    P = arco_t(r, h_); V = np.array([(x, y, z) for x in x_ for z, y in P]); n_ = k + 1; F = [[i * n_ + j, i * n_ + j + 1, (i + 1) * n_ + j + 1, (i + 1) * n_ + j] for i in range(len(x_) - 1) for j in range(k)]; por(mat, (V, F if dentro else [f[::-1] for f in F], None))
abobada("tabua_branca", VW / 2 - .05, .34, xs, False) if False else None
V_in = arco_t(VW / 2 - .045, .30); V_out = arco_t(VW / 2 + .1, .46)
for P, mat, inv in ((V_in, "tabua_branca", True), (V_out, "lata_cinza", False)):
    V = np.array([(x, y, z) for x in xs for z, y in P]); n_ = k + 1; F = [[i * n_ + j, (i + 1) * n_ + j, (i + 1) * n_ + j + 1, i * n_ + j + 1] for i in range(len(xs) - 1) for j in range(k)]
    # confere o lado pela normal da primeira face do meio
    f = F[k // 2]; nn = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); F = F if (nn[1] < 0) == inv else [g[::-1] for g in F]; por(mat, (V, F, None))
for x in (VX0, VX1): por("vagao_v", dois_lados(np.array([(x, y, z) for z, y in V_out]), [list(range(k + 1))]))
for x in xs[1:-1:2]: por("madeira_escura", cano([(x, y - .012, z) for z, y in V_in], .022, 5))
sol(((VX0 + VX1) / 2, VH + .3, VZ), (VX1 - VX0, .3, 3.0)); por("tabua_crua", caixa(VX1 - VX0 - .1, .02, VW - .1, 0), ((VX0 + VX1) / 2, .004, VZ), divide=PASSO)
# frisos e letreiro por fora
for y in (.84, .92, 1.93): cx("creme", ((VX0 + 1.3 + VX0) / 2, y, ZA + .055), (1.28, .03, .02), .004); cx("creme", ((VX0 + 2.3 + VX0 + 16.5) / 2, y, ZA + .055), (14.2, .03, .02), .004); cx("creme", (VX1 - .65, y, ZA + .055), (1.28, .03, .02), .004)
por("creme", texto("GOYAZ", "bebas", .42, .012, 0), (-5.0, 2.24, ZA + .05)); por("creme", texto("2ª CLASSE", "bebas", .2, .01, 0), (-10.2, .5, ZA + .05)); por("creme", texto("2ª CLASSE", "bebas", .2, .01, 0), (.6, .5, ZA + .05)); por("creme", texto("204", "bebas", .3, .01, 0), (-13.6, 1.2, ZA + .05))
# caixilhos: umas abertas, umas quebradas, umas com tabua
for i, x in enumerate(JX):
    if x + .85 >= 2.1: continue
    for l, z in ((1, ZA), (-1, ZB)):
        q_ = (i * 3 + (l > 0)) % 5; [cx("madeira_escura", (x + .425, y, z), (.85, .04, .05), .006) for y in (.97, 1.4, 1.79)]; [cx("madeira_escura", (x + a, 1.375, z), (.04, .85, .05), .006) for a in (.02, .83)]
        if q_ < 2: por("vidro", quadro(.8, .4), (x + .425, 1.6, z))
        elif q_ == 4: [cx("tabua_crua", (x + .425, y, z + l * .06), (1.0, .17, .02), .004, (0, 0, sorte() * 14 - 7)) for y in (1.15, 1.5)]
        if q_ in (0, 3): cx("couro_verde", (x + .425, 1.62 - .1 * (q_ == 3), z - l * .06), (.8, .34 + .2 * (q_ == 3), .012), .002)
    for l, z in ((1, ZA - .06), (-1, ZB + .06)): cx("madeira_escura", (x + .425, .92, z), (.95, .035, .08), .008)
# bancos de ripa em pares, com braco de ferro; uns arrancados
def poltrona(x, l, vira):
    """banco de dois lugares, l = lado (+1 plataforma), vira = pra onde olha em x"""
    z = VZ + l * .97; w = .76
    for i in range(4): cx("madeira", (x + vira * (.06 + i * .1), .44, z), (.085, .022, w), .006)
    for i in range(6): cx("madeira", (x - vira * (.02 + i * .018), .55 + i * .085, z), (.022, .07, w), .006, (0, 0, vira * 12))
    for d in (-w / 2, w / 2): por("ferro", cano([(x + vira * .4, 0, z + d), (x + vira * .36, .43, z + d), (x - vira * .02, .45, z + d), (x - vira * .14, 1.05, z + d)], .015, 6)); por("ferro", cano([(x - vira * .05, 0, z + d), (x, .43, z + d)], .015, 6)); por("ferro", cano([(x + vira * .36, .43, z + d), (x + vira * .38, .64, z + d), (x - vira * .06, .68, z + d)], .012, 6))
    sol((x + vira * .12, .5, z), (.5, 1.0, w))
fora_ = {(2, 1), (4, -1), (5, 1), (7, 1), (7, -1)}
for i in range(9):
    x = VX0 + 3.6 + i * 1.38
    for l in (-1, 1):
        if (i, l) in fora_: [cx("aco_velho", (x + a, .01, VZ + l * (.55 + b)), (.07, .02, .07), .003) for a in (0, .4) for b in (0, .7)]; continue
        poltrona(x, l, 1 if i % 2 else -1)
for l in (-1, 1):   # bagageiro de rede
    z = VZ + l * 1.2; [tubo("latao", [(VX0 + 3, 1.98, z + d), (VX1 - 2.6, 1.98, z + d)], .011, 5) for d in (-.13, 0, .13)]; [tubo("latao", [(x, 2.1, VZ + l * 1.36), (x, 1.98, z - .13)], .01, 5) for x in np.arange(VX0 + 3, VX1 - 2.5, 1.38)]
for x, l, m_, t in ((-9.4, 1, "couro", (.55, .2, .3)), (-3.6, -1, "couro_verde", (.6, .22, .32)), (-1.0, 1, "papelao", (.4, .26, .3))): cx(m_, (x, 1.99 + t[1] / 2, VZ + l * 1.2), t, .03, seg=2)
# divisorias de madeira perto das portas, com passagem no meio
for x in (VX0 + 2.75, VX1 - 2.45):
    for l in (-1, 1): cx("tabua_verde", (x, 1.0, VZ + l * .97), (.05, 2.0, .82), .008, div=PASSO); sol((x, 1.3, VZ + l * .97), (.08, 2.6, .82))
    cx("tabua_verde", (x, 2.4, VZ), (.05, .8, 2.7), .008, div=PASSO)
for i, x in enumerate((-12.0, -8.4, -4.4, -.4, 3.0)): gira("latao", [(0, 0), (.09, 0), (.1, -.02), (.07, -.03), (0, -.03)][::-1], (x, VH + .27, VZ), 18); por("luz_globo" if i in (1, 3) else "branco", esfera(.075, 12, 8), (x, VH + .19, VZ))
for i in range(14): jornal(VX0 + 1 + sorte() * 16, VZ + (sorte() - .5) * 1.4, sorte() * 360, .012)
for i in range(16): lata_bebida(VX0 + 1 + sorte() * 16, VZ + (sorte() - .5) * 1.6, .012, sorte() < .7)
por("preto", texto("ACORDA GOIÂNIA", "yellowtail", .3, .003, 0), (VX0 + .06, 1.6, VZ), (0, 90, 4))
# rodeiro e estrado, vistos so de relance entre a plataforma e o carro
def truque(x):
    for dx in (-.8, .8):
        for l in (-1, 1): por("aco_velho", torno([(0, -.05), (.4, -.05), (.44, -.05), (.44, .02), (.41, .05), (0, .05)], 24), (x + dx, -.62, VZ + l * .72), (90, 0, 0))
    cx("ferro", (x, -.55, VZ + .95), (2.3, .22, .1), .03); cx("ferro", (x, -.55, VZ - .95), (2.3, .22, .1), .03)
for x in (-11.4, 1.8, 7.4, 14.6, 19.6, 27.4): truque(x)
cx("ferro", ((VX0 + VX1) / 2, -.12, VZ), (VX1 - VX0, .2, VW - .2), .02)
# vagoes de carga: madeira na vertical, costela de ferro, porta de correr
def vagao(x0, x1, num, aberto=False):
    c, L = (x0 + x1) / 2, x1 - x0; H_ = 2.75; vv = [(L / 2 - 1.1, L / 2 + 1.1, .05, 2.4)] if aberto else []
    muro((x0, ZA), (x1, ZA), -.1, H_, .1, vv, [(None, "vagao_v")], [(None, "tabua_crua")], reveste="ferro"); muro((x1, ZB), (x0, ZB), -.1, H_, .1, (), [(None, "vagao_v")], [(None, "tabua_crua")]); muro((x0, ZB), (x0, ZA), -.1, H_, .1, (), [(None, "vagao_v")], [(None, "tabua_crua")]); muro((x1, ZA), (x1, ZB), -.1, H_, .1, (), [(None, "vagao_v")], [(None, "tabua_crua")])
    por("tabua_crua", caixa(L - .1, .04, VW - .1, 0), (c, -.0, VZ), divide=PASSO); por("tabua_crua", caixa(L - .1, .04, VW - .1, 0), (c, H_ - .02, VZ), divide=PASSO)
    V = np.array([(x, H_ + .32 * math.sin(a) ** .8, VZ + (VW / 2 + .1) * math.cos(a)) for x in np.linspace(x0 - .1, x1 + .1, 9) for a in A_]); n_ = k + 1; F = [[i * n_ + j + 1, (i + 1) * n_ + j + 1, (i + 1) * n_ + j, i * n_ + j] for i in range(8) for j in range(k)]; f = F[k // 2]; nn = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); por("lata_cinza", (V, F if nn[1] > 0 else [g[::-1] for g in F], None))
    for x in np.arange(x0 + .02, x1 + .01, (L - .04) / 10):
        if aberto and abs(x - c) < 1.05: continue
        for z, l in ((ZA, 1), (ZB, -1)): cx("vagao_v", (x, H_ / 2, z + l * .085), (.09, H_ + .1, .07), .01)
    for y in (.02, H_ - .06): cx("vagao_v", (c, y, ZA + .09), (L, .13, .09), .012); cx("ferro", (c, y + (.08 if y > 1 else -.08), ZA + .13), (L * .72, .04, .05), .006)
    dx = -2.15 if aberto else 0; cx("vagao_v", (c + dx, 1.25, ZA + .16), (2.3, 2.44, .06), .01, div=PASSO); [cx("vagao_v", (c + dx + a, 1.25, ZA + .21), (.09, 2.44, .05), .01) for a in (-1.08, 0, 1.08)]; [cx("vagao_v", (c + dx, y, ZA + .21), (2.25, .09, .05), .01) for y in (.1, 1.25, 2.4)]; cx("ferro", (c + dx + .9, 1.1, ZA + .26), (.26, .05, .04), .01)
    por("creme", texto(num, "bebas", .34, .006, 0), (x0 + 1.5, 1.9, ZA + .06)); por("creme", texto("CARGA 28 T   TARA 14 T", "bebas", .13, .006, 0), (x0 + 1.55, 1.55, ZA + .06)); sol((c, 1.3, ZA if not aberto else ZB), (L, 3, .3)); cx("ferro", (c, -.25, VZ), (L, .25, VW - .3), .02)
    if aberto: sol((c - L / 4 - .55, 1.3, ZA), (L / 2 - 1.1, 3, .3)); sol((c + L / 4 + .55, 1.3, ZA), (L / 2 - 1.1, 3, .3)); sol((c, 3, VZ), (L, .3, 3)); sol((x0, 1.3, VZ), (.2, 3, 3)); sol((x1, 1.3, VZ), (.2, 3, 3))
vagao(5.7, 16.4, "GO-118", True); vagao(17.6, 30.2, "GO-131")
for x, z, w, h_, d, ry in ((7.0, -18.9, 1.2, 1.1, 1.2, 4), (8.4, -19.1, 1.1, .9, 1.0, -6), (14.8, -18.8, 1.3, 1.2, 1.3, 3), (13.4, -19.2, 1.0, .8, .9, 10)): caixote(x, .02, z, (w, h_, d), ry)
for a, b in ((4.6, 5.7), (16.4, 17.6)): tubo("ferro", [(a, -.3, VZ), (b, -.3, VZ)], .09, 8); sol(((a + b) / 2, 1.5, ZA - .1), (b - a + .2, 3, .3)); tubo("borracha", catenaria((a, .2, VZ + .5), (b, .2, VZ + .5), .3, 8), .03, 6)
sol((30.7, 1.5, -17.2), (1.0, 3, .3))
# do outro lado: brita, outra linha, muro com pintura e mato
por("brita", caixa(70, .1, 16, 0), (8, -1.1, -25), divide=2.5)
for z in (-23.2, -24.4): cx("aco_velho", (8, -.95, z), (70, .13, .07), .01)
for x in np.arange(-26, 43, .65): cx("caixote", (x, -1.05, -23.8), (.22, .12, 2.1), .015)
cx("tijolo", (8, .6, -30.5), (70, 3.4, .3), .02, div=1.6); por("branco", texto("TAMANDUÁ. ESTUPIDAMENTE GELADA", "bebas", 1.1, .01, 0), (-6, 1.2, -30.32)); por("branco", texto("cadê o trem?", "yellowtail", 1.0, .01, 0), (12, 1.1, -30.32), (0, 0, 3))
arvore(-10, -33, 7.5, 31, 3.0, 700); arvore(3, -33.5, 8, 32, 3.2, 760); arvore(20, -33, 7, 33, 3.0, 700)
