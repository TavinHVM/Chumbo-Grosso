# ================================================================ Praca Civica, sexta, meia-noite. centro em (0,0), z+ e o norte (Avenida Goias)
import ast
def _empresta(arq, nomes):
    t = ast.parse(open(f"{AQUI}/{arq}.py").read())
    for no in t.body:
        if isinstance(no, ast.FunctionDef) and no.name in nomes: exec(compile(ast.Module([no], []), arq, "exec"), globals())
_texto0 = texto
_empresta("est_dentro", ("loc", "mesa_esc", "arquivo", "estante")); _empresta("est_predio", ("relogio",)); _empresta("hot_predio", ("lance", "texto")); _empresta("hot_andares", ("cama", "guarda_roupa", "tv", "papeis", "cad"))
_empresta("hot_terreo", ("abajur", "sofa_h", "poltrona_h", "mesinha", "radio", "cadeira_m")); _empresta("hot_rua", ("orelhao", "banco_c")); _empresta("fri_predio", ("parx", "parz", "laje", "corrimao", "batente"))
_porq, _solq, _cilq = por, sol, cil; _empresta("bar_quarteirao", ("acima", "em_grupo"))
RAMPAS, RAMPAS_X, POSTES, FOLHAS = [], [], [], []
rp = np.random.default_rng(55)
circ = lambda r, n=48, a0=0., a1=2 * pi: [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(a0, a1, n, endpoint=a1 - a0 < 6.28)]
def deitado(mat, P, y, esp=.06, passo=1.4, ch=0.):
    """poligono (x, z) deitado no chao, com o topo em y"""
    por(mat, grade(placa([(x, -z) for x, z in P][::-1], esp, ch=ch), passo) if passo else placa([(x, -z) for x, z in P][::-1], esp, ch=ch), (0, y - esp / 2, 0), (-90, 0, 0))
def anel(mat, r0, r1, y, a0=0., a1=2 * pi, esp=.05, n=60):
    A = circ(r1, n, a0, a1) if a1 - a0 < 6.28 else circ(r1, n); V, F, UV = [], [], []; k = np.linspace(a0, a1, n)
    m_ = max(1, round((r1 - r0) / 1.1)); R = np.linspace(r0, r1, m_ + 1)
    for a in k:
        for r in R: V.append((r * math.cos(a), y, r * math.sin(a)))
    for i in range(n - 1):
        for j in range(m_): q = i * (m_ + 1) + j; F.append([q, q + m_ + 1, q + m_ + 2, q + 1]); UV.append([(V[u][0], V[u][2]) for u in F[-1]])
    por(mat, (np.array(V), [f[::-1] for f in F] if False else F, UV))
    for r, s_ in ((r0, -1), (r1, 1)):   # espelho da guia
        P = [(r * math.cos(a), r * math.sin(a)) for a in k]; V2 = [(x, h_, z) for x, z in P for h_ in (0, y)]; F2 = [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n - 1)]; por("concreto", dois_lados(np.array(V2), F2))

# ---------------------------------------------------------------- chao: guia da calcada, faixa de pedra em volta, canteiros
for r in (34.2, 43.6):
    for i in range(int(2 * pi * r / 1.6)):
        a = i * 1.6 / r
        if r > 40 and 1.15 < a < 2.0: continue
        por("concreto", caixa(1.56, .16, .18, .02), (r * math.cos(a), .04, r * math.sin(a)), (0, -math.degrees(a) + 90, 0))
for r, l in ((10.6, .16), (13.4, .16), (30.2, .16), (33.0, .16)): anel("branco", r, r + l, .012, n=140)
for i in range(72):   # raios de pedra portuguesa entre os dois circulos
    a = i * 2 * pi / 72
    if i % 2: por("preto", caixa(2.3, .006, .34, 0), (12.05 * math.cos(a), .006, 12.05 * math.sin(a)), (0, -math.degrees(a), 0)); por("preto", caixa(2.4, .006, .5, 0), (31.7 * math.cos(a), .006, 31.7 * math.sin(a)), (0, -math.degrees(a), 0))
