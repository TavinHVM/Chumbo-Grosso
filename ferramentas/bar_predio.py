# ---------------------------------------------------------------- casca do predio
R = .55
def canto(cx_, cz, a0, r=R, n=7): return [(cx_ + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
# anda com a sala do lado direito: frente (-x), esquerda (-z), fundo (+x), direita (+z)
VOLTA_B = denso([(-6.6, 6)] + canto(-8 + R, 6 - R, 90) + canto(-8 + R, -6 + R, 180) + [(5.0, -6)], PASSO)
VOLTA_A = denso([(6.8, -6)] + canto(8 - R, -6 + R, 270) + canto(8 - R, 6 - R, 0) + [(6.2, 6)], PASSO)
VOLTA_C = denso([(1.3, 6), (-1.8, 6)], PASSO)
def sobe(a, b, d=0.): n = max(1, round((b - a) / PASSO)); return [(d, a + (b - a) * i / n) for i in range(n + 1)]
for V_ in (VOLTA_A, VOLTA_B, VOLTA_C):
    por("granilite", varre(V_, [(.10, 0), (.045, .02), (.028, .06), (.024, .17), (.012, .2), (0, .2)]))
    por("azulejo", varre(V_, sobe(.2, 1.5)))
    por("azul", varre(V_, [(0, 1.44), (.012, 1.445), (.03, 1.47), (.036, 1.5), (.03, 1.53), (.01, 1.55), (0, 1.55)]))
    if V_ is not VOLTA_C:
        por("parede_verde", varre(V_, sobe(1.55, 2.62))); por("madeira_escura", varre(V_, [(0, 2.6), (.025, 2.61), (.03, 2.66), (.012, 2.69), (0, 2.7)])); por("parede", varre(V_, sobe(2.7, 3.14)))
# por cima dos vaos, tambem com sanca curva dando a volta inteira
TUDO = denso([(5.0, -6), (6.8, -6)], PASSO); por("madeira_escura", varre(TUDO, [(0, 2.6), (.025, 2.61), (.03, 2.66), (.012, 2.69), (0, 2.7)])); por("parede", varre(TUDO, sobe(2.7, 3.14)))
FRENTE = denso([(6.2, 6), (-6.6, 6)], PASSO); por("parede", varre(FRENTE, sobe(2.72, 3.14))); por("madeira_escura", varre(FRENTE, [(0, 2.68), (.025, 2.69), (.03, 2.72), (0, 2.76)]))
ANEL = denso(canto(8 - R, -6 + R, 270) + canto(8 - R, 6 - R, 0) + canto(-8 + R, 6 - R, 90) + canto(-8 + R, -6 + R, 180) + [(8 - R, -6)], PASSO)
sanca = [(0, 3.12), (.05, 3.125), (.06, 3.16), (.03, 3.18)] + [(.42 - .4 * math.cos(a), 3.1 + .4 * math.sin(a)) for a in np.linspace(.2, pi / 2, 7)] + [(.46, 3.47), (.46, 3.5)]
por("creme", varre(ANEL, sanca))
# parede de tras do corredor: arco pleno
por("parede_verde", grade(placa([(5.0, 1.4), (5.0, 2.75), (6.8, 2.75), (6.8, 1.4)] + [(5.9 + .9 * math.cos(a), 1.4 + .9 * math.sin(a)) for a in np.linspace(0, pi, 18)], .3, ch=.004), PASSO), (0, 0, -6.15))
arco = [(5.0, 0), (5.0, 1.4)] + [(5.9 - .9 * math.cos(a), 1.4 + .9 * math.sin(a)) for a in np.linspace(0, pi, 20)] + [(6.8, 1.4), (6.8, 0)]
moldura("madeira_escura", arco, -5.98, .055, True)
# forro de tabua e vigas com mao francesa curva
por("forro", caixa(16, .05, 12, 0), (0, ALT - .01, 0), divide=PASSO)
for z in (-3.0, .4, 3.8):
    cx("viga", (0, 3.4, z), (15.6, .24, .2), .025, seg=2, div=PASSO)
    for l in (-1, 1): por("viga", placa([(0, 0), (.62, 0)] + [(.62 - .56 * math.sin(a), -.6 + .54 * math.cos(a)) for a in np.linspace(0, pi / 2, 8)] + [(0, -.6)], .13, ch=.015), (l * 7.95, 3.3, z), (0, 0 if l < 0 else 180, 0))
# corredor do banheiro
for x, l in ((7.45, -1),):
    P = denso([(x, -6.3), (x, -10.35)], PASSO)
    V_ = [(x, -10.35), (x, -6.3)] if l < 0 else [(x, -6.3), (x, -10.35)]; V_ = denso(V_, PASSO)
    por("azulejo", varre(V_, sobe(0, 1.5))); por("azul", varre(V_, [(0, 1.45), (.02, 1.47), (.03, 1.5), (0, 1.55)])); por("parede_verde", varre(V_, sobe(1.55, 2.6)))
for V_ in (denso([(4.35, -10.35), (5.3, -10.35)], PASSO), denso([(6.5, -10.35), (7.45, -10.35)], PASSO)): por("azulejo", varre(V_, sobe(0, 1.5))); por("parede_verde", varre(V_, sobe(1.5, 2.6)))
por("parede_verde", varre(denso([(5.3, -10.35), (6.5, -10.35)], PASSO), sobe(2.3, 2.6)))
por("forro", caixa(3.2, .1, 4.4, 0), (5.9, 2.64, -8.3), divide=PASSO)
# costas da parede do bar vistas do corredor, e o miolo do vao
for a, b in (((7.45, -6.3), (6.8, -6.3)), ((5.0, -6.3), (4.35, -6.3))):
    V_ = denso([a, b], PASSO); por("azulejo", varre(V_, sobe(0, 1.5))); por("azul", varre(V_, [(0, 1.45), (.02, 1.47), (.03, 1.5), (0, 1.55)])); por("parede_verde", varre(V_, sobe(1.55, 2.75)))
for a, b in (((5.0, -5.99), (5.0, -6.3)), ((6.8, -6.3), (6.8, -5.99))): por("madeira_escura", varre(denso([a, b], PASSO), sobe(0, 1.42)))
moldura("madeira_escura", arco, -6.31, .055, True)

def porta(x, z, ry, mat, w=.86, h=2.08, placa_t=None):
    q = lambda a, b, c: tuple(np.array((x, 0, z)) + rot(0, ry, 0) @ np.array((a, b, c)))
    por(mat, caixa(w, h, .05, .008), q(0, h / 2, .02), (0, ry, 0))
    for yy, hh in ((.45, .62), (1.38, .95)):
        por(mat, placa(arco_porta(-w * .34, w * .34, -hh / 2, hh / 2, .12 if yy > 1 else .03), .02, [recuo(arco_porta(-w * .34, w * .34, -hh / 2, hh / 2, .12 if yy > 1 else .03), .045)], ch=.006), q(0, yy, .052), (0, ry, 0))
    moldura_ = [q(a, b, .03) for a, b in [(-w / 2 - .05, 0), (-w / 2 - .05, h + .05), (w / 2 + .05, h + .05), (w / 2 + .05, 0)]]; por("madeira_escura", cano(moldura_, .05, 6))
    por("latao", torno([(0, 0), (.012, 0), (.012, .04), (.03, .05), (.032, .07), (.018, .085), (0, .088)], 12), q(w * .4, 1.02, .045), (90, ry, 0))
    if placa_t: por("branco", caixa(.34, .13, .012, .004), q(0, 1.98, .055), (0, ry, 0)); por("vermelho", texto(placa_t, "bebas", .1, .004, 0), q(0, 1.98, .064), (0, ry, 0))

porta(7.43, -8.6, -90, "lata_verde", placa_t="ELAS")

# colunas redondas de pastilha, com capitel aberto em cogumelo
for x, z in ((-2.4, 1.9), (1.9, -.9)):
    gira("granilite", [(.42, 0), (.42, .05), (.39, .09), (.36, .11), (.35, .2), (.315, .24)], (x, 0, z), 28)
    por("azulejo", torno([(.3, y) for y in np.linspace(.22, 1.5, 5)], 28, tampa=False), (x, 0, z)); gira("latao", [(.3, 1.49), (.325, 1.5), (.33, 1.52), (.325, 1.54), (.3, 1.55)], (x, 0, z), 28)
    por("parede_verde", torno([(.29, y) for y in np.linspace(1.54, 2.75, 5)], 28, tampa=False), (x, 0, z))
    gira("creme", [(.29, 2.74), (.33, 2.75), (.34, 2.79), (.3, 2.82)] + [(.3 + .42 * (1 - math.cos(a)), 2.84 + .52 * math.sin(a)) for a in np.linspace(0, pi / 2, 9)] + [(.74, 3.38), (.74, 3.5)], (x, 0, z), 28)

# ---------------------------------------------------------------- fachada
VAO_P = arco_porta(1.3, 6.2, -.02, 2.7, .7); VAO_J = arred(-6.6, .45, -1.8, 2.7, .45, 8, (.25, .25, 1, 1))
casca = lambda y0, y1, mat, z, e: por(mat, grade(placa([(-8.3, y0), (8.3, y0), (8.3, y1), (-8.3, y1)], e, [VAO_P[2:] and arco_porta(1.3, 6.2, y0 + .001, 2.7, .7), VAO_J], ch=0), PASSO), (0, 0, z))
por("parede", grade(placa([(-6.62, 1.55), (-6.62, 2.72), (6.22, 2.72), (6.22, 0), (6.2, 0)] + arco_porta(1.3, 6.2, 0, 2.7, .7)[2:] + [(1.3, 0), (1.28, 0), (1.28, 1.55)], .1, [arred(-6.6, 1.58, -1.8, 2.7, .45, 8, (0, 0, 1, 1))], ch=0), PASSO), (0, 0, 6.05))
cx("azulejo", (-4.2, .225, 6.05), (4.86, .45, .12), .01, div=PASSO); cx("granilite", (-4.2, .46, 6.12), (4.95, .05, .5), .02, seg=2)
# casca de fora com os dois vaos
fora = [(-8.3, 0), (1.3, 0)] + arco_porta(1.3, 6.2, 0, 2.7, .7)[2:][::-1] + [(6.2, 0), (8.3, 0), (8.3, 3.6), (-8.3, 3.6)]
por("ocre", grade(placa(fora, .2, [VAO_J], ch=.004), PASSO), (0, 0, 6.2))
# barrado de granilite com friso
for a, b in ((-8.3, 1.18), (6.32, 8.3)):
    cx("granilite", ((a + b) / 2, .2, 6.34), (b - a, .4, .1), .03, seg=2, div=PASSO)
    if a > 0: cx("granilite", ((a + b) / 2, .62, 6.33), (b - a, .4, .06), .025, seg=2, div=PASSO)
for a, b in ((-8.3, -6.75), (-1.65, 1.18)): cx("granilite", ((a + b) / 2, .62, 6.33), (b - a, .4, .06), .025, seg=2, div=PASSO)
# molduras em degrau nos vaos
for d, r, z in ((.05, .07, 6.3), (.17, .045, 6.32), (.26, .025, 6.31)):
    c = [p for p in recuo(VAO_P, -d)][1:] + [recuo(VAO_P, -d)[0]]; c = [(x, max(y, 0)) for x, y in c]; moldura("creme", c, z, r, True); moldura("creme", recuo(VAO_J, -d), z, r)
# caixilho de ferro da vidraca, com bandeira em leque
for x in (-6.58, -4.2, -1.82): cx("ferro", (x, 1.35, 6.15), (.055, 1.8, .07), .012)
cx("ferro", (-4.2, 2.18, 6.15), (4.76, .05, .06), .01); moldura("ferro", recuo(VAO_J, .02), 6.15, .03)
for c in (-5.39, -3.01):
    for a in np.linspace(.35, pi - .35, 7): tubo("ferro", [(c, 2.2, 6.15), (c + .95 * math.cos(a), 2.2 + .46 * math.sin(a), 6.15)], .009, 5)
    tubo("ferro", [(c + .4 * math.cos(a), 2.2 + .2 * math.sin(a), 6.15) for a in np.linspace(0, pi, 12)], .009, 5)
# porta de aco enrolada
for i in range(26):
    a = i * .55; r = .05 + .0055 * i; tubo("lata_cinza", [(1.45, 2.92 + r * math.sin(a), 5.72 + r * math.cos(a)), (6.05, 2.92 + r * math.sin(a), 5.72 + r * math.cos(a))], .012, 5)
for x in (1.4, 6.1): gira("lata_cinza", [(0, 0), (.24, 0), (.25, .015), (.25, .05), (0, .05)], (x - .025, 2.92, 5.72), 20, (0, 0, -90))
for i in range(3): tubo("lata_cinza", [(1.5, 2.64 - i * .07, 5.95), (6.0, 2.64 - i * .07, 5.95)], .034, 8)
# pilastras redondas nas pontas, caneladas
for x in (-8.05, 8.05, -.25):
    alt = 3.0 if x == -.25 else 5.5; rr = .2 if x == -.25 else .27
    P = [(x + rr * (1 + .06 * math.cos(9 * a)) * math.cos(a), 6.28 + rr * (1 + .06 * math.cos(9 * a)) * math.sin(a)) for a in np.linspace(0, pi, 37)]
    V, F = [], []; ys = np.arange(.82, alt + .01, .45)
    for y in ys: V += [(q[0], y, q[1]) for q in P]
    for i in range(len(ys) - 1):
        for j in range(36): F.append([i * 37 + j + 1, i * 37 + j, (i + 1) * 37 + j, (i + 1) * 37 + j + 1])
    por("creme", (np.array(V), F, None))
    por("creme", torno([(0, 0), (rr + .05, 0), (rr + .07, .03), (rr + .07, .08), (rr + .1, .1), (rr + .1, .16), (0, .2)], 24), (x, ys[-1] - .02, 6.28)); por("granilite", torno([(0, 0), (rr + .08, 0), (rr + .08, .72), (rr + .05, .78), (0, .82)], 24), (x, 0, 6.28))

# platibanda art deco em camadas
def ombro(c, w1, w2, w3, y0, y1, y2, y3, r):
    d = [(c + w1, y0), (c + w1, y1 - r)] + [(c + w1 - r + r * math.cos(a), y1 - r + r * math.sin(a)) for a in np.linspace(0, pi / 2, 7)][1:] + [(c + w2, y1), (c + w2, y2 - r)] + [(c + w2 - r + r * math.cos(a), y2 - r + r * math.sin(a)) for a in np.linspace(0, pi / 2, 7)][1:] + [(c + w3, y2), (c + w3, y3 - r)] + [(c + w3 - r + r * math.cos(a), y3 - r + r * math.sin(a)) for a in np.linspace(0, pi / 2, 7)][1:]
    e = [(2 * c - x, y) for x, y in d][::-1]; return d + e
por("ocre", grade(placa(ombro(0, 8.3, 6.0, 4.3, 3.5, 5.35, 6.1, 6.95, .5), .3, ch=.03), .6), (0, 0, 6.15))
por("creme", grade(placa(ombro(0, 5.75, 4.75, 4.0, 3.5, 5.0, 5.75, 6.62, .42), .14, ch=.025), .6), (0, 0, 6.33))
por("ocre", grade(placa(ombro(0, 5.45, 4.45, 3.72, 3.5, 4.75, 5.5, 6.36, .36), .1, ch=.02), .6), (0, 0, 6.4))
def topo(P, z, r, mat): moldura(mat, P[1:-1], z, r, True)
topo(ombro(0, 8.3, 6.0, 4.3, 3.5, 5.35, 6.1, 6.95, .5), 6.27, .07, "creme"); topo(ombro(0, 8.3, 6.0, 4.3, 3.5, 5.35, 6.1, 6.95, .5), 6.05, .06, "concreto")
for i, x in enumerate((-.52, -.26, 0, .26, .52)):
    hh = 1.15 - abs(i - 2) * .22; por("creme", placa(arred(-.085, 0, .085, hh, .084, 6, (0, 0, 1, 1)), .34, ch=.02), (x, 6.45, 6.36))
for l in (-1, 1):
    for k in range(3): cx("creme", (l * 6.95, 4.15 + k * .22, 6.33), (1.9 - k * .35, .07, .08), .03, seg=2)
    por("creme", torno([(.0, 0), (.3, 0), (.34, .03), (.34, .06), (.26, .08), (.24, .05), (0, .05)], 24), (l * 6.95, 4.98, 6.3), (90, 0, 0))
por("creme", texto("1952", "bebas", .34, .05, .008), (6.95, 3.82, 6.33)); por("creme", texto("1952", "bebas", .34, .05, .008), (-6.95, 3.82, 6.33))

# marquise curva
def planta(d=0.):
    r = 1.0 - d; x1 = 7.55 - d; z1 = 8.0 - d
    return [(-x1, 6.25), (-x1, z1 - r)] + [(-x1 + r - r * math.cos(a), z1 - r + r * math.sin(a)) for a in np.linspace(0, pi / 2, 10)][1:] + [(x1 - r + r * math.sin(a), z1 - r + r * math.cos(a)) for a in np.linspace(0, pi / 2, 10)] + [(x1, 6.25)]
MQ = denso(planta(), .6)
por("creme", varre(MQ, [(-.3, 3.0), (-.02, 3.0), (0, 3.02), (0, 3.07), (-.03, 3.09), (-.03, 3.12), (0, 3.14), (0, 3.19), (-.03, 3.21), (-.03, 3.24), (.03, 3.26), (.045, 3.3), (.03, 3.34), (-.1, 3.36), (-.4, 3.36)][::1]))
def chapa_h(P, y, e, mat, passo=.6): por(mat, grade(aplica(placa([(x, -z) for x, z in P], e, ch=0), r=(-90, 0, 0)), passo), (0, y, 0))
chapa_h(planta(.05), 3.06, .1, "creme"); chapa_h(planta(.1), 3.33, .06, "concreto")
B = denso(planta(.32), .43)
for x, z in B[1:-1]: gira("latao", [(0, .03), (.05, .03), (.045, 0), (.03, -.01), (0, -.01)][::-1], (x, 3.0, z), 10); por("luz_lampada", esfera(.034, 8, 5), (x, 2.965, z))
for x in (-5.2, 5.2): tubo("ferro", [(x, 3.35, 7.7), (x, 5.0, 6.4)], .018, 6); gira("ferro", [(0, 0), (.06, 0), (.06, .03), (0, .04)], (x, 5.0, 6.42), 10, (90, 0, 0))

# ---------------------------------------------------------------- letreiro
lt = [(-3.3, -.72), (3.3, -.72)] + [(3.3 * math.cos(a), -.05 + 1.06 * math.sin(a)) for a in np.linspace(.0, pi, 34)]; LY, LZ = 4.5, 6.72
V, F, _ = placa(lt, .06, ch=.0); uv = [[(.5 + V[i][0] / 6.7, 1 - (V[i][1] + .74) / 1.8) for i in f] for f in F]; por("fig_chapa_letreiro", (V, F, uv), (0, LY, LZ))
moldura("lata_v", [(x, y + LY) for x, y in lt], LZ, .055); moldura("latao", [(x, y + LY) for x, y in recuo(lt, .1)], LZ + .035, .012)
for x, y in reamostra(recuo(lt, .18), .19): por("luz_lampada", esfera(.026, 6, 4), (x, y + LY, LZ + .05))
for x in (-2.6, 2.6):
    for y in (-.4, .3): tubo("ferro", [(x, LY + y, 6.45), (x, LY + y, LZ)], .025, 6)
por("lata_v", texto("TONHO", "shrikhand", 1.12, .16, .012, 5), (.12, LY - .3, LZ + .13)); por("luz_letra", texto("TONHO", "shrikhand", 1.12, .012, 0, 5, gordo=-.03), (.12, LY - .3, LZ + .222))
for c in contornos("TONHO", "shrikhand", 1.12, 5, 0.):
    P = reamostra(c, .05); por("luz_neon_v", cano([(x + .12, y + LY - .3, LZ + .235) for x, y in P], .013, 5, True))
for t, x, y, s in (("Bar do", 0, .5, .62),):
    for c in contornos(t, "yellowtail", s, 5, -.012): por("luz_neon_a", cano([(a + x, b + LY + y, LZ + .16) for a, b in reamostra(c, .03)], .0095, 5, True))
# tamandua de neon em cima da placa, com o copo dele
TM = [(-2.05, .32), (-1.5, .02), (-1.1, -.18), (-.75, -.42), (-.35, -.62), (.15, -.68), (.6, -.52), (.95, -.28), (1.4, -.55), (1.95, -.8), (2.35, -.62), (2.45, -.15), (2.2, .35), (1.7, .62), (1.2, .55), (1.0, .35), (.95, .75), (1.02, 1.08), (.62, 1.08), (.55, .6), (.1, .52), (-.12, .62), (-.05, 1.08), (-.45, 1.08), (-.55, .45), (-.95, .28), (-1.4, .34), (-2.0, .46)]
tm = [(a * .3, -b * .3) for a, b in suave(TM, 5, True)]; tx, ty = 2.0, 6.28
por("luz_neon_b", cano([(a + tx, b + ty, 6.62) for a, b in tm], .014, 6, True)); por("luz_neon_b", cano([(a * .3 + tx, -b * .3 + ty, 6.63) for a, b in [(-.7, -.1), (-.2, .1), (.5, -.35), (.62, -.45), (-.1, -.12), (-.62, -.3)]], .01, 5, True))
co = [(-.13, .17), (-.1, -.17), (.1, -.17), (.13, .17)]; por("luz_neon_a", cano([(a + tx - .82, b + ty - .22, 6.62) for a, b in co], .012, 5)); por("luz_neon_b", cano([(tx - .95 + .037 * i, ty - .05 + .035 * math.sin(i * 1.9), 6.62) for i in range(8)], .012, 5))
for a in (-.4, .1, .5): tubo("ferro", [(tx + a, ty - .1, 6.4), (tx + a, ty - .05, 6.61)], .008, 4)
# luminoso redondo da cerveja, de lado pra rua
gira("lata_cinza", [(0, -.09), (.4, -.09), (.43, -.07), (.43, .07), (.4, .09), (0, .09)], (-7.35, 4.35, 7.1), 32, (0, 0, 90))
for l in (-1, 1): por("tela_tamandua", (lambda M: (M[0], M[1], [[(.5 + M[0][i][0] / .78, .5 - M[0][i][1] / .78) for i in f] for f in M[1]]))(placa([(.385 * math.cos(a), .385 * math.sin(a)) for a in np.linspace(0, 2 * pi, 32, endpoint=False)], .004, ch=0)), (-7.35 + l * .094, 4.35, 7.1), (0, 90 * l, 0))
tubo("ferro", [(-7.35, 4.85, 6.3), (-7.35, 4.85, 7.35)], .022, 6); tubo("ferro", [(-7.35, 4.85, 7.1), (-7.35, 4.76, 7.1)], .015, 5); tubo("ferro", [(-7.35, 5.4, 6.3), (-7.35, 4.87, 7.2)], .01, 5)
