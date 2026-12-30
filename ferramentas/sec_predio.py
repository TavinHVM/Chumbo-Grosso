# ================================================================ Secretaria Extraordinaria do Frio. frente em z=0 (praca pra z+)
# terreo y0: saguao x-9..9 z-12..0 (pe-direito duplo) | protocolo x9..20 z-22..0 | patio x-20..-9 fechado
# 1o andar y4.2: reparticao x-20..12 z-36..-12 | sala do Carimbo x12..20 z-24..-12 | escada de servico x12..20 z-36..-24 (vai ao subsolo)
# subsolo y-4.2: fichario x6..20 z-24..-14 | arquivo x-20..6 z-33..-12 | casa de bombas x-12..2 z-12..-4
import ast
def _empresta(arq, nomes):
    t = ast.parse(open(f"{AQUI}/{arq}.py").read())
    for no in t.body:
        if isinstance(no, ast.FunctionDef) and no.name in nomes: exec(compile(ast.Module([no], []), arq, "exec"), globals())
_empresta("est_dentro", ("loc", "mesa_esc", "arquivo", "estante")); _texto0 = texto; _empresta("est_predio", ("relogio",)); _empresta("hot_predio", ("lance", "texto")); _empresta("hot_andares", ("papeis", "cad", "tv"))
_empresta("hot_terreo", ("abajur", "sofa_h", "poltrona_h", "mesinha", "radio", "cadeira_m", "palmeira")); _empresta("fri_predio", ("parx", "parz", "laje", "corrimao", "batente")); _empresta("fri_dentro", ("fluor",)); _empresta("hot_rua", ("banco_c",))
_porq, _solq, _cilq = por, sol, cil; _empresta("bar_quarteirao", ("acima", "em_grupo"))
RAMPAS = []; rs = np.random.default_rng(66); H1, HS = 4.2, -4.2
MA = [(.16, "madeira_escura"), (1.5, "granilite"), (None, "desc_branco")]; AL = lambda y, P: [(h_ + y if h_ is not None else None, m_) for h_, m_ in P]
OF = [(.14, "madeira_escura"), (1.25, "parede_verde"), (None, "desc_creme")]; SB = [(.3, "concreto"), (1.4, "desc_azul"), (None, "desc_branco")]
FORA = [(1.0, "granilite"), (None, "desc_branco")]
def piso_(x0, x1, z0, z1, y, mat): por(mat, grade(caixa(x1 - x0, .06, z1 - z0, 0), PASSO), ((x0 + x1) / 2, y - .03, (z0 + z1) / 2))
def forro_(x0, x1, z0, z1, y, mat="teto"): por(mat, grade(caixa(x1 - x0, .08, z1 - z0, 0), PASSO), ((x0 + x1) / 2, y + .04, (z0 + z1) / 2))
# ---------------------------------------------------------------- fachada por dentro e por fora
PF = [(-2.0, 2.0, 0, 3.4)]; JF = [(x - .8, x + .8, 1.0, 3.2) for x in (-7, -4.6, 4.6, 7, 11.5, 14.6, 17.7)]; JF2 = [(x - .8, x + .8, 5.2, 7.6) for x in (-7, -4.6, 0, 4.6, 7)]
parx(-20, 20, 0, 0, 4.2, .5, PF + JF, FORA, AL(0, MA)); parx(-20, 20, 0, 4.2, 8.6, .5, JF2, [(None, "desc_branco")], [(None, "desc_branco")])
for a, b, c, d in JF + JF2:
    for t in (.33, .66): cx("ferro", (a + (b - a) * t, (c + d) / 2, .05), (.04, d - c, .04), 0)
    cx("ferro", ((a + b) / 2, c + (d - c) * .62, .05), (b - a, .04, .04), 0); sol(((a + b) / 2, (c + d) / 2, 0), (b - a, d - c, .1)); cx("creme", ((a + b) / 2, c - .05, .3), (b - a + .3, .1, .3), .02)