CAM = 3.0   # meia largura dos caminhos
def gramado(k):
    """um quarto de canteiro entre os caminhos em cruz"""
    a0 = k * pi / 2; r0, r1 = 14.4, 29.4; e0 = math.asin(CAM / r0); e1 = math.asin(CAM / r1); n = 26
    V, F, UV = [], [], []; m_ = 12
    for i in range(m_ + 1):
        r = r0 + (r1 - r0) * i / m_; e = math.asin(CAM / r)
        for j in range(n + 1): a = a0 + e + (pi / 2 - 2 * e) * j / n; V.append((r * math.cos(a), .11 + .1 * math.sin(pi * i / m_) + .015 * math.sin(a * 23 + r), r * math.sin(a)))
    for i in range(m_):
        for j in range(n): q = i * (n + 1) + j; F.append([q, q + 1, q + n + 2, q + n + 1]); UV.append([(V[u][0], V[u][2]) for u in F[-1]])
    por("grama", (np.array(V), F, UV)); b = [tuple(np.array(V[u])[[0, 2]]) for u in [j for j in range(n + 1)] + [i * (n + 1) + n for i in range(1, m_ + 1)] + [m_ * (n + 1) + j for j in range(n - 1, -1, -1)] + [i * (n + 1) for i in range(m_ - 1, 0, -1)]]
    tubo("concreto", [(x, .07, z) for x, z in b], .09, 6, fechado=True)
    for _ in range(0):   # tufo de mato
        r = r0 + .4 + (r1 - r0 - .8) * rp.random(); e = math.asin(CAM / r) + .02; a = a0 + e + (pi / 2 - 2 * e) * rp.random(); FOLHAS.append((r * math.cos(a), .2, r * math.sin(a), .12 + .12 * rp.random()))
for k in range(4): gramado(k)
V, F, UV = [], [], []
for x, y, z, s_ in FOLHAS:
    for g in (0, 90):
        M = rot(0, g + rp.random() * 60, 0); n = len(V); V += [np.array((x, y, z)) + M @ np.array(q) * s_ for q in ((-1, -.4, 0), (1, -.4, 0), (1, 1.4, 0), (-1, 1.4, 0))]; F.append([n, n + 1, n + 2, n + 3]); UV.append([(0, 1), (1, 1), (1, 0), (0, 0)])
por("folhagem", (np.array(V), F, UV)) if V else None
def cerca_viva(x, z, L, ry, h_=1.05, w=.8):
    """canteiro aparado: miolo escuro e folha por fora. da pra se esconder atras"""
    q = loc(x, z, ry); por("planta", caixa(L - .16, h_ - .14, w - .16, .06, 2), q(0, h_ / 2 - .02, 0), (0, ry, 0)); V, F, UV = [], [], []
    for _ in range(int(L * 46)):
        l = rp.integers(5); u = (rp.random() - .5) * L; v = rp.random() * h_; k = (rp.random() - .5) * w; p = [(u, v, w / 2 - .03), (u, v, -w / 2 + .03), (u, h_ - .04, k), (-L / 2 + .03, v, k), (L / 2 - .03, v, k)][l]; s_ = .13 + .08 * rp.random(); M = rot(rp.random() * 70 - 35 + (-90 if l == 2 else 0), {0: 0, 1: 180, 2: 0, 3: 90, 4: 90}[l] + ry + rp.random() * 60 - 30, rp.random() * 360); n = len(V); c = np.array(q(*p)); V += [c + M @ np.array(b) * s_ for b in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))]; F.append([n, n + 1, n + 2, n + 3]); UV.append([(0, 1), (1, 1), (1, 0), (0, 0)])
    por("folhagem", (np.array(V), F, UV)); sol((x, h_ / 2, z), (L, h_, w), ry)
for x, z, L, ry in ((9.5, 25.5, 3.6, 20), (-8.6, 24.6, 3.4, -16), (22.5, 10.5, 3.2, 62), (-24.6, 8.4, 3.4, -66), (-9.0, 16.4, 2.6, 24), (8.6, 14.6, 0, 0), (19.0, -9.0, 3.4, -60), (-19.0, -10.4, 3.4, 58), (10.2, -17.0, 3.0, -28), (-10.8, -17.4, 3.0, 30), (26.0, -4.6, 2.6, 84), (-27.4, -4.8, 2.6, 92), (5.0, 21.4, 2.4, 88), (-5.2, 20.2, 2.4, 92), (20.6, 4.4, 2.6, 2), (-20.6, 4.6, 2.8, -3), (20.4, -4.4, 2.6, 0), (-20.0, -4.6, 2.4, 0)):
    if L: cerca_viva(x, z, L, ry)
