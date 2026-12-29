# ================================================================ Galeria do Botafogo. desce pra z-
# poco (0,0) | galeria redonda z 2..-28 | galeria reta z -28..-66, com deposito a leste x5..21 z-64..-46 | salao redondo r11 em (0,-79), fundo y-0.9
# passagem z -89..-99 | casa de bombas x-13..13 z-131..-99, passarela y0 sobre agua y-3 | tunel final z -131..-154, grade em z-150
import ast
def _empresta(arq, nomes):
    t = ast.parse(open(f"{AQUI}/{arq}.py").read())
    for no in t.body:
        if isinstance(no, ast.FunctionDef) and no.name in nomes: exec(compile(ast.Module([no], []), arq, "exec"), globals())
_empresta("est_dentro", ("loc", "mesa_esc", "arquivo")); _texto0 = texto; _empresta("hot_predio", ("lance", "texto")); _empresta("hot_andares", ("papeis", "cad")); _empresta("hot_terreo", ("cadeira_m",)); _empresta("fri_predio", ("parx", "parz", "laje", "corrimao", "batente")); _empresta("fri_dentro", ("fluor",)); _empresta("pra_pecas", ("kombi",))
_porq, _solq, _cilq = por, sol, cil; _empresta("bar_quarteirao", ("acima", "em_grupo"))
RAMPAS = []; rg = np.random.default_rng(77); TIJ, CON = "tijolo", "concreto"
def chao_(x0, x1, z0, z1, y, mat="concreto", col=True):
    por(mat, grade(caixa(x1 - x0, .1, z1 - z0, 0), PASSO), ((x0 + x1) / 2, y - .05, (z0 + z1) / 2))
    if col: sol(((x0 + x1) / 2, y - .15, (z0 + z1) / 2), (x1 - x0, .3, z1 - z0))
def arco(P0, P1, w, h1, h2, mat=TIJ, cx0=0., passo=None, furos=(), ceu=None):
    """tunel de teto em arco ao longo de z. w = meia largura, h1 = pe da abobada, h2 = topo. furos = [(lado, z0, z1)] sem parede"""
    n = 12; pf = [(-w, 0), (-w, h1 * .5), (-w, h1)] + [(-w * math.cos(a), h1 + (h2 - h1) * math.sin(a)) for a in np.linspace(0, pi, n + 1)[1:-1]] + [(w, h1), (w, h1 * .5), (w, 0)]; (z0, y0), (z1, y1) = P0, P1; m_ = max(1, round(abs(z1 - z0) / (passo or PASSO * 1.3))); V, F, UV = [], [], []; s_ = np.cumsum([0] + [math.dist(a, b) for a, b in zip(pf, pf[1:])]); k = len(pf)
    for i in range(m_ + 1):
        t = i / m_; z = z0 + (z1 - z0) * t; y = y0 + (y1 - y0) * t
        for x, h_ in pf: V.append((cx0 + x + .012 * math.sin(z * 5 + h_ * 7), y + h_ + .012 * math.sin(z * 3 + x * 5), z))
    for i in range(m_):
        zc = z0 + (z1 - z0) * (i + .5) / m_
        for j in range(k - 1):
            l = -1 if j < 2 else 1 if j >= k - 3 else 0
            if any(l == f[0] and min(f[1:]) < zc < max(f[1:]) for f in furos): continue
            q = i * k + j
            if ceu and l == 0 and math.hypot((V[q][0] + V[q + 1][0]) / 2, zc - ceu[0]) < ceu[1]: continue
            F.append([q, q + 1, q + k + 1, q + k]); UV.append([(V[q][2], -s_[j]), (V[q][2], -s_[j + 1]), (V[q + k][2], -s_[j + 1]), (V[q + k][2], -s_[j])])   # tijolo deitado ao longo do tunel
    V = np.array(V); f = F[0]; nn = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
    if nn[0] * (cx0 - V[f[0]][0]) < 0: F = [q[::-1] for q in F]; UV = [q[::-1] for q in UV]
    por(mat, (V, F, UV)); L = z0 - z1
    for l in (-1, 1):   # colisao da parede, pulando os furos
        cortes = sorted((max(f[1:]), min(f[1:])) for f in furos if f[0] == l)[::-1]; z = z0
        for a, b in cortes + [(z1, z1)]:
            if z - a > .05: sol((cx0 + l * (w + .2), min(y0, y1) + h2 / 2, (z + a) / 2), (.4, h2 + abs(y1 - y0), z - a))
            z = b
def anel_(z, w, h1, h2, mat=CON, cx0=0., y=0., e=.16):
    P = [(cx0 - w, y, z), (cx0 - w, y + h1, z)] + [(cx0 - w * math.cos(a), y + h1 + (h2 - h1) * math.sin(a), z) for a in np.linspace(0, pi, 13)[1:-1]] + [(cx0 + w, y + h1, z), (cx0 + w, y, z)]; por(mat, cano(P, e, 6))