for s_ in (-1, 1): q = loc(s_ * 2.0, .1, s_ * 72); por("lata_verde", caixa(1.9, 3.3, .07, .01), q(-s_ * .95, 1.68, 0), (0, s_ * 72, 0)); por("latao", caixa(.06, .9, .07, .01), q(-s_ * 1.7, 1.4, .06), (0, s_ * 72, 0)); sol((s_ * 2.35, 1.7, .95), (.5, 3.4, 1.8)); cx("lata_verde", (s_ * 1.95, 1.7, .12), (.14, 3.4, .42), 0)
piso_(-9, 9, .2, 5, .02, "granilite"); [cx("granilite", (0, -.06 - i * .14, 5.1 + i * .32), (14, .14, .34), .01, div=PASSO) for i in range(3)]; sol((0, 1.5, 3.6), (18, 3, .3))   # ninguem volta pra praca
[arvore(x, z, 7.5, 400 + i, 3.0, 420) for i, (x, z) in enumerate(((-9, 17), (10, 19), (-2, 30), (18, 28)))]; predios([(-40, 60, 13, 12, 62, 0), (-16, 72, 12, 11, 84, 1), (12, 66, 14, 12, 70, 2), (36, 74, 12, 12, 92, 0)])
for x, z, on in ((-7.6, 8.2, 1), (7.6, 8.2, 0), (-1, 25, 1), (14, 21, 1)):
    gira("ferro", [(.2, 0), (.2, .12), (.12, .3), (.085, .6), (.06, 1.2), (.05, 3.8), (.09, 3.86), (.05, 3.95), (.07, 4.0), (0, 4.02)], (x, 0, z), 14); por("luz_globo" if on else "branco", esfera(.21, 16, 10), (x, 4.2, z)); (lamp((x, 4.2, z), "ffd49a", 5.0, 13, gente=.5) if on else None)