# ---------------------------------------------------------------- arvores
AR = [(20.5, 24.0, 8.6), (12.5, 27.0, 7.6), (27.5, 12.4, 8.0), (17.6, 8.2, 7.2), (-12.8, 26.6, 8.2), (-21.4, 22.4, 8.8), (-28.0, 12.0, 7.8), (-19.0, 9.0, 7.0), (-28.2, -9.0, 8.0), (-22.8, -18.8, 8.6), (-13.8, -9.4, 7.2), (-14.0, -26.4, 7.6), (6.2, 17.4, 6.8), (-7.0, 28.2, 7.0), (-25.4, 17.4, 7.6)]
for i, (x, z, a) in enumerate(AR): arvore(x, z, a, 300 + i, 2.9 + .5 * (i % 3), 560); cil((x, 1.4, z), .26, 2.8)
# ---------------------------------------------------------------- postes de globo. dezesseis, quatro mortos
def poste_g(x, z, ry, acesa=True):
    gira("ferro", [(.24, 0), (.24, .1), (.18, .16), (.15, .5), (.17, .54), (.1, .62), (.062, 1.2), (.055, 4.2), (.09, 4.24), (.09, 4.34), (.03, 4.4), (0, 4.5)], (x, 0, z), 14); q = loc(x, z, ry)
    for l in (-1, 1):
        tubo("ferro", [q(0, 4.1, 0), q(l * .3, 4.34, 0), q(l * .56, 4.3, 0), q(l * .62, 4.12, 0)], .022, 7, suaviza=5); gira("ferro", [(.02, .3), (.13, .22), (.15, .17), (.14, .15)], q(l * .62, 3.96, 0), 14); por("luz_globo" if acesa else "branco", esfera(.2, 14, 9), q(l * .62, 3.96, 0))
    cil((x, 1.5, z), .16, 3)
    if acesa: POSTES.append([x, 3.9, z])
for i in range(16):
    r = 14.0 if i % 2 else 30.0; a = i * pi / 8 + (.0 if i % 2 else .12); a += .24 if i % 4 == 0 else 0; poste_g(r * math.cos(a), r * math.sin(a), -math.degrees(a) + 90, i not in (3, 10))