def lodo(x, z, w, d, y=0.): por("terra", grade(placa(suave([(w / 2 * math.cos(a) * (1 + .25 * math.sin(a * 3 + x)), d / 2 * math.sin(a) * (1 + .2 * math.cos(a * 2 + z))) for a in np.linspace(0, 2 * pi, 11, endpoint=False)], 3, True), .03), .5), (x, y + .01, z), (-90, 0, 0))
def lixo(x, z, y=0., n=6):
    for i in range(n):
        a, b, t = rg.normal(0, .7), rg.normal(0, .7), rg.integers(4)
        if t == 0: gira(("verde", "vermelho", "branco")[i % 3], [(0, 0), (.03, 0), (.032, .16), (.012, .22), (.012, .26), (0, .26)], (x + a, y + .035, z + b), 9, (90, rg.random() * 360, 0))
        elif t == 1: cx("tabua_crua", (x + a, y + .03, z + b), (rg.uniform(.3, .9), .04, .1), .005, (0, rg.random() * 180, rg.normal(0, 4)))
        elif t == 2: cx("papel", (x + a, y + .012, z + b), (.21, .004, .29), 0, (0, rg.random() * 180, 0))
        else: saco(x + a, z + b, .5 + .3 * rg.random(), y)
# ---------------------------------------------------------------- poco de entrada
gira(TIJ, [(1.5, 2.55), (1.5, 6.0), (1.5, 9.0)][::-1], (0, 0, .2), 24); por("concreto", torno([(0, 9.0), (1.6, 9.0)][::-1], 24), (0, 0, .2)); por("luz_fria", quadro(.9, .9), (0, 8.95, .2), (90, 0, 0)); [tubo("aco_velho", [(-.28, 2.4 + i * .3, 1.55), (-.28, 2.4 + i * .3, 1.4), (.28, 2.4 + i * .3, 1.4), (.28, 2.4 + i * .3, 1.55)], .016, 6) for i in range(20)]; [tubo("aco_velho", [(-.28, .2 + i * .3, 2.0), (-.28, .2 + i * .3, 1.85), (.28, .2 + i * .3, 1.85), (.28, .2 + i * .3, 2.0)], .016, 6) for i in range(8)]
chao_(-2.3, 2.3, -28, 2.2, 0); arco((2.2, 0), (-28, 0), 2.3, 1.1, 3.1, TIJ, ceu=(.2, 1.45)); parx(-2.6, 2.6, 2.2, 0, 3.4, .3, (), (), [(None, TIJ)])
for z in (-1.4, -7, -13, -19, -25): anel_(z, 2.28, 1.1, 3.08)
[tubo("lata_cinza", [(-2.05, 1.9, 2), (-2.05, 1.9, -28)], .09, 10), tubo("preto", [(2.1, 1.75, 2), (2.12, 1.7, -8), (2.1, 1.78, -18), (2.1, 1.7, -28)], .02, 6)]
[lodo(x, z, w, 1.6) for x, z, w in ((-1.6, -4, 1.0), (1.7, -10, .9), (-1.7, -16.5, 1.1), (1.5, -22, 1.2))]; lixo(1.4, -5.5, 0, 6); lixo(-1.5, -20, 0, 7); por("branco", texto("CÓRREGO BOTAFOGO", "bebas", .3, .004, 0), (-2.22, 1.0, -9), (0, 90, 0)) if False else None
por("branco", texto("GOIÁS 1938", "bebas", .3, .004, 0), (0, 2.5, -28.02), (0, 0, 0)) if False else None
# ---------------------------------------------------------------- galeria reta: larga, pilar no meio, escuro
chao_(-4, 4, -66, -28, 0); arco((-28, 0), (-66, 0), 4.0, 2.4, 3.8, CON, furos=[(1, -52.4, -55.6)]); 
def frente_(z, w, h1, h2, bw, bh1, bh2, vira=1, mat=CON, cx0=0., y=0.):
    """parede de tunel maior com a boca de um menor"""
    A = [(-w, 0), (w, 0), (w, h1)] + [(w * math.cos(a), h1 + (h2 - h1) * math.sin(a)) for a in np.linspace(0, pi, 13)[1:-1]] + [(-w, h1)]; B_ = [(-bw, .02), (bw, .02), (bw, bh1)] + [(bw * math.cos(a), bh1 + (bh2 - bh1) * math.sin(a)) for a in np.linspace(0, pi, 11)[1:-1]] + [(-bw, bh1)]
    por(mat, grade(placa(A, .3, [B_], ch=0), PASSO), (cx0, y, z), (0, 0 if vira > 0 else 180, 0)); [sol((cx0 + s_ * (w + bw) / 2, y + h2 / 2, z), (w - bw, h2, .3)) for s_ in (-1, 1)]