exec(open(f"{AQUI}/fachada.py").read())   # do outro lado da rua: a cidade que ele acabou de atravessar
fachadao((24, 37), (2, 37), 3, "desc_creme", 5, vit={1: 2}); fachadao((2, 37), (-21, 37), 4, "desc_azul", 9, vit={2: 1}); fachadao((-21, 37), (-33, 30), 2, "ocre", 2)
_INF = np.load(AQUI + "/materia/inflavel.npz"); MAT["fig_inflavel"] = ["fig", 1, "inflavel", .42, 0, .12, 0]; _MU = _INF["m"].astype(float) if "m" in _INF else _INF["v"] * [1, .2, 1]; por("fig_inflavel", (_MU - [0, _MU[:, 1].min(), _MU[:, 2].mean()], _INF["f"].tolist(), [[(u, 1 - v) for u, v in f] for f in _INF["uv"].reshape(-1, 4, 2).tolist()]), (-1.0, .02, 13.5), (0, 150, 0))   # o tamandua da praca, murcho, com o focinho virado pra porta
# ---------------------------------------------------------------- saguao
piso_(-9, 9, -12, 0, .0, "granilite"); [por("preto", caixa(.3, .008, 11.6, 0), (x, .004, -6)) for x in (-8.4, 8.4)]; [por("preto", caixa(16.5, .008, .3, 0), (0, .004, z)) for z in (-.5, -11.5)]
for i in range(24): a = i * pi / 12; por("latao" if i % 2 else "preto", placa([(.9, -.09), (1.9, 0), (.9, .09)], .008), (0, .004, -3.0), (-90, 0, i * 15))   # floco de neve no piso
parz(9, -12, 0, 0, 8.6, .3, [(-5.6, -3.2, 0, 2.7)], AL(0, OF), AL(0, MA)); parz(-9, -12, 0, 0, 8.6, .3, [(-5.4, -4.2, 0, 2.3)], (), AL(0, MA)) if False else parz(-9, -12, 0, 0, 8.6, .3, [], AL(0, MA), ()); forro_(-9, 9, -12, 0, 8.6)
batente("z", 9, -5.6, -3.2, 2.7, .3, "latao"); por("latao", texto("PROTOCOLO", "bebas", .42, .02, .003), (8.82, 2.95, -4.4), (0, 270, 0)); porta_fixa(-8.84, -4.6, 0, 90, None, "madeira", 1.1, h_=2.2, marco="latao"); por("latao", texto("GABINETE", "bebas", .3, .02, .003), (-8.82, 2.62, -4.6), (0, 90, 0)); por("preto", texto("só com hora marcada", "yellowtail", .16, .01, 0), (-8.8, 2.44, -4.6), (0, 90, 0))
for x, z in ((-5.4, -4.0), (5.4, -4.0), (-5.4, -9.4), (5.4, -9.4)): gira("granilite", [(.5, 0), (.5, .3), (.42, .4), (.38, .5), (.36, 7.6), (.46, 7.8), (.6, 8.2), (.6, 8.6)], (x, 0, z), 26); cil((x, 2, z), .42, 4)
# grande escada: z -5.4 y0 ate z -12 y4.2, com portao embaixo
lance(-2.0, 2.0, -5.2, 0, -11.9, 4.2, "granilite", 24, (1, 1)); [sol((x, 1.6 + k * 1.0, -7.2 - k * 1.7), (.12, 2.6, 1.8)) for x in (-2.05, 2.05) for k in range(3)]; [cx("granilite", (x, .7, -5.2), (.36, 1.4, .36), .04, seg=2) for x in (-2.15, 2.15)]; [por("luz_globo", esfera(.2, 14, 9), (x, 1.62, -5.2)) for x in (-2.15, 2.15)]
por("desc_branco", grade(caixa(4.4, 4.0, .16, 0), PASSO), (0, 2.0, -12.0)) if False else None; parx(-9, 9, -12, 0, 4.0, .3, (), AL(0, MA), ())
# mural: operario de quatro metros segurando um picole
MX = -8.8
def m_(mat, P, prof=0.): por(mat, placa(P, .05, ch=.004), (MX + .05 + prof, 0, -8.4), (0, 90, 0))
m_("ocre", arred(-2.9, 2.9, 2.9, 8.0, .1, 2)); [m_("lata_a", [(-.25 + 3.4 * math.cos(a), 5.4 + 3.0 * math.sin(a)) if k == 1 else (.0 + .1 * k, 5.4) for k, a in ((0, a0), (1, a0), (1, a0 + .13))], .02) for a0 in np.arange(.1, 3.0, .3)]
m_("azul", [(-1.5, 2.95), (-1.3, 5.4), (-.9, 5.9), (.5, 5.9), (1.0, 5.4), (1.2, 2.95)], .04); m_("creme", [(-.45, 5.9), (-.5, 6.9), (-.2, 7.2), (.3, 7.2), (.55, 6.8), (.5, 6.4), (.62, 6.25), (.35, 5.9)], .06); m_("vermelho", [(-.62, 6.95), (-.55, 7.4), (.1, 7.62), (.62, 7.3), (.9, 7.0), (.55, 6.95)], .08); m_("azul", [(.7, 5.7), (1.7, 5.9), (2.0, 6.5), (1.65, 6.6), (1.4, 6.2), (.6, 5.2)], .07); m_("creme", arred(1.6, 6.45, 2.1, 6.95, .15, 4), .09)
m_("madeira", arred(1.78, 6.6, 1.9, 7.15, .04, 3), .1); m_("vermelho", arred(1.5, 7.0, 2.2, 7.95, .3, 6, (.2, .2, 1, 1)), .11); m_("branco", arred(1.62, 7.15, 1.72, 7.7, .04, 3), .14); m_("preto", [(-1.4, 2.95), (-1.35, 3.5), (1.15, 3.5), (1.2, 2.95)], .06)
por("latao", texto("O FRIO É DO POVO", "bebas", .5, .03, .004), (MX + .1, 2.35, -8.4), (0, 90, 0))
# arvore de natal de clipe e busto coberto
def pinheiro(x, z, alt, raio, y0=.45, seed=12, g="fixo_v"):
    """pinheiro de natal de plastico: galho por galho, com agulha, meio torto e ralo embaixo"""
    r = np.random.default_rng(seed); por("caixote", cano([(x, .3, z), (x + .01, alt * .6, z), (x, alt, z)], [.035, .028, .01], 7), grupo=g); V, F, W, G = [], [], [], []
    for i in range(330):
        t = (i / 330) ** .85; y = y0 + (alt - y0 - .06) * t; L = raio * (1 - t) ** .92 * r.uniform(.82, 1.08) + .07; a = i * 2.399963 + r.normal(0, .12); d = np.array([math.cos(a), 0, math.sin(a)]); lado = np.array([-math.sin(a), 0, math.cos(a)]); n = max(3, int(L / .07)); sobe = .30 * L * (1 if t > .75 else r.uniform(-.2, .5))
        for k in range(n + 1):
            u = k / n; p = np.array([x, y, z]) + d * L * u + np.array([0, sobe * u - .34 * L * u * u, 0]); s_ = (.125 if k < n else .08) * (1 - .3 * u)
            for q in range(6):   # agulha: triangulo fino pra cada lado
                b = q * 2 * pi / 6 + k * 1.3 + i; e = lado * math.cos(b) + np.array([0, 1, 0]) * math.sin(b); c = p + (e * .8 + d * .55) * s_ * r.uniform(.8, 1.2); w = np.cross(e, d) * .010 + d * .010; m_ = len(V); V += [p - w, p + w, c]; F.append([m_, m_ + 1, m_ + 2])
    por("planta", dois_lados(np.array(V), F), grupo=g); C_, FC = [], []; yc = np.linspace(y0 - .02, alt - .25, 9)   # miolo escuro, pra nao ver a parede atravessando
    for j, y in enumerate(yc): C_ += [(x + raio * .60 * (1 - (y - y0) / (alt - y0)) * (1 + .22 * math.sin(k * 2.7 + j * 1.9)) * math.cos(k * pi / 7), y, z + raio * .60 * (1 - (y - y0) / (alt - y0)) * (1 + .22 * math.sin(k * 2.7 + j * 1.9)) * math.sin(k * pi / 7)) for k in range(14)]
    FC = [[j * 14 + k, (j + 1) * 14 + k, (j + 1) * 14 + (k + 1) % 14, j * 14 + (k + 1) % 14] for j in range(8) for k in range(14)]; por("folha_e", (np.array(C_), FC, None), grupo=g)
    for i in range(34): t = (i + .5) / 34; a = i * 2.4 + 1; R_ = raio * (1 - t) ** .92 + .05; y = y0 + (alt - y0) * t - .20 * (1 - t); por(("vermelho", "latao", "vermelho", "inox")[i % 4], esfera(.036 + .012 * (i % 3), 12, 8), (x + R_ * math.cos(a), y, z + R_ * math.sin(a)), grupo=g)
    por("latao", placa([(.14 * (1 if k % 2 else .42) * math.sin(k * pi / 5), .14 * (1 if k % 2 else .42) * math.cos(k * pi / 5)) for k in range(10)], .02), (x, alt + .1, z), (0, 20, 184), grupo=g)