for i, (r, a, ry) in enumerate(((11.6, .5, 0), (11.6, 1.2, 0), (11.6, 2.0, 0), (11.6, 2.8, 0), (11.6, 3.8, 0), (11.6, 5.5, 0), (31.6, 1.0, 0), (31.6, 2.3, 0), (31.6, .1, 0), (31.6, 3.4, 0), (31.6, 4.0, 0), (31.6, 5.4, 0))): banco_c(r * math.cos(a), r * math.sin(a), -math.degrees(a) + 90)
# ---------------------------------------------------------------- obelisco no meio
for r, y0, y1 in ((4.2, 0, .2), (3.4, .2, .42), (2.5, .42, .7)): por("granilite", grade(placa(circ(r, 8, pi / 8, 2 * pi + pi / 8 - .001) if False else [(r * math.cos(pi / 8 + k * pi / 4), r * math.sin(pi / 8 + k * pi / 4)) for k in range(8)], y1 - y0, ch=.03), 1.0), (0, (y0 + y1) / 2, 0), (-90, 0, 0)); sol((0, (y0 + y1) / 2, 0), (r * 1.7, y1 - y0, r * 1.7))
V = []; hs = [(1.0, .7), (.9, 2.4), (.8, 2.42), (.5, 11.6), (0.02, 12.6)]
for w, y in hs: V += [(-w, y, w), (w, y, w), (w, y, -w), (-w, y, -w)]
por("granilite", grade((np.array(V, float), [[4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j] for i in range(4) for j in range(4)], None), .8)); sol((0, 3, 0), (1.9, 6, 1.9))
for g in (0, 90, 180, 270): q = loc(0, 0, g); por("latao", caixa(1.3, .9, .04, .01), q(0, 1.55, .97), (-2, g, 0)); por("latao", caixa(.05, 7.4, .03, .005), q(0, 6.6, .69), (-1.9, g, 0)); por("preto", texto("ERGUIDO PELO POVO", "bebas", .13, .004, 0), q(0, 1.72, .998), (0, g, 0)); por("preto", texto("PAGO PELO POVO", "bebas", .13, .004, 0), q(0, 1.42, .998), (0, g, 0))
# ---------------------------------------------------------------- coreto
KX, KZ = -16.5, 16.5
oit = lambda r, d=pi / 8: [(r * math.cos(d + k * pi / 4), r * math.sin(d + k * pi / 4)) for k in range(8)]
por("granilite", grade(placa(oit(3.9), .9, ch=.04), .9), (KX, .45, KZ), (-90, 0, 0)); por("taco_g", grade(placa(oit(3.7), .02), .9), (KX, .91, KZ), (-90, 0, 0)); sol((KX, .45, KZ), (7.2, .9, 3.0)); sol((KX, .45, KZ), (3.0, .9, 7.2)); sol((KX, .45, KZ), (5.6, .9, 5.6))
for k, (x, z) in enumerate(oit(3.5)):
    gira("branco", [(.16, 0), (.16, .12), (.1, .18), (.085, .5), (.085, 2.7), (.13, 2.8), (.16, 2.9), (0, 2.9)], (KX + x, .9, KZ + z), 12); cil((KX + x, 2.3, KZ + z), .12, 2.8); x2, z2 = oit(3.5)[(k + 1) % 8]
    if k == 5: continue   # entrada virada pro meio da praca
    for h_ in (.95, .2): tubo("ferro", [(KX + x, .9 + h_, KZ + z), (KX + x2, .9 + h_, KZ + z2)], .025 if h_ > .5 else .016, 6)
    for t in np.linspace(.08, .92, 12): p = (KX + x + (x2 - x) * t, KZ + z + (z2 - z) * t); tubo("ferro", [(p[0], 1.1, p[1]), (p[0], 1.85, p[1])], .009, 4)
    sol((KX + (x + x2) / 2, 1.4, KZ + (z + z2) / 2), (math.hypot(x2 - x, z2 - z), 1.0, .08), -math.degrees(math.atan2(z2 - z, x2 - x)))
por("zinco", torno([(4.3, 3.72), (4.3, 3.84), (3.4, 4.3), (2.2, 5.0), (1.0, 5.7), (.5, 6.3), (.3, 6.9), (.12, 7.0), (.2, 7.15), (0, 7.7)], 8), (KX, 0, KZ), (0, 22.5, 0)); por("forro", grade(placa(oit(4.2), .03), .9), (KX, 3.74, KZ), (-90, 0, 0))
pq = oit(3.9); mx, mz = (pq[5][0] + pq[6][0]) / 2, (pq[5][1] + pq[6][1]) / 2; al = math.degrees(math.atan2(mx, mz))
for i in range(4): cx("concreto", tuple(np.array((KX, .9 - .225 * (i + 1) + .1125 - .0, KZ)) + rot(0, al, 0) @ np.array((0, 0, 3.6 + .34 * (i + .5)))), (2.2, .225, .36), .015, (0, al, 0), div=PASSO)
CORETO = [KX, KZ, al]
for x, z, g in ((-1.4, .6, 20), (-.3, 1.2, 80), (1.0, -.8, 200), (1.7, .5, 140)): cadeira_m(KX + x, KZ + z, g, cai=False) if False else None
# ---------------------------------------------------------------- fonte e casinha da fonte
FX, FZ = 15.5, 16.5
gira("granilite", [(5.4, 0), (5.4, .5), (5.3, .58), (5.0, .58), (4.92, .5), (4.92, .12), (0, .1)], (FX, 0, FZ), 48); cil((FX, .4, FZ), 5.3, .8)
gira("espelho_dagua", [(4.93, .36), (3.0, .36), (1.3, .36), (0, .36)][::-1][::-1], (FX, 0, FZ), 40)
def _gomo(perfil, n=80, gomos=16, f=.045, r0=.62):
    """torneado com gomo de concha: a borda larga ondula, o fuste fino fica liso"""
    V, F, U = torno([tuple(v) for v in suave(perfil, 3)], n); V = np.array(V, float); rr = np.hypot(V[:, 0], V[:, 2]); an = np.arctan2(V[:, 0], V[:, 2]); k = np.clip((rr - r0) / .9, 0, 1); q_ = 1 + f * k * (np.abs(np.cos(an * gomos / 2)) - .6); V[:, 0] *= q_; V[:, 2] *= q_; V[:, 1] += .035 * k * (np.abs(np.cos(an * gomos / 2)) - .6); return V, F, U
