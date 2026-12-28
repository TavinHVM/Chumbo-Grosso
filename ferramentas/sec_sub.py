# ---------------------------------------------------------------- subsolo: fichario, arquivo de estantes que andam, casa de bombas
AR = [(.3, "concreto"), (1.2, "lata_verde"), (None, "concreto")]; TJ = [(None, "tijolo")]
piso_(-20.4, 20, -36, -3.6, HS, "piso_b"); sol((0, HS - .15, -20), (42, .3, 34)); HT = -.6; forro_(-20, 12, -33, -4, HT, "concreto"); forro_(12, 20, -24, -13, HT, "concreto")
parx(12, 20, -24, HS, 0, .2, [(14.6, 16.4, HS, HS + 2.3)], AL(HS, SB), AL(HS, SB), reveste="concreto"); batente("x", -24, 14.6, 16.4, HS + 2.3, .2, "aco_velho", HS)
parx(6, 20, -14, HS, HT, .3, (), (), AL(HS, SB)); parz(20, -24, -14, HS, HT, .3, (), (), AL(HS, SB)); parz(6, -33, -12, HS, HT, .3, [(-23.4, -20.6, HS, HS + 2.6)], AL(HS, SB), AL(HS, AR), reveste="concreto"); parx(6, 12, -24, HS, HT, .2, (), AL(HS, SB), ()); batente("z", 6, -23.4, -20.6, HS + 2.6, .3, "aco_velho", HS)
parz(-20, -33, -12, HS, HT, .3, (), AL(HS, AR), ()); parx(-20, 6, -33, HS, HT, .3, (), AL(HS, AR), ()); XF = -4.35   # onde o corredor F abre
parx(-20, 6, -12, HS, HT, .3, [(XF - .7, XF + .7, HS, HS + 2.1)], AL(HS, TJ), AL(HS, AR), reveste="concreto"); batente("x", -12, XF - .7, XF + .7, HS + 2.1, .3, "aco_velho", HS)
# fichario: moveis de gavetinha, mesa, luminaria
def fichario(x, z, ry, aberta=None):
    q = loc(x, z, ry, HS); g = (0, ry, 0); por("madeira", grade(caixa(1.8, 1.5, .5, .01), PASSO), q(0, .8, 0), g); por("madeira_escura", caixa(1.86, .06, .56, .015), q(0, 1.57, 0), g)
    for i in range(9):
        for j in range(7): f = .34 if aberta == (i, j) else 0; por("madeira_escura", caixa(.18, .19, .02 + f, .004), q(-.8 + i * .2, .16 + j * .21, .255 + f / 2), g); por("latao", caixa(.09, .04, .01, .002), q(-.8 + i * .2, .19 + j * .21, .27 + f), g); por("latao", esfera(.012, 6, 4), q(-.8 + i * .2, .13 + j * .21, .275 + f))
    if aberta: i, j = aberta; por("papel", caixa(.14, .12, .3, 0), q(-.8 + i * .2, .2 + j * .21, .42), g)
    sol(q(0, .8, 0), (1.8, 1.6, .56), ry)