frente_(-28.1, 4.05, 2.4, 3.85, 2.25, 1.1, 3.05, -1); por("preto", texto("GALERIA 2", "bebas", .3, .004, 0), (3.0, 1.9, -28.26), (0, 180, 0))
for z in (-33, -38.5, -44, -49.5, -60.5): cx(CON, (0, 1.9, z), (.7, 3.8, .7), .06, seg=2, div=PASSO); sol((0, 1.9, z), (.7, 3.8, .7)); anel_(z, 3.98, 2.4, 3.78, e=.2)
for s_, z in ((-1, -35.8), (1, -41.2), (-1, -47), (-1, -57.5)):   # nichos com registro
    cx("aco_velho", (s_ * 3.86, 1.2, z), (.3, 1.5, 1.2), .03, div=PASSO); gira("vermelho", [(.2, 0), (.22, .02), (.2, .04)], (s_ * 3.66, 1.4, z), 18, (0, 0, 90)); cx(CON, (s_ * 3.2, .4, z + 1.4), (1.2, .8, .5), .04, div=PASSO); sol((s_ * 3.2, .4, z + 1.4), (1.2, .8, .5)); sol((s_ * 3.8, 1, z), (.4, 2, 1.2))
caixote(2.6, 0, -31, (1.1, .9, .9), 12); caixote(-2.4, 0, -42.4, (1.2, 1.0, 1.0), -8); caixote(2.2, 0, -47.4, (1.1, .9, .9), 30); tambor(-3.0, -53, "lata_a"); tambor(-2.4, -53.5, "lata_azul"); tambor(2.9, -62.5, "lata_verde"); [lixo(x, z, 0, 7) for x, z in ((-3, -32), (3, -37), (-2.8, -50), (2.6, -58), (-2, -64))]; [lodo(x, z, 1.8, 2.4) for x, z in ((2.6, -34), (-2.9, -44.6), (2.8, -50.4), (-2.6, -60))]
tubo("lata_cinza", [(-3.6, 2.6, -28.3), (-3.6, 2.6, -66)], .14, 12); tubo("vermelho", [(3.62, 2.5, -28.3), (3.62, 2.5, -52)], .07, 10); P = catenaria((1.2, 3.5, -28.4), (1.2, 3.4, -65), .1, 60); tubo("preto", P, .008, 4)
# ---------------------------------------------------------------- deposito da obra, com rampa de servico
chao_(4, 21, -64, -46, 0, "piso_b"); DP = [(.4, CON), (None, "tijolo")]; parz(4.2, -64, -46, 0, 4.4, .4, [(-55.6, -52.4, 0, 2.6)], DP, [(None, CON)], reveste=CON); parx(4, 21, -46, 0, 4.4, .3, (), (), DP); parx(4, 21, -64, 0, 4.4, .3, (), DP, ()); parz(21, -64, -46, 0, 4.4, .3, [(-51.6, -47.4, 0, 3.4)], (), DP, reveste=CON); por(CON, grade(caixa(17, .2, 18, 0), PASSO), (12.5, 4.5, -55)); [cx("aco_velho", (x, 4.25, -55), (.2, .3, 18), .02, div=PASSO) for x in (8, 12.5, 17)]
for i in range(9): cx(CON, (21.6 + i, .06 + i * .2, -49.5), (1.02, .16, 4.2), .01, (0, 0, 11), div=PASSO)
sol((21.4, 1.6, -49.5), (.3, 3.2, 4.2)); parx(21, 30, -47.3, 0, 5, .2, (), (), DP); parx(21, 30, -51.7, 0, 5, .2, (), DP, ()); por("lata_cinza", caixa(.1, 4, 4.4, .01), (29, 3.4, -49.5)); [cx("tabua_crua", (21.35, .6 + i * .5, -49.5), (.05, .2, 4.4), .01, (rg.normal(0, 4), 0, 0)) for i in range(5)]
em_ = lambda f, *a: f(*a)
_kp = por; por = lambda mt, M, pos=(0, 0, 0), r=(0, 0, 0), esc=1., grupo="fixo", divide=0.: _kp(mt, aplica(aplica(M, pos, r, esc), (17.0, 0, -49.6), (0, 180, 0)), grupo="fixo_v"); kombi("fixo"); por = _kp; sol((17.0, 1, -49.6), (4.4, 2, 1.8))
CARTA = [14.78, 1.25, -49.6]; cx("papel", (14.80, 1.28, -49.45), (.006, .29, .21), 0, (3, 0, 0))
mesa_esc(8.4, -62.6, 0); [cx("tabua_crua", (12.4, .75, -58.0 + d), (2.4, .05, .3), .006) for d in (-.32, 0, .32)]; [cx("tabua_crua", (12.4 + a, .37, -58 + b), (.08, .74, .08), .006) for a in (-1.0, 1.0) for b in (-.35, .35)]; sol((12.4, .4, -58), (2.4, .8, 1.0)); [cad(12.4 + a, -58 + b, g, 0) for a, b, g in ((-.6, 1.0, 180), (.7, 1.0, 175), (.1, -1.0, 5))]; [gira("lata_a", [(0, .1), (.06, .09), (.11, .05), (.13, 0), (.15, 0), (.13, .02)][::-1], (11.7 + .5 * i, .78, -58.1 + .1 * (i % 2)), 16) for i in range(3)]; [gira("inox", [(0, 0), (.08, 0), (.085, .05), (0, .055)], (11.5 + .55 * i, .78, -57.8), 14) for i in range(3)]
for x, z, g in ((6, -47.6, 4), (7.6, -47.4, -6), (6.8, -48.8, 20)): caixote(x, 0, z, (1.2, 1.0, 1.0), g)
caixote(6.4, 1.0, -47.6, (1.0, .8, .9), 12); [tambor(19.8 - .7 * (i % 3), -62.8 + .66 * (i // 3), ("lata_azul", "lata_a", "lata_verde")[i % 3]) for i in range(5)]; [cx("saco" if i % 2 else "papel", (9.6 + (i % 4) * .52, .09 + .17 * (i // 4), -63.2), (.5, .17, .34), .05, (0, rg.normal(0, 5), 0), 2) for i in range(12)]; sol((10.4, .3, -63.2), (2.1, .6, .5)); papeis(5, 20, -63, -53, 0, 8)
[tubo("lata_a", [(19.4 + d, 0, -56), (19.4 + d, 2.4, -56.0 - .4)], .02, 6) for d in (0, .5)]; [cx("lata_a", (19.65, .3 + i * .3, -56.05 - .05 * i), (.5, .03, .05), .005) for i in range(7)]; pixo("OBRA PARADA DESDE 1991", .34, "vermelho", (12.5, 3.0, -63.82)); pixo("não pise no cimento fresco", .26, "preto", (12.5, 2.62, -63.82))
# ---------------------------------------------------------------- salao do encontro das aguas
SX, SZ_, SR, SY = 0., -79., 11., -.9
por("pastilha_a", grade(placa([(SR * math.cos(a), SR * math.sin(a)) for a in np.linspace(0, 2 * pi, 40, endpoint=False)], .1), PASSO), (SX, SY - .05, SZ_), (-90, 0, 0)); sol((SX, SY - .15, SZ_), (22, .3, 22))
BOCAS = {"ENTRADA": 90, "GOIÁS": 25, "ARAGUAIA": 155, "TOCANTINS": 215, "SAÍDA": 270}   # angulo no plano x,z (90 = +z)
def parede_r(r, y0, y1, bocas, mat, n=96):
    V, F, UV = [], [], []; A = np.linspace(0, 2 * pi, n + 1); m_ = max(2, round((y1 - y0) / PASSO)); Y = np.linspace(y0, y1, m_ + 1)
    for a in A: V += [(SX + r * math.cos(a), y, SZ_ + r * math.sin(a)) for y in Y]
    for i in range(n):
        am = math.degrees((A[i] + A[i + 1]) / 2)
        for j in range(m_):
            ym = (Y[j] + Y[j + 1]) / 2
            if any(abs((am - g + 180) % 360 - 180) < w and ym < h_ for g, w, h_ in bocas): continue
            q = i * (m_ + 1) + j; F.append([q, q + 1, q + m_ + 2, q + m_ + 1]); UV.append([(A[k] * r, y) for k, y in ((i, Y[j]), (i, Y[j + 1]), (i + 1, Y[j + 1]), (i + 1, Y[j]))])
    V = np.array(V); f = F[0]; nn = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
    if nn @ (np.array((SX, V[f[0]][1], SZ_)) - V[f[0]]) < 0: F = [q[::-1] for q in F]; UV = [q[::-1] for q in UV]
    por(mat, (V, F, UV))
MB = [(90, 11.4, 2.4), (25, 9.0, 2.0), (155, 9.0, 2.0), (215, 9.0, 2.0), (270, 9.4, 1.9)]; parede_r(SR, SY, 1.4, MB, "pastilha_a"); parede_r(SR, 1.4, 4.6, MB, "tijolo")
for i in range(36):   # colisao em volta, com vao nas bocas de verdade (entrada e saida)
    g = i * 10
    if min(abs((g - b + 180) % 360 - 180) for b in (90, 270)) > 8: sol((SX + (SR + .25) * math.cos(math.radians(g)), 1.6, SZ_ + (SR + .25) * math.sin(math.radians(g))), (2.0, 5.2, .5), -g + 90)
def cupula(n=64):   # uma casca so, virada pra dentro, com o tijolo em fiada de volta
    pf = [tuple(v) for v in suave([(11.05, 4.5), (9.7, 5.4), (8, 6.2), (6, 7.0), (4, 7.6), (2, 8.02), (.02, 8.2)], 3)]; V, F, UV = [], [], []; h = 0.
    for (r0, y0), (r1, y1) in zip(pf, pf[1:]):
        L = math.hypot(r1 - r0, y1 - y0); rm = max(.6, (r0 + r1) / 2); k = len(V); per = max(1, round(2 * pi * rm / 2.4)) * 2.4   # volta inteira de textura: sem emenda torta
        for i in range(n + 1): a = 2 * pi * i / n; V += [(SX + r0 * math.cos(a), y0, SZ_ + r0 * math.sin(a)), (SX + r1 * math.cos(a), y1, SZ_ + r1 * math.sin(a))]
        for i in range(n): q = k + 2 * i; F.append([q, q + 2, q + 3, q + 1]); UV.append([(per * i / n, -h), (per * (i + 1) / n, -h), (per * (i + 1) / n, -h - L), (per * i / n, -h - L)])
        h += L
    V = np.array(V); f = F[0]; nn = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
    if nn @ (np.array((SX, 2, SZ_)) - V[f[0]]) < 0: F = [q[::-1] for q in F]; UV = [q[::-1] for q in UV]
    por("tijolo", (V, F, UV))
cupula()
for i in range(12): a = i * pi / 6 + pi / 12; tubo(CON, [(SX + 10.9 * math.cos(a), 1.4, SZ_ + 10.9 * math.sin(a)), (SX + 10.7 * math.cos(a), 4.5, SZ_ + 10.7 * math.sin(a)), (SX + 7.8 * math.cos(a), 6.1, SZ_ + 7.8 * math.sin(a)), (SX + 3.6 * math.cos(a), 7.4, SZ_ + 3.6 * math.sin(a)), (SX, 8.0, SZ_)], .16, 7, suaviza=4)
por("luz_fria", torno([(0, 8.05), (.9, 8.0)][::-1], 20), (SX, 0, SZ_)); [tubo("ferro", [(SX - .9, 7.95, SZ_ + d), (SX + .9, 7.95, SZ_ + d)], .03, 6) for d in np.arange(-.8, .9, .27)]
COMP = {}
for n_, g in (("GOIÁS", 25), ("ARAGUAIA", 155), ("TOCANTINS", 215)):   # comporta: tubo escuro, quadro de aco, haste e nome
    a = math.radians(g); x, z = SX + SR * math.cos(a), SZ_ + SR * math.sin(a); ry = math.degrees(math.atan2(SX - x, SZ_ - z)); q = loc(x, z, ry); COMP[n_] = [x, z, ry]
    por("preto", quadro(3.6, 3.2), q(0, .5, -.5), (0, ry, 0)); por("aco_velho", moldura_ := cano([q(-1.75, SY, .02), q(-1.75, 2.1, .02), q(1.75, 2.1, .02), q(1.75, SY, .02)], .16, 6)); tubo("aco_velho", [q(0, 2.1, .16), q(0, 3.4, .16)], .06, 9); cx("aco_velho", q(0, 3.4, .16), (.5, .3, .3), .03, (0, ry, 0)); por("lata_branca", caixa(1.7, .42, .03, .01), q(0, 2.62, .25), (0, ry, 0)); por("preto", texto(n_, "bebas", .34, .004, 0), q(0, 2.5, .27), (0, ry, 0)); cx("lata_v", q(2.2, .75, .3), (.34, .5, .3), .03, (0, ry, 0)); gira("inox", [(0, 0), (.05, 0), (.05, .12), (0, .13)], q(2.2, .75, .45), 12, (90, ry, 0))
por("branco", caixa(.5, 2.6, .012, 0), (SX - 3.6, .5, SZ_ + 10.28), (0, 180 + 19, 0)); [por("vermelho" if i > 5 else "preto", caixa(.3 if i % 2 else .44, .03, .016, 0), (SX - 3.6, -.7 + i * .25, SZ_ + 10.27), (0, 199, 0)) for i in range(10)]; por("preto", texto("NÍVEL", "bebas", .2, .004, 0), (SX - 3.6, 1.9, SZ_ + 10.26), (0, 199, 0))
MAPA = [SX + 3.7, 1.5, SZ_ + 10.2]; por("madeira_escura", caixa(1.9, 1.3, .05, .01), (SX + 3.7, 1.6, SZ_ + 10.26), (0, 160, 0)); por("creme", quadro(1.76, 1.16), (SX + 3.69, 1.6, SZ_ + 10.22), (0, 160, 0))
def noM(u, v): return tuple(np.array((SX + 3.68, 1.6 + v, SZ_ + 10.2)) + rot(0, 160, 0) @ np.array((u, 0, 0)))
for a_, b_, m__ in (((-.7, .4), (0, 0), "azul"), ((.7, .4), (0, 0), "azul"), ((0, 0), (-.5, -.45), "vermelho")): tubo(m__, [noM(*a_), noM(*b_)], .014, 5)
[por("preto", texto(t, "bebas", .1, .003, 0), noM(u, v), (0, 160, 0)) for t, u, v in (("GOIÁS", -.6, .46), ("ARAGUAIA", .56, .46), ("TOCANTINS: CÓRREGO", -.2, -.55), ("PRAÇA", 0, .46))]; por("vermelho", torno([(.09, 0), (.1, .005), (.09, .01)], 20), noM(0, 0), (90, 160, 0))
def boca_(z, w, base, topo, bw, bh1, bh2, y=0., e=.3, mat=CON):
    """parede chata com furo em arco: fecha o canto entre o vao quadrado e a abobada, que deixava ver o lado de fora"""
    B_ = [(-bw, y + .02), (bw, y + .02), (bw, y + bh1)] + [(bw * math.cos(a), y + bh1 + (bh2 - bh1) * math.sin(a)) for a in np.linspace(0, pi, 17)[1:-1]] + [(-bw, y + bh1)]
    por(mat, grade(placa([(-w, base), (w, base), (w, topo), (-w, topo)], e, [B_], ch=0), PASSO), (0, 0, z))
# boca de entrada: rampa que desce pra agua
frente_(-66.0, 4.05, 2.4, 3.85, 2.05, 1.6, 2.6, -1); chao_(-2.0, 2.0, -68.4, -65.8, 0); arco((-66, 0), (-68.2, 0), 2.0, 1.6, 2.5, CON); boca_(-68.15, 3.0, SY - .05, 3.1, 1.96, 1.6, 2.47); lance(-2.0, 2.0, -68.4, 0, -70.6, SY, CON, 6, (0, 0), CON)
# ---------------------------------------------------------------- passagem baixa pra casa de bombas
lance(-1.5, 1.5, -89.4, SY, -91.8, 0, CON, 6, (0, 0), CON); chao_(-1.6, 1.6, -99.2, -91.6, 0); boca_(-89.85, 2.7, SY - .05, 2.7, 1.57, 1.5, 2.86, SY); arco((-89.9, SY), (-91.85, SY), 1.6, 1.5, 2.9, CON); boca_(-91.9, 2.0, -.05, 3.0, 1.56, .6, 1.97, e=.2); arco((-91.9, 0), (-98.75, 0), 1.6, 1.3, 2.4, CON); boca_(-98.7, 2.0, -.05, 2.9, 1.56, 1.25, 2.26); lixo(.9, -95, 0, 4)
# ---------------------------------------------------------------- casa de bombas
BX0, BX1, BZ0, BZ1, BY = -13., 13., -131., -99., -3.; BP = [(-1.2, "tijolo"), (.5, "concreto"), (3.0, "desc_azul"), (None, "desc_branco")]
chao_(BX0, BX1, BZ0, BZ1, BY); parx(BX0, BX1, BZ1, BY, 7, .4, [(-1.6, 1.6, 0, 2.3)], (), BP, reveste=CON); parx(BX0, BX1, BZ0, BY, 7, .4, [(-1.8, 1.8, 0, 2.6)], BP, [(None, CON)], reveste=CON); parz(BX0, BZ0, BZ1, BY, 7, .4, (), BP, ()); parz(BX1, BZ0, BZ1, BY, 7, .4, [(z, z + 2.4, 4.4, 6.0) for z in (-127, -120, -113, -106)], (), BP, reveste=CON); por("zinco", grade(caixa(26, .1, 32, 0), PASSO * 1.5), (0, 7.05, -115)); [(por("tela_vidro_arame", quadro(2.4, 1.6), (12.86, 5.2, z + 1.2), (0, 270, 0)), [cx("ferro", (12.84, 5.2, z + 1.2 + k * .6), (.05, 1.6, .04), 0) for k in (-2, -1, 0, 1, 2)], [cx("ferro", (12.84, 4.4 + k * .533, z + 1.2), (.05, .04, 2.4), 0) for k in range(4)]) for z in (-127, -120, -113, -106)]; [cx("aco_velho", (0, 6.7, z), (26, .5, .24), .03, div=PASSO * 1.5) for z in (-104, -110, -116, -122, -128)]
def passarela(x0, x1, z0, z1, guarda=()):
    por("grelha", grade(caixa(x1 - x0, .05, z1 - z0, 0), PASSO), ((x0 + x1) / 2, -.025, (z0 + z1) / 2)); sol(((x0 + x1) / 2, -.1, (z0 + z1) / 2), (x1 - x0, .2, z1 - z0))
    for a, b in (((x0, z0), (x0, z1)), ((x1, z0), (x1, z1)), ((x0, z0), (x1, z0)), ((x0, z1), (x1, z1))): cx("aco_velho", ((a[0] + b[0]) / 2, -.1, (a[1] + b[1]) / 2), (max(.08, abs(a[0] - b[0])), .18, max(.08, abs(a[1] - b[1]))), .01, div=PASSO)
    for a, b in guarda:
        corrimao([(a[0], 0, a[1]), (b[0], 0, b[1])], 1.3, "lata_a", 1.0); L = math.dist(a, b); sol(((a[0] + b[0]) / 2, .5, (a[1] + b[1]) / 2), (max(.06, abs(a[0] - b[0])), 1.0, max(.06, abs(a[1] - b[1]))))
# anel em volta e duas travessas
passarela(-12.8, 12.8, -102.4, -99.2, [((-9.6, -102.4), (-1.6, -102.4)), ((1.6, -102.4), (9.6, -102.4))]); passarela(-12.8, -9.6, -127.6, -102.4, [((-9.6, -127.6), (-9.6, -116.6)), ((-9.6, -113.4), (-9.6, -102.4))]); passarela(9.6, 12.8, -127.6, -102.4, [((9.6, -127.6), (9.6, -116.6)), ((9.6, -113.4), (9.6, -102.4))]); passarela(-12.8, 12.8, -130.8, -127.6, [((-9.6, -127.6), (-1.6, -127.6)), ((1.6, -127.6), (9.6, -127.6))])
passarela(-1.6, 1.6, -127.6, -102.4, [((-1.6, -127.6), (-1.6, -116.6)), ((-1.6, -113.4), (-1.6, -102.4)), ((1.6, -127.6), (1.6, -116.6)), ((1.6, -113.4), (1.6, -102.4))]); passarela(-9.6, -1.6, -116.6, -113.4, [((-9.6, -116.6), (-1.6, -116.6)), ((-9.6, -113.4), (-1.6, -113.4))]); passarela(1.6, 9.6, -116.6, -113.4, [((1.6, -116.6), (9.6, -116.6)), ((1.6, -113.4), (9.6, -113.4))])
def bombona(x, z, m_="lata_verde"):
    gira(CON, [(1.7, BY), (1.7, BY + .5), (0, BY + .5)], (x, 0, z), 24); gira(m_, [(1.3, BY + .5), (1.3, -.6), (1.1, -.2), (1.1, .9), (1.24, 1.0), (1.24, 1.5), (.9, 1.9), (.5, 2.1), (.5, 2.5), (0, 2.6)], (x, 0, z), 28); cil((x, 0, z), 1.32, 6); [tubo("aco_velho", [(x + 1.12 * math.cos(a), .95, z + 1.12 * math.sin(a)), (x + 1.12 * math.cos(a), -.2, z + 1.12 * math.sin(a))], .03, 5) for a in np.arange(0, 6.2, pi / 5)]; tubo("lata_v", [(x, 1.6, z), (x + (1.8 if x < 0 else -1.8), 3.0, z), (x + (1.8 if x < 0 else -1.8), 5.4, z), (x, 6.0, z - 1.4), (x, 6.0, z - 5.4)], .24, 13, suaviza=6); por("branco", texto(str(BB.index((x, z)) + 1), "bebas", .8, .004, 0), (x, .1, z + 1.12)) 
BB = [(-5.6, -108), (5.6, -108), (-5.6, -122), (5.6, -122)]
for x, z in BB: bombona(x, z)
for x, z, g in ((-11.8, -104.6, 90), (11.9, -110.6, 270), (-11.9, -121, 90), (11.8, -124.8, 270)): q = loc(x, z, g); por("lata_cinza", grade(caixa(1.6, 1.9, .6, .02), PASSO), q(0, .96, 0), (0, g, 0)); [por(("vermelho", "luz_verde", "latao")[i % 3], esfera(.04, 8, 6), q(-.5 + i * .2, 1.5, .31)) for i in range(5)]; [por("branco", torno([(0, 0), (.11, 0), (.11, .02), (0, .03)], 16), q(-.4 + i * .35, 1.15, .3), (90, g, 0)) for i in range(3)]; sol(q(0, .95, 0), (1.6, 1.9, .6), g)
caixote(-11.8, 0, -111.8, (1.1, .9, .9), 8); caixote(11.6, 0, -117.6, (1.1, .9, .9), -10); caixote(-7.6, 0, -129.8, (1.2, 1.0, .9), 4); caixote(7.8, 0, -100.4, (1.2, 1.0, .9), 8); caixote(-4.4, 0, -115.8, (.9, .9, .9), 14); caixote(4.6, 0, -114.2, (.9, .9, .9), -14); tambor(-2.8, -129.9, "lata_a"); tambor(3.0, -130, "lata_azul"); por("vermelho", texto("NÃO FUME PERTO DA ÁGUA", "bebas", .5, .004, 0), (0, 3.4, -130.76))
for x in (-6, 6):
    for z in (-105, -115, -125): pendente(x, z, 6.6, 4.4, "lata_verde", (x, z) not in ((6, -115), (-6, -125)), .42)
# ---------------------------------------------------------------- tunel final, grade e o barranco do corrego
chao_(-2.2, 2.2, -164, -130.8, 0); boca_(-131.3, 2.7, -.05, 3.3, 1.76, 1.25, 2.54, e=.24); arco((-131.3, 0), (-153.5, 0), 2.2, 1.3, 2.9, TIJ); boca_(-153.5, 2.7, -.05, 3.3, 2.12, 1.3, 2.66, e=.24); [anel_(z, 2.18, 1.3, 2.88) for z in (-135, -141, -147)]; [lodo(x, z, 1.2, 2.2) for x, z in ((-1.5, -137), (1.4, -143))]; lixo(1.2, -139, 0, 6); lixo(-1.4, -146, 0, 5); cx(CON, (-1.55, .25, -149.0), (1.1, .5, 1.6), .05, div=PASSO); sol((-1.55, .25, -149), (1.1, .5, 1.6)) if False else None
GR = -147.6
for i in range(15): x = -2.05 + i * .293; tubo("aco_velho", [(x, 0, GR), (x, 1.3 + 1.5 * math.sqrt(max(0, 1 - (x / 2.2) ** 2)), GR)], .022, 7)
[tubo("aco_velho", [(-2.15, y, GR), (2.15, y, GR)], .028, 7) for y in (.18, 1.1, 1.95)]; cx("aco_velho", (.9, 1.1, GR + .05), (.2, .26, .1), .02); sol((0, 1.5, GR), (4.6, 3, .1))
por("terra", grade(caixa(40, .2, 30, 0), 1.4), (0, -.9, -169)); [por("terra", grade(caixa(16, 8, 10, .6, 2), 1.4), (s_ * 11.5, 1.2, -160), (0, s_ * 14, s_ * -24)) for s_ in (-1, 1)]; [arvore(x, z, h_, 500 + i, 2.6, 420) for i, (x, z, h_) in enumerate(((-7, -160, 6), (7.4, -163, 7), (-10, -170, 8), (12, -172, 7)))]
[tubo("aco_velho", [(1.95, .1 + i * .3, -153.9), (1.95, .1 + i * .3, -154.05), (1.45, .1 + i * .3, -154.05), (1.45, .1 + i * .3, -153.9)], .015, 6) for i in range(9)]; parx(-12, 12, -153.8, -1, 6, .4, [(-2.2, 2.2, 0, 2.7)], (), [(None, CON)], reveste=CON); predios([(-34, -230, 13, 12, 72, 0), (-12, -244, 12, 11, 94, 1), (14, -236, 14, 12, 80, 2), (38, -226, 12, 12, 100, 0), (-60, -214, 13, 12, 66, 1)])
json.dump(dict(rampas=RAMPAS, comportas=COMP, mapa=MAPA, carta=CARTA), open(f"{SAI}/galeria_mapa.json", "w"), default=float) if "confere" not in sys.argv else None
SOLTOS = "galeria_pecas"
por("aco_velho", grade(caixa(3.4, 3.0, .12, .02), .6), (0, 0, 0), grupo="comporta"); [por("aco_velho", caixa(3.4, .12, .2, .02), (0, y, 0), grupo="comporta") for y in (-1.3, -.45, .45, 1.3)]; [por("aco_velho", caixa(.12, 3.0, .18, .02), (x, 0, 0), grupo="comporta") for x in (-1.2, 0, 1.2)]
por("vermelho", cano([(.24 * math.cos(a), .24 * math.sin(a), 0) for a in np.linspace(0, 2 * pi, 22, endpoint=False)], .022, 8, True), grupo="volante"); [por("vermelho", cano([(0, 0, 0), (.24 * math.cos(a), .24 * math.sin(a), 0)], .014, 6), grupo="volante") for a in (.5, 2.1, 3.7, 5.3)]; gira("inox", [(0, 0), (.05, 0), (.05, .07), (0, .08)], (0, 0, -.03), 12, (90, 0, 0), g="volante")