por("concreto", _gomo([(1.42, .1), (1.42, .34), (1.30, .40), (1.18, .42), (1.05, .62), (.70, .82), (.50, 1.02), (.42, 1.25), (.40, 1.45), (.50, 1.56), (.52, 1.64), (.44, 1.70), (.60, 1.80), (1.10, 1.90), (1.65, 2.00), (1.98, 2.12), (2.06, 2.20), (2.03, 2.25), (1.92, 2.23), (1.70, 2.14), (1.0, 2.05), (.42, 2.02)]), (FX, 0, FZ), divide=.9)
por("concreto", _gomo([(.42, 2.0), (.36, 2.08), (.27, 2.20), (.23, 2.38), (.27, 2.50), (.34, 2.55), (.26, 2.60), (.40, 2.68), (.66, 2.78), (.86, 2.90), (.90, 2.96), (.86, 2.99), (.74, 2.95), (.3, 2.88), (.12, 2.88), (.10, 3.0), (.07, 3.1), (.11, 3.2), (.13, 3.3), (.09, 3.42), (0, 3.5)], 56, 12, .06, .35), (FX, 0, FZ))
for i in range(8):   # bico em cima da mureta e escorrido de limo embaixo da concha
    a = i * pi / 4 + .2; por("planta", placa([(-.09, 0), (.09, 0), (.05, -.30 - .1 * (i % 3)), (-.02, -.42 - .16 * (i % 2)), (-.07, -.2)], .006), (FX + 1.99 * math.cos(a), 2.15, FZ + 1.99 * math.sin(a)), (0, 90 - math.degrees(a), 0)) if False else None
cil((FX, 1.6, FZ), 1.2, 3.2)
for i in range(8): a = i * pi / 4; gira("ferro", [(.05, 0), (.05, .1), (.02, .14), (.02, .2), (0, .2)], (FX + 3.2 * math.cos(a), .34, FZ + 3.2 * math.sin(a)), 8)
CX, CZ = 24.6, 19.6
q = loc(CX, CZ, 215)   # boca virada pra fonte
CASINHA = [CX, CZ, 215]
for c, t in (((0, 1.25, -1.15), (2.8, 2.5, .16)), ((-1.32, 1.25, 0), (.16, 2.5, 2.2)), ((1.32, 1.25, 0), (.16, 2.5, 2.2))): por("ocre", grade(caixa(*t, .01), PASSO), q(*c), (0, 215, 0)); sol(q(*c), t, 215)
por("concreto", caixa(2.9, .16, 2.4, .02), q(0, 2.52, 0), (0, 215, 0), divide=.8)
for l in (-1, 1):   # telhado de duas aguas, com beiral, caibro e cumeeira
    ag = 24; por("telha", caixa(1.86, .07, 3.0, .008), q(l * .80, 2.98, .0), (0, 215, -l * ag), divide=.6); [por("madeira_escura", caixa(1.8, .07, .05, .006), q(l * .80, 2.91, z_), (0, 215, -l * ag)) for z_ in (-1.4, -.7, 0, .7, 1.4)]
    por("ocre", (np.array([(-1.4, 0, 0), (1.4, 0, 0), (0, .66, 0)]), [[0, 1, 2]] if l > 0 else [[2, 1, 0]], None), q(0, 2.58, l * 1.18), (0, 215, 0))
por("telha", cano([q(0, 3.37, -1.5 + i * .3) for i in range(11)], .085, 9)); por("madeira_escura", caixa(2.95, .14, .08, .01), q(0, 2.5, 1.2), (0, 215, 0))
for z_, x_ in ((-1.24, 0), ): por("granilite", caixa(2.86, .5, .05, .012), q(x_, .25, z_), (0, 215, 0), divide=.7)
for l in (-1, 1):
    por("granilite", caixa(.05, .5, 2.3, .012), q(l * 1.42, .25, 0), (0, 215, 0), divide=.7); por("concreto", caixa(.22, 2.45, .2, .015), q(l * 1.32, 1.24, 1.12), (0, 215, 0), divide=.8)
    por("ferro", caixa(.04, .5, .8, .004), q(l * 1.405, 1.95, -.2), (0, 215, 0)); [por("lata_cinza", caixa(.05, .012, .76, .003), q(l * 1.425, 1.75 + i * .07, -.2), (0, 215, 38 * l)) for i in range(7)]   # veneziana de respiro