fichario(9.2, -14.45, 180); fichario(11.2, -14.45, 180, (3, 4)); fichario(13.2, -14.45, 180); fichario(19.6, -18.4, 270); fichario(19.6, -20.4, 270); acima(HS, mesa_esc, 13.0, -19.0, 0); cad(13.1, -18.0, 175, HS); acima(HS, abajur, 13.5, .8, -19.0, True, "couro_verde", .8); acima(HS, estante, 8.0, -23.65, 0, 2.6, 2.6); [cx("papelao", (17 + .7 * (i % 3), HS + .2 + .4 * (i // 3), -14.6), (.62, .38, .46), .01, (0, rs.normal(0, 6), 0)) for i in range(7)]; sol((17.7, HS + .5, -14.6), (2.2, 1.2, .6)); papeis(7, 19, -23, -15, HS, 14)
FICH = [11.2, HS + 1.1, -14.9]; por("preto", texto("SILÊNCIO", "bebas", .3, .004, 0), (10.2, HS + 2.5, -14.17), (0, 180, 0)); relogio(16.0, HS + 2.6, -14.16, .26, 180, (12, 41)) if False else None
# trilhos no chao e bancada fixa do norte
for z in (-19.6, -16.4, -13.2): cx("aco_velho", (-7, HS + .008, z), (25.4, .02, .07), .003)
def estante_a(x, z, L, letra, gr="fixo", col=True, h_=2.75, esp=.92):
    """estante de aco de duas caras, com volante na ponta. x centro, z centro, L comprimento em z"""
    p = (lambda mt, M, pos, r=(0, 0, 0): por(mt, M, pos, r, grupo=gr)); y0 = HS if gr == "fixo" else 0.
    for s_ in (-1, 1): p("lata_verde", grade(caixa(esp, h_, .05, .008), PASSO), (x, y0 + .1 + h_ / 2, z + s_ * L / 2))
    p("lata_cinza", grade(caixa(.02, h_ - .1, L - .06, 0), PASSO), (x, y0 + .1 + h_ / 2, z)); p("lata_verde", caixa(esp, .1, L, .01), (x, y0 + .08, z)); p("lata_verde", caixa(esp, .04, L, .01), (x, y0 + .1 + h_, z))
    for k in range(6):
        y = y0 + .16 + k * .45; p("lata_cinza", caixa(esp - .04, .02, L - .08, 0), (x, y, z))
        for l in (-1, 1):
            u = z - L / 2 + .08
            while u < z + L / 2 - .3:
                t = rs.random(); w = rs.uniform(.09, .16) if t < .62 else rs.uniform(.34, .42)
                if t > .9: u += w; continue
                hh = rs.uniform(.28, .36) if t < .62 else rs.uniform(.2, .3); p(("papelao", "couro", "papel", "couro_verde", "papelao", "tabua_crua")[int(rs.integers(6))] if t < .62 else "papelao", caixa(.36, hh, w - .012, .004), (x + l * .235, y + .012 + hh / 2, u + w / 2), (rs.normal(0, 1.2), 0, 0)); u += w
    if letra: p("lata_branca", caixa(.42, .3, .012, .004), (x, y0 + 2.2, z - L / 2 - .03)); p("preto", texto(letra, "bebas", .28, .004, 0), (x, y0 + 2.1, z - L / 2 - .04), (0, 180, 0))
    if gr == "fixo" and col: sol((x, y0 + 1.45, z), (esp, 2.9, L))
def volante(x, y, z, gr):
    por("vermelho", cano([(x + .2 * math.cos(a), y + .2 * math.sin(a), z) for a in np.linspace(0, 2 * pi, 20, endpoint=False)], .017, 7, True), grupo=gr); [por("vermelho", cano([(x, y, z), (x + .2 * math.cos(a), y + .2 * math.sin(a), z)], .011, 6), grupo=gr) for a in (.5, 2.6, 4.7)]; gira("inox", [(0, 0), (.035, 0), (.035, .08), (0, .09)], (x, y, z - .02), 12, (90, 0, 0), g=gr)
for i, x in enumerate((-18.4, -15.6, -12.8, -9.4, -6.6, -3.2, -.4, 2.4)): estante_a(x, -28.3 + (.0 if i % 2 else .6), 7.6 if i % 2 else 6.4, "MNOPQRST"[i])
for i, x in enumerate((-18.5, -15.5, -12.8)): estante_a(x, -16.2, 7.0, 'UVX'[i])
# andantes: A..L, uma peca so repetida pelo jogo, tres sortimentos
for k in range(3): estante_a(0, 0, 7.4, "", f"anda{k}")
volante(0, 1.1, -3.78, "volante")
for i, c in enumerate("ABCDEFGHIJKL"): por("lata_branca", caixa(.42, .3, .012, .004), (0, 2.2, -3.74), grupo=f"letra{c}"); por("preto", texto(c, "bebas", .28, .004, 0), (0, 2.1, -3.755), (0, 180, 0), grupo=f"letra{c}")
for x in (-16, -8.5, -1, 4): fluor(x, HT - .14, -22, 90, x != -8.5); 
for x in (-14, 0): tubo("lata_cinza", [(x, HT - .3, -32.8), (x, HT - .3, -12.2)], .08, 9)
papeis(-19, 5, -23.2, -20.6, HS, 16); [cx("papelao", (x, HS + .2, z), (.6, .38, .44), .01, (0, g, 0)) for x, z, g in ((4.9, -31.6, 10), (4.6, -30.9, 60), (-19.3, -21.4, 5))]
# casa de bombas: atras do corredor F, com a caixa 44 e o alcapao
parz(-12, -12, -4, HS, HT, .3, (), AL(HS, TJ), ()); parz(2, -12, -4, HS, HT, .3, (), (), AL(HS, TJ)); parx(-12, 2, -4, HS, HT, .3, (), (), AL(HS, TJ))
def bomba(x, z):
    gira("lata_azul", [(0, 0), (.42, 0), (.42, 1.0), (.36, 1.08), (0, 1.1)], (x, HS + .3, z), 22); cx("concreto", (x, HS + .15, z), (1.2, .3, 1.6), .03); por("lata_azul", torno([(0, 0), (.3, 0), (.34, .1), (.34, .8), (.3, .9), (0, .9)], 20), (x, HS + .8, z + .3), (90, 0, 0)); cil((x, HS + .8, z), .62, 1.6); tubo("lata_v", [(x, HS + 1.4, z), (x, HS + 2.3, z), (x, HS + 2.9, z - .4), (x, HS + 3.2, z - 3.0)], .11, 12, suaviza=5); [tubo("aco_velho", [(x - .05, HS + 1.9 + d, z), (x + .05, HS + 1.9 + d, z)], .17, 12) for d in (0, .3)]
bomba(-10.4, -6.2); bomba(-8.0, -6.2); tubo("lata_v", [(-12, HS + 3.0, -9.2), (2, HS + 3.0, -9.2)], .14, 12); tubo("aco_velho", [(-11.6, HS + .4, -11.6), (1.6, HS + .4, -11.6)], .06, 8) if False else None
AX, AZ = -1.4, -7.2; cx("preto", (AX, HS + .004, AZ), (1.5, .01, 1.5), 0); [cx("aco_velho", (AX + a, HS + .03, AZ + b), (w, .06, d), .01) for a, b, w, d in ((0, .8, 1.7, .12), (0, -.8, 1.7, .12), (.8, 0, .12, 1.7), (-.8, 0, .12, 1.7))]; cx("aco_velho", (AX + .95, HS + .75, AZ), (.05, 1.5, 1.5), .01, (0, 0, -14)); [tubo("lata_a", [(AX + d, HS - .5, AZ - .7), (AX + d, HS + 1.0, AZ - .7), (AX + d, HS + 1.0, AZ - .95), (AX + d, HS, AZ - .95)], .022, 7) for d in (-.25, .25)]
C44 = [-5.9, HS + .45, -9.0]; cx("papelao", (-5.9, HS + .22, -9.0), (.7, .44, .5), .01, (0, 14, 0)); por("preto", texto("44", "bebas", .24, .004, 0), (-5.84, HS + .16, -8.74), (0, 14, 0)); [cx("papel", (-5.9 + rs.normal(0, .02), HS + .45 + i * .004, -9.0 + rs.normal(0, .02)), (.3, .004, .21), 0, (0, 14 + rs.normal(0, 8), 0)) for i in range(9)]; cx("papelao", (-4.6, HS + .22, -9.4), (.7, .44, .5), .01, (0, -20, 0)); cx("preto", (-4.6, HS + .445, -9.4), (.62, .006, .42), 0, (0, -20, 0)); sol((-5.9, HS + .25, -9), (.7, .5, .5)); sol((-4.6, HS + .25, -9.4), (.7, .5, .5))
papeis(-10, 1, -11, -5, HS, 8); cx("lata_verde", (1.7, HS + 1.5, -6), (.3, 1.0, .8), .02); [cx("vermelho", (1.53, HS + 1.7, -6.2 + .2 * i), (.02, .06, .06), .01) for i in range(3)]
# ---------------------------------------------------------------- pecas soltas
SOLTOS = "secretaria_pecas"
for s_, g in ((-1, "portao_e"), (1, "portao_d")):
    for i in range(9): tubo("ferro", [(s_ * (.1 + i * .22), .1, 0), (s_ * (.1 + i * .22), 2.2 + .25 * math.cos((i - 4) / 4 * 1.4), 0)], .014, 6, g=g)
    for y in (.15, 1.1, 2.1): tubo("ferro", [(s_ * .04, y, 0), (s_ * 1.94, y, 0)], .02, 6, g=g)
    gira("latao", [(0, 0), (.16, 0), (.16, .02), (0, .03)], (s_ * 1.0, 1.1, .02), 18, (90, 0, 0), g)
for i in range(7): por("papel", caixa(.21, .002, .29, 0), (0, 0, 0), grupo="folha") if i == 0 else None
json.dump(dict(rampas=RAMPAS, chave=CHAVE, fichario=FICH, caixa=C44, alcapao=[AX, HS, AZ], xf=XF), open(f"{SAI}/secretaria_mapa.json", "w"), default=float) if "confere" not in sys.argv else None