pinheiro(6.6, -2.0, 3.2, 1.08); [cx("inox", (6.6 + r_ * math.cos(a), y, -2.0 + r_ * math.sin(a)), (.05, .1, .012), .004, (rs.random() * 60, -math.degrees(a) + 90, rs.random() * 90)) for a, y, r_ in ((rs.random() * 6.28, y_, 1.02 * (1 - (y_ - .5) / 2.9) ** 1.0 + .06) for y_ in rs.uniform(.6, 3.0, 220))]; gira("vermelho", [(0, 0), (.4, 0), (.45, .5), (0, .5)], (6.6, 0, -2.0), 16); cil((6.6, 1, -2), .9, 2); [cx(m__, (6.6 + dx, h_ / 2, -2.0 + dz), (w, h_, w * .8), .01, (0, g, 0)) for m__, dx, dz, w, h_, g in (("vermelho", 1.1, .7, .4, .3, 20), ("latao", -.9, .9, .3, .24, -12), ("verde", .4, 1.2, .36, .2, 40))]
gira("granilite", [(.4, 0), (.4, .1), (.28, .16), (.26, 1.1), (.36, 1.2), (0, 1.2)], (-6.6, 0, -2.0), 20); _PB = np.load(AQUI + "/materia/panos.npz"); por("lencol", dois_lados(_PB["busto_v"].astype(float), [list(f_) for f_ in _PB["busto_f"]]), (-6.6, 0, -2.0), (0, 60, 0), grupo="fixo_v"); cil((-6.6, .8, -2), .38, 1.6); banco_c(-3.2, -.9, 0) if False else None; acima(0, sofa_h, 7.9, -8.2, 270, "couro_verde", 1.9); acima(0, sofa_h, -7.9 + .0, -1.0 - .0, 90, "couro_verde", 1.4) if False else None
gira("latao", [(.05, 6.9), (.9, 6.7), (1.1, 6.9), (1.0, 7.0), (.1, 7.1)], (0, 0, -3.4), 30); [por("luz_globo", esfera(.12, 12, 8), (.95 * math.cos(a), 6.75, -3.4 + .95 * math.sin(a))) for a in np.arange(0, 6.2, pi / 4)]; tubo("latao", [(0, 7.0, -3.4), (0, 8.6, -3.4)], .02, 6)
papeis(-7, 7, -11, -1, .0, 7)
# galeria do andar de cima, com guarda-corpo
corrimao([(-9, 4.2, -12.05), (-2.05, 4.2, -12.05)], .5, "latao", 1.0); corrimao([(2.05, 4.2, -12.05), (9, 4.2, -12.05)], .5, "latao", 1.0); sol((-5.5, 4.7, -12.05), (7, 1.0, .08)); sol((5.5, 4.7, -12.05), (7, 1.0, .08))
# ---------------------------------------------------------------- protocolo: guiches, bancos, painel de senha
piso_(9, 20, -22, 0, .0, "piso_b"); parz(20, -22, 0, 0, 4.0, .3, (), (), AL(0, OF)); parx(9, 20, -22, 0, 4.0, .3, (), AL(0, OF), ()); parz(9, -22, -12, 0, 4.0, .3, (), AL(0, OF), ()); forro_(9, 20, -22, 0, 3.985)
GZ = -13.0   # linha dos guiches, de parede a parede com portinhola no fim
def guiche(x, n):
    cx("madeira", (x, .54, GZ), (1.9, 1.08, .12), .01, div=PASSO); cx("granilite", (x, 1.1, GZ), (1.96, .06, .7), .015, seg=2); [cx("madeira_escura", (x + d, 1.75, GZ), (.08, 1.3, .1), .01) for d in (-.95, .95)]; cx("madeira_escura", (x, 2.44, GZ), (1.98, .12, .12), .01); por("latao", texto(str(n), "bebas", .34, .02, .002), (x, 2.55, GZ + .04)); sol((x, .55, GZ), (1.96, 1.1, .4))
    V = [(x - .9 + i * .1, 2.36 - (.5 if j else 0) - .05 * abs(math.sin(i * 1.3)) * j, GZ + .03 * math.sin(i * 2)) for i in range(19) for j in (0, 1)]; por("lencol", dois_lados(np.array(V), [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(18)])); por("inox", torno([(0, 0), (.05, 0), (.05, .02), (.02, .05), (0, .06)], 12), (x + .6, 1.13, GZ + .15)); [cx("papel", (x - .3 + rs.normal(0, .08), 1.135 + k * .004, GZ - .1 + rs.normal(0, .03)), (.21, .003, .3), 0, (0, rs.normal(0, 20), 0)) for k in range(6)]