por("lata_cinza", caixa(.42, .56, .16, .012, 2), q(-.75, 1.5, -1.31), (0, 215, 0)); por("vidro", caixa(.2, .14, .012, .002), q(-.75, 1.6, -1.395), (0, 215, 0)); tubo("lata_cinza", [q(-.75, 1.78, -1.31), q(-.75, 2.5, -1.31)], .022, 8); [por("amarelo", placa([(-.13, -.11), (.13, -.11), (0, .13)], .006), q(.55, 1.6, -1.24), (0, 35, 0)), por("preto", texto("PERIGO", "bebas", .1, .003, 0), q(.55, 1.38, -1.245), (0, 35, 0))]
por("concreto", caixa(2.9, .08, 2.4, .02), q(0, .04, 0), (0, 215, 0)); por("lata_verde", caixa(.05, 2.3, 1.1, .01), q(-1.3, 1.2, 1.55), (0, 215 - 20, 0))
por("lata_cinza", caixa(1.3, 1.1, .16, .02, 2), q(.2, 1.45, -.98), (0, 215, 0)); por("vermelho", texto("NÃO MEXER", "bebas", .2, .004, 0), q(.2, 2.15, -1.05), (0, 215, 0)); por("creme", texto("de ordem da Prefeitura", "yellowtail", .12, .003, 0), q(.2, 2.03, -1.05), (0, 215, 0))
for i, t in enumerate(("POSTES", "CORETO", "FONTE")): por("creme", caixa(.32, .09, .01, .002), q(-.2 + i * .4, 1.82, -.89), (0, 215, 0)); por("preto", texto(t, "bebas", .085, .003, 0), q(-.2 + i * .4, 1.79, -.883), (0, 215, 0)); por("preto", caixa(.13, .24, .03, .01), q(-.2 + i * .4, 1.52, -.885), (0, 215, 0))
por("lata_a", caixa(.2, .12, .06, .01), q(.2, 1.12, -.87), (0, 215, 0)); por("preto", texto("FUSÍVEL P/ 2", "bebas", .06, .003, 0), q(.2, 1.02, -.89), (0, 215, 0)); por("vermelho", torno([(0, 0), (.62, 0), (.62, .8), (.5, .95), (0, .98)], 18), q(.7, .08, -.3)) if False else None
tubo("lata_cinza", [q(-.75, .1, -.7), q(-.75, .55, -.7), q(-.2, .55, -.7), q(-.2, .1, -.6)], .07, 10, suaviza=4); gira("lata_azul", [(0, 0), (.3, 0), (.32, .1), (.32, .5), (.2, .62), (0, .64)], q(.8, .08, -.55), 18); por("luz_lampada", esfera(.05, 9, 6), q(.2, 2.3, .1)); tubo("preto", [q(.2, 2.48, .1), q(.2, 2.35, .1)], .008, 5)
# ---------------------------------------------------------------- palanque da cerimonia, com os quatro freezers dourados
PX0, PX1, PZ0, PZ1, PH = -9.0, 9.0, -31.6, -25.0, 1.2
for i in range(26): z = PZ0 + (i + .5) * (PZ1 - PZ0) / 26; por("tabua_crua", grade(caixa(PX1 - PX0, .05, (PZ1 - PZ0) / 26 - .012, .004), 1.2), (0, PH - .025, z))
sol((0, PH / 2, (PZ0 + PZ1) / 2), (PX1 - PX0, PH, PZ1 - PZ0)); por("lona_v", grade(caixa(PX1 - PX0 + .1, PH - .06, .03, 0), .6), (0, PH / 2 - .03, PZ1 + .02)); [por("lona_v", grade(caixa(.03, PH - .06, PZ1 - PZ0, 0), .6), (x, PH / 2 - .03, (PZ0 + PZ1) / 2)) for x in (PX0 - .02, PX1 + .02)]
V = []; n = 60   # babado branco na borda
for i in range(n + 1): x = PX0 + (PX1 - PX0) * i / n; V += [(x, PH - .02, PZ1 + .05), (x, PH - .2 - .12 * abs(math.sin(i * pi / 6)), PZ1 + .06 + .02 * math.sin(i))]
por("branco", dois_lados(np.array(V), [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)]))
for s_ in (-1, 1):
    for i in range(6): cx("tabua_crua", (s_ * 7.6, PH - .2 * (i + 1) + .1 - .0, PZ1 + .16 + i * .3), (1.9, .2, .31), .01, div=PASSO)
