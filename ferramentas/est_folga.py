# ---------------------------------------------------------------- o que entrou no espaco novo da Estacao, ja na medida do jogo (depois da regua, regua.py)
_instala_tudo(); _regua()
rf = np.random.default_rng(1950); _empresta("hot_terreo", ("mala",)) if "_empresta" in globals() else None
# a barricada da plataforma fecha a largura nova
for x, y, z, t, ry in ((-8.35, 0, -14.55, (1.25, 1.1, 1.3), -5), (-8.25, 1.1, -14.5, (1.1, .9, 1.1), 11), (-8.4, 2.0, -14.7, (.8, .6, .7), -19)): caixote(x, y, z, t, ry)
# plataforma: quiosque do cafe, fechado desde que o trem parou
def quiosque(x, z, ry=0):
    q = loc(x, z, ry); L8 = lambda r: [(r * math.cos(a), r * math.sin(a)) for a in np.arange(8) * pi / 4 + pi / 8]; R, h_ = 1.15, 1.08
    for i in range(8):
        a = i * pi / 4; g = ry + 90 - math.degrees(a); w = 2 * R * math.sin(pi / 8); d = R * math.cos(pi / 8); c = q(d * math.cos(a), 0, d * math.sin(a))
        por("tabua_verde", caixa(w, h_, .06, .01), (c[0], h_ / 2, c[2]), (0, g, 0)); por("madeira_escura", caixa(w + .04, .12, .09, .01), (c[0], .06, c[2]), (0, g, 0)); e = q((d + .06) * math.cos(a), 0, (d + .06) * math.sin(a)); por("granilite", caixa(w + .16, .05, .42, .012, 2), (e[0], h_ + .025, e[2]), (0, g, 0))
        por("tabua_branca", placa(arred(-w * .4, -.36, w * .4, .36, .03, 3), .02, [arred(-w * .3, -.27, w * .3, .27, .03, 3)], ch=.006), tuple(np.array((c[0], .58, c[2])) + rot(0, g, 0) @ np.array((0, 0, .035))), (0, g, 0))
        if i % 8 != 2: por("lata_cinza", varre(denso([tuple(np.array((c[0], c[2])) + s_ * w / 2 * np.array((math.cos(math.radians(g)), -math.sin(math.radians(g))))) for s_ in (-1, 1)], .8), [(.016 * abs(math.sin(k * pi / 3)), 1.12 + k * 1.05 / 36) for k in range(37)]))
        p_ = q(R * math.cos(a + pi / 8), 0, R * math.sin(a + pi / 8)); por("madeira_escura", caixa(.09, 1.2, .09, .012), (p_[0], 1.7, p_[2]), (0, g - 22.5, 0))
    P = L8(R + .55); V = [q(a, 2.28, b) for a, b in P] + [q(a * .16, 3.05, b * .16) for a, b in P]; F = [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)]; por("zinco", dois_lados(np.array(V), F)); por("lata_v", cano([q(a, 2.27, b) for a, b in P], .035, 6, True)); gira("lata_v", [(0, 0), (.3, 0), (.3, .1), (.08, .2), (.05, .5), (0, .55)], (x, 3.03, z), 12)
    for i in (0, 2, 4, 6): a = i * pi / 4; g = ry + 90 - math.degrees(a); c = q((R + .22) * math.cos(a), 0, (R + .22) * math.sin(a)); por("tabua_branca", caixa(1.0, .26, .03, .006), (c[0], 2.2, c[2]), (0, g, 0)); por("vermelho", texto("CAFÉ" if i % 4 == 0 else "PÃO DE QUEIJO", "bebas", .2 if i % 4 == 0 else .15, .004, 0), tuple(np.array((c[0], 2.2, c[2])) + rot(0, g, 0) @ np.array((0, 0, .018))), (0, g, 0))
    cil((x, 1.2, z), 1.22, 2.4); [gira("branco", [(0, 0), (.04, 0), (.065, .012), (0, .006)], q(1.2, h_ + .05, d), 12) for d in (-.12, .1)]; [gira("lata_a", [(0, .7), (.16, .7), (.165, .72), (0, .74)], q(a, 0, b), 14) or [tubo("ferro", [q(a + .09 * math.cos(t), .7, b + .09 * math.sin(t)), q(a + .17 * math.cos(t), 0, b + .17 * math.sin(t))], .011, 5) for t in (.8, 2.37, 3.94, 5.5)] for a, b in ((1.75, .3), (1.6, -.75), (.2, 1.8))]
quiosque(17.4, -14.0, 11)
banco(29.6, -13.2, 4, 2.4); caixote(12.2, 0, -14.0, (1.2, 1.0, 1.0), -9); caixote(12.3, 1.0, -14.0, (.8, .6, .8), 14); [cx("papelao", (x, y, -12.9 + d), (.5, .36, .44), .008, (0, g, 0)) for x, y, d, g in ((9.3, .18, 0, 8), (9.85, .18, .08, -11), (9.5, .54, .02, 20))]; sol((9.6, .3, -12.86), (1.1, .6, .5))
# vagao prancha entre os dois de carga, com maquina debaixo da lona
XP, ZP = 18.55, -19.9; cx("ferro", (XP, -.12, ZP), (3.7, .26, 2.6), .02); [cx("tabua_crua", (XP - 1.75 + i * .29, .03, ZP), (.27, .05, 2.7), .005, (0, rf.normal(0, .4), 0)) for i in range(13)]; [cx("ferro", (XP + a, .22, ZP + l * 1.3), (.07, .42, .06), .008) for a in (-1.6, -.55, .55, 1.6) for l in (-1, 1)]
nx, nz = 16, 12; V = []
for i in range(nx + 1):
    for j in range(nz + 1): a, b = i / nx * 2 - 1, j / nz * 2 - 1; e = max(abs(a), abs(b)); y = .08 + (1.75 + .22 * math.sin(a * 3 + 1) * math.cos(b * 2.4) + .1 * math.sin(a * 9 + b * 5)) * (1 - max(0, e - .66) / .34) ** .5; V.append((XP + a * 1.68 * (1 - .06 * math.cos(b * 6)), y, ZP + b * 1.16 * (1 - .05 * math.cos(a * 7))))
por("pano_lona", dois_lados(np.array(V), [[i * (nz + 1) + j, i * (nz + 1) + j + 1, (i + 1) * (nz + 1) + j + 1, (i + 1) * (nz + 1) + j] for i in range(nx) for j in range(nz)])); [tubo("barbante", [(XP + a, .1, ZP + 1.3), (XP + a, 1.2, ZP + 1.0), (XP + a, 1.98, ZP + .3), (XP + a, 1.98, ZP - .3), (XP + a, 1.2, ZP - 1.0), (XP + a, .1, ZP - 1.3)], .012, 5, suaviza=4) for a in (-.8, .1, .95)]; sol((XP, 1.2, ZP), (4.4, 2.6, 2.8))
# armazem: mais uma pilha no corredor de leste, e papel no chao
caixote(29.3, 0, -6.9, (1.2, 1.1, 1.2), 6); caixote(29.2, 1.1, -6.95, (.9, .8, .9), -12); caixote(21.6, 0, -8.3, (.9, .7, .8), 18)
for i in range(16): jornal(12 + rf.random() * 21, -17.6 + rf.random() * 5.6, rf.random() * 360)
OLHOS += [(x, y, z) for x in np.arange(18, 33, 1.3) for z in list(np.arange(-17.6, -11.8, 1.3)) + list(np.arange(-10, 2.4, 1.6)) for y in (.6, 1.6)]