for i in range(4): guiche(10.2 + i * 2.05, i + 1)
cx("madeira", (18.3, .5, GZ), (1.0, 1.0, .06), .01) if False else None; [cx("madeira_escura", (x, .6, GZ), (.12, 1.2, .3), .02) for x in (17.45,)]; sol((17.45, .6, GZ), (.12, 1.2, .3))
for z in (-2.9, -6.0, -9.2):   # bancos de espera: tres fileiras com folga pra correr entre elas, e um corredor largo no meio
    for x in ((12.0, 17.0) if z != -6.0 else (12.0,)): cx("madeira", (x, .44, z), (2.5, .05, .42), .01, div=PASSO); cx("madeira", (x, .8, z + .22), (2.5, .4, .04), .01, (-8, 0, 0)); [cx("ferro", (x + d, .22, z), (.05, .44, .4), .008) for d in (-1.1, 1.1)]; sol((x, .5, z + .05), (2.5, 1.0, .5))
q = loc(17.1, -6.3, 24); cx("madeira", q(0, .25, 0), (2.5, .05, .42), .01, (90, 24, 0)); cx("madeira", q(0, .045, .38), (2.5, .4, .04), .01, (82, 24, 0)); [cx("ferro", q(d, .25, -.2), (.05, .4, .42), .008, (0, 24, 0)) for d in (-1.1, 1.1)]      # um banco virado de costas
sol((17.1, .25, -6.35), (2.5, .5, .45), 24); cx("preto", (14, 3.1, GZ + .1), (1.6, .74, .2), .03, seg=2); cx("vermelho", (14, 3.36, GZ + .21), (1.3, .02, .01), 0); por("branco", texto("SENHA", "bebas", .16, .004, 0), (14, 3.37, GZ + .215)); [tubo("ferro", [(14 + d, 3.45, GZ + .1), (14 + d, 4.0, GZ + .1)], .02, 6) for d in (-.6, .6)]
for z in (-15.6, -18.4):
    for x in ((11.4, 17.2) if z > -17 else (11.4, 14.6, 17.8)): mesa_esc(x, z, 180 if z > -17 else 0); cad(x + .1, z - .9 if z > -17 else z + .9, 0, 0)