def freezer_d(x, z, ry):
    q = loc(x, z, ry, PH)
    for a, b, c, w, h_, d in ((0, .46, 0, 1.5, .8, .68), (0, .9, 0, 1.52, .06, .7)): por("latao", caixa(w, h_, d, .02, 2), q(a, b, c), (0, ry, 0))
    por("vermelho", texto("Tamanduá", "shrikhand", .24, .004, 0, 1), q(0, .5, .35), (0, ry, 0)); V, F, _ = caixa(.16, .84, .02, 0); por("vermelho", caixa(.14, .86, .72, .003), q(-.45, .47, 0), (0, ry, 0)); por("vermelho", caixa(.14, .015, .74, .003), q(-.45, .94, 0), (0, ry, 0)); [por("vermelho", esfera(.09, 8, 5, .7), q(-.45 + d, .98, .1), (0, ry, 25 * d / .08)) for d in (-.08, .08)]; sol(q(0, .47, 0), (1.52, .94, .72), ry)
for x, g in ((-6.0, 14), (-2.1, 4), (2.1, -4), (6.0, -14)): freezer_d(x, -29.4, g)
cx("madeira_escura", (0, PH + .58, -26.0), (.7, 1.16, .5), .03, seg=2); cx("madeira_escura", (0, PH + 1.2, -26.0), (.86, .06, .62), .02, (-12, 0, 0), seg=2); [tubo("ferro", [(d, PH + 1.2, -26.05), (d * 2, PH + 1.55, -25.95), (d * 1.2, PH + 1.62, -26.2)], .008, 5, suaviza=4) for d in (-.1, .1)]; sol((0, PH + .6, -26.0), (.8, 1.2, .6))
for x in (-9.4, 9.4):   # torre de som
    for k in range(3): cx("preto", (x, PH * 0 + .5 + k * .98, -25.8), (1.0, .96, .8), .03, seg=2); [por("ferro", torno([(0, .0), (.18, .01), (.34, .06), (.36, .07), (.36, .09), (0, .09)], 22), (x, .5 + k * .98, -25.39), (90, 0, 0))]
    sol((x, 1.5, -25.8), (1.0, 3.0, .8))
cx("tabua_branca", (0, 5.0, -31.9), (13, 1.1, .06), .01, div=PASSO); por("vermelho", texto("UM NATAL MAIS GELADO", "bebas", .74, .02, .003), (0, 4.76, -31.85)); [tubo("ferro", [(x, 0, -32), (x, 5.6, -32)], .04, 8) for x in (-6.3, -2.1, 2.1, 6.3)]
for i in range(5):   # cadeira de plastico empilhada, arquibancada baixa
    for k in range(9): x = -8 + k * 1.05 + (4.6 if k > 3 else 0) - 2.2; cad(x, -16.6 + i * 1.05 - 2.4, 180 + rp.normal(0, 7), 0) if (i + k) % 4 else None
# varal de luz natalina entre os postes: metade queimada
for a, b in (((-9.4, 3.4, -25.8), (-13.4, 3.9, -13)), ((9.4, 3.4, -25.8), (13.4, 3.9, -13)), ((-9.4, 3.4, -25.8), (9.4, 3.4, -25.8))):
    P = catenaria(a, b, .8, 26); tubo("preto", P, .007, 4); [por(("luz_vermelha", "luz_quente", "branco", "luz_verde", "branco")[i % 5], esfera(.045, 7, 5), (p[0], p[1] - .05, p[2])) for i, p in enumerate(P[1:-1])]
for x, z in ((-3, 8), (6, -9), (-9, -6), (3, 33), (28, 26), (-31, 2), (12, 38), (-4, -21), (2, 24)): jornal(x, z, x * 31)
for x, z in ((4, 9.4), (-11, 2.2), (9, 31), (-2, -22.6), (3.4, -23), (13, 31.4)): lata_bebida(x, z, 0, int(x) % 2 == 0)