[arquivo(10.0 + i * .5, -21.4, 0, ("lata_verde", "lata_cinza")[i % 2], (-1, 2, -1, 0, -1)[i % 5]) for i in range(8)]; estante(18.4, -21.6, 0, 2.6, 2.4); papeis(9.6, 19, -21, -1, .0, 26); cx("papelao", (19.8, 1.6, -5), (.03, 1.2, 2.0), .005); [cx("papel", (19.77, 1.6 + dy, -5 + dz), (.006, .3, .21), 0, (g, 0, 0)) for dy, dz, g in ((.3, -.6, 3), (.28, .1, -4), (-.2, .5, 2), (-.22, -.3, -6))]
CHAVE = [18.4, 1.2, GZ - 2.6]; cx("lata_cinza", (19.76, 1.55, GZ - 2.6), (.1, .7, .5), .01); [cx("latao", (19.69, 1.75 - .16 * (i // 4), GZ - 2.75 + .11 * (i % 4)), (.012, .07, .03), .003) for i in range(12) if i != 6]
for z in (-3, -9, -16, -20): fluor(14.5, 3.86, z, 0, z != -9)
# ---------------------------------------------------------------- primeiro andar: reparticao de quarenta mesas
laje(-20, 12, -36, -12, H1 - .2, "taco_g", .2); laje(12, 20, -27.6, -12, H1 - .2, "taco_g", .2); forro_(-20, 20, -36, -12, 8.2); JP = [(z, z + 1.6, H1 + .9, H1 + 2.9) for z in (-34.6, -31.4, -28.2, -25.0, -21.8, -18.6, -15.4)]
parz(-20, -36, -12, H1, 8.2, .4, JP, AL(H1, OF), [(None, "desc_branco")]); parx(-20, 20, -36, H1, 8.2, .4, (), AL(H1, OF), ()); parz(20, -36, -12, H1, 8.2, .3, (), (), AL(H1, OF)); parx(-20, -9, -12, H1, 8.2, .3, (), (), AL(H1, OF)); parx(9, 20, -12, H1, 8.2, .3, (), (), AL(H1, OF)); parx(-9, 9, -12, 7.6, 8.2, .3, (), (), AL(H1, [(None, "desc_creme")]))
for a, b, c, d in JP: [cx("ferro", (-20, (c + d) / 2, a + (b - a) * t), (.04, d - c, .04), 0) for t in (.02, .5, .98)]; cx("ferro", (-20, c + 1.2, (a + b) / 2), (.04, .04, b - a), 0); sol((-20, (c + d) / 2, (a + b) / 2), (.1, d - c, b - a)); por("lencol", dois_lados(np.array([(-19.7 + (.14 + .35 * (1 - j / 2)) * abs(math.sin(i * .9 + a)), d - .1 - (2 - j) * 1.0, a - .1 + i * .3) for i in range(7) for j in (0, 1, 2)]), [[3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j] for i in range(6) for j in range(2)]))
parz(12, -24, -12, H1, 8.2, .16, [(-20.4, -19.0, H1, H1 + 2.2), (-17.6, -13.0, H1 + 1.1, H1 + 2.4)], AL(H1, OF), AL(H1, OF), reveste="madeira"); parx(12, 20, -24, H1, 8.2, .2, (), AL(H1, OF), AL(H1, OF)); parz(12, -36, -24, H1, 8.2, .16, [(-26.6, -25.2, H1, H1 + 2.2)], AL(H1, SB), AL(H1, OF), reveste="madeira"); batente("z", 12, -26.6, -25.2, H1 + 2.2, .16, "madeira_escura", H1); batente("z", 12, -20.4, -19.0, H1 + 2.2, .16, "madeira_escura", H1); por("vermelho", texto("SERVIÇO", "bebas", .24, .01, 0), (11.88, H1 + 2.4, -25.9), (0, 270, 0)); por("preto", texto("REPROGRAFIA", "bebas", .24, .01, 0), (11.88, H1 + 2.4, -19.7), (0, 270, 0)); [cx("ferro", (12, H1 + 1.75, z), (.05, 1.3, .05), 0) for z in (-16.1, -14.5)]; sol((12, H1 + 1.75, -15.3), (.08, 1.3, 4.6))
def maquina_e(x, z, ry, y):
    q = loc(x, z, ry, y); g = (0, ry, 0); por(("lata_verde", "lata_cinza", "preto")[int(abs(x * 3 + z)) % 3], caixa(.36, .1, .34, .03, 2), q(0, .05, 0), g); por("preto", caixa(.3, .05, .16, .01), q(0, .1, .06), (12, ry, 0)); gira("borracha", [(0, 0), (.03, 0), (.03, .42), (0, .42)], q(-.21, .17, -.1), 10, (0, ry, -90)); por("papel", quadro(.21, .2), q(0, .3, -.11), (-12, ry, 0))
MS = []
for i, x in enumerate((-16.9, -12.8, -8.7, -4.6, 4.4, 8.4)):      # 2,5 m entre as filas, e uma avenida em z -20 que leva na porta do Carimbo
    for j, z in enumerate((-33.6, -30.4, -27.2, -24.0, -20.8, -17.4, -14.4)):
        if j == 4 or (i, j) in ((1, 5), (3, 2), (4, 5), (0, 0), (5, 0), (2, 6)): continue
        ry = 0 if j % 2 else 180; ry += rs.normal(0, 3); MS.append((x, z, ry))
def mesa_r(x, z, ry, k):
    q = loc(x, z, ry, H1); g = (0, ry, 0); m0 = ("madeira", "madeira_escura", "lata_cinza")[k % 3]; por(m0, caixa(1.5, .05, .78, .01), q(0, .75, 0), g); por(m0, caixa(.42, .66, .7, .01), q(.5, .4, 0), g); [por("ferro", caixa(.04, .74, .04, 0), q(-.7, .37, d), g) for d in (-.34, .34)]; [por("latao" if k % 2 else "preto", caixa(.12, .02, .02, .004), q(.5, .2 + i * .2, .36), g) for i in range(3)]; por(m0, caixa(.9, .4, .03, .005), q(-.2, .5, -.34), g); sol(q(0, .4, 0), (1.5, .8, .78), ry)
    if k % 5 != 3: maquina_e(*[q(-.25, 0, .0)[i] for i in (0, 2)], ry, H1 + .775)
    for n_ in range(int(rs.integers(1, 4))): u = rs.uniform(-.1, .6); h_ = rs.uniform(.03, .22); por("papel", caixa(.22, h_, .3, .004), q(u, .775 + h_ / 2, rs.uniform(-.2, .15)), (0, ry + rs.normal(0, 12), 0))
    if k % 4 == 1: por("preto", caixa(.2, .08, .18, .03, 2), q(.55, .82, -.15), g); por("preto", caixa(.22, .04, .05, .015), q(.55, .89, -.15), g)
    if k % 7 == 2: xx, _, zz = q(.45, 0, .1); abajur(xx, H1 + .775, zz, k % 14 == 2, "couro_verde", .7)
for k, (x, z, ry) in enumerate(MS): mesa_r(x, z, ry, k); a, _, b = loc(x, z, ry)(rs.normal(0, .12), 0, .78 + rs.random() * .3); cad(a, b, ry + 180 + rs.normal(0, 18), H1, k % 9 == 4)
for x, z in ((-9.4, -29), (-9.4, -19.4), (6.2, -22.4), (-1, -31.5), (1.8, -15), (-16, -22.4)): gira("lata_branca", [(0, H1 + 3.2), (.12, H1 + 3.22), (.1, H1 + 3.4), (0, H1 + 3.4)], (x, 0, z), 12); [cx("lata_branca", (x + .5 * math.cos(a), H1 + 3.25, z + .5 * math.sin(a)), (.8, .012, .14), .003, (8, -math.degrees(a), 0)) for a in (0, 1.57, 3.14, 4.71)]; tubo("lata_branca", [(x, H1 + 3.4, z), (x, 8.2, z)], .012, 5)
[acima(H1, arquivo, -19.6 + .0, z, 90, ("lata_verde", "lata_cinza", "lata_a")[i % 3], (-1, 0, -1, 2)[i % 4]) for i, z in enumerate((-33.0, -29.8, -23.4, -20.2, -17.0))]; [acima(H1, arquivo, -18 + i * .5, -35.6, 0, ("lata_verde", "lata_cinza")[i % 2], (-1, -1, 1)[i % 3]) for i in range(14)]; [acima(H1, arquivo, -1 + i * .5, -35.6, 0, "lata_cinza", (-1, 2, -1)[i % 3]) for i in range(10)]
[parz(x, -28.6, -25.4, H1, H1 + 1.6, .06, (), [(None, "tabua_verde")], [(None, "tabua_verde")]) for x in (-10.75, 6.4)]; [parx(a, b, z, H1, H1 + 1.6, .06, (), [(None, "tabua_verde")], [(None, "tabua_verde")]) for a, b, z in ((-14.2, -11.0, -20.5), (-3, .6, -25.6), (3.4, 6.2, -28.6), (4.2, 7.0, -20.9))]; papeis(-19, 11, -35, -13, H1, 60)
for x in (-14, -4, 6):
    for z in (-32, -24, -16): fluor(x, 8.06, z, 0, (x, z) in ((-14, -24), (-4, -16), (6, -32), (6, -16), (-4, -32)))
por("vermelho", texto("META DE AGOSTO: DEZEMBRO", "bebas", .5, .02, 0), (-6, H1 + 2.9, -35.76)); [fig("mapa", (3.6, H1 + 2.2, -35.76), 1.8, 1.2)]
# sala do Carimbo
def xerox():
    por("lata_branca", grade(caixa(1.3, .95, .75, .03, 2), PASSO), (18.8, .5, -13.2)); por("lata_azul", caixa(1.3, .14, .78, .03, 2), (18.8, 1.04, -13.2)); por("luz_verde", caixa(1.0, .015, .02, 0), (18.8, .985, -12.8)); por("preto", caixa(.4, .02, .2, .004), (18.4, 1.12, -12.95)); sol((18.8, .55, -13.2), (1.3, 1.1, .8)); por("lata_cinza", caixa(.3, .03, .5, .005), (18.0, .7, -13.2), (0, 0, 10))
    por("lata_a", caixa(.9, 1.5, .6, .03, 2), (19.5, .75, -17.6), (0, 0, 0)); por("luz_quente", caixa(.02, .9, .4, 0), (19.03, .9, -17.6)); [por("papel", caixa(.012, .28, .2, 0), (19.0, .7 + .33 * i, -17.7 + .2 * (i % 2)), (0, 0, 0)) for i in range(3)]; sol((19.5, .75, -17.6), (.9, 1.5, .7))
    mesa_esc(15.6, -16.4, 90); cad(14.6, -16.4, 90, 0); gira("vermelho", [(0, 0), (.055, 0), (.06, .02), (.06, .24), (.04, .28), (.045, .34), (0, .35)], (15.7, .79, -15.9), 14); [gira(("madeira", "vermelho", "latao")[i % 3], [(0, .0), (.028, 0), (.028, .02), (.01, .03), (.014, .08), (0, .09)], (15.4 + .09 * (i % 4), .79, -16.9 + .1 * (i // 4)), 10) for i in range(11)]; estante(16, -23.6, 0, 3.0, 2.6); estante(12.5, -22.6, 90, 1.8, 2.4); [cx("papelao", (18.6 + .05 * i, .2 + .4 * i, -22.8), (.6, .38, .44), .01, (0, i * 9, 0)) for i in range(3)]; sol((18.6, .6, -22.8), (.7, 1.2, .5))
    porta_fixa(19.81, -20.4, 0, 270, None, "tinta_porta", .92); por("preto", texto("COPA", "bebas", .2, .01, 0), (19.74, 2.36, -20.4), (0, 270, 0)); papeis(12.6, 19, -23, -13, 0, 9); por("carpete_m", caixa(3, .02, 2.2, .004), (16, .01, -18.8))
acima(H1, xerox); fluor(16, 8.06, -18, 0, True)
# ---------------------------------------------------------------- escada de servico x12..20 z-36..-24: 1o andar > terreo > subsolo
for k, y in enumerate((H1, 0.0)):
    lance(16.3, 19.86, -27.6, y, -32.2, y - 2.1, "concreto", 13, (2, 2)); laje(12.0, 20.0, -36.0, -32.2, y - 2.1 - .16, "concreto"); lance(12.1, 15.9, -32.2, y - 2.1, -27.6, y - 4.2, "concreto", 13, (2, 2))
    sol((16.1, y - 1.6, -29.9), (.4, 5.2, 4.6))
# a parede do meio vai do subsolo ate a altura do peito la em cima, inteira: nada boia
por("desc_azul", grade(caixa(.4, H1 + 1.05 - HS, 4.62, .012), PASSO), (16.1, (H1 + 1.05 + HS) / 2, -29.9)); cx("concreto", (16.1, H1 + 1.09, -29.9), (.5, .08, 4.72), .015, seg=2, div=PASSO)
# em cima, a beira do vao tem guarda-corpo
corrimao([(12.1, H1, -27.52), (15.9, H1, -27.52)], .32, "ferro", 1.0); tubo("madeira", [(12.1, H1 + 1.03, -27.52), (15.9, H1 + 1.03, -27.52)], .032, 9); sol((14.0, H1 + .55, -27.52), (3.8, 1.1, .08))
laje(12, 20, -27.6, -24, -.2, "concreto", .2); parz(12, -36, -24, HS, H1 - .2, .2, [(-26.8, -25.2, HS, HS + 2.2)] if False else [], AL(HS, SB), ()); parz(20, -36, -24, HS, H1 - .2, .3, (), (), AL(HS, SB)); parx(12, 20, -36, HS, H1, .3, (), AL(HS, SB), ()); parx(12, 20, -24, 0, H1 - .2, .2, (), (), AL(0, SB)); porta_fixa(18, -24.11, 0, 180, None, "lata_v", 1.0, marco="lata_cinza", ferro=True); por("branco", texto("SAÍDA", "bebas", .24, .004, 0), (18, 2.36, -24.15), (0, 180, 0)); None
por("branco", texto("ARQUIVO MORTO", "bebas", .5, .004, 0), (12.12, HS + 2.2, -29.8), (0, 90, 0)); fluor(16, 3.0 - .1, -26, 0, True); fluor(15, -1.4 + .8, -34.5, 0, True) if False else None
