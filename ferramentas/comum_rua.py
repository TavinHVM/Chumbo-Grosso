# ---------------------------------------------------------------- pecas que nasceram no bar e servem pra cidade inteira
import ast
def _empresta(arq, nomes):
    t = ast.parse(open(f"{AQUI}/{arq}.py").read())
    for no in t.body:
        if isinstance(no, ast.FunctionDef) and no.name in nomes: exec(compile(ast.Module([no], []), arq, "exec"), globals())
_empresta("bar_rua", ("saco", "arvore")); exec(open(f"{AQUI}/veiculo.py").read()); _empresta("bar_dentro", ("catenaria", "engradado", "copo_lagoinha")); _empresta("bar_pecas", ("mesa", "cadeira"))
def predios(lista):
    for x, z, w, d, h_, t in lista:
        V, F, _ = caixa(w, h_, d, 0); uv = []
        for f in F: a = V[f]; e = 0 if np.ptp(a[:, 0]) > .01 else 2; uv.append([((V[i][e]) / 18 + t * .37, -V[i][1] / 36 + t * .21) for i in f])
        por("tela_predio", (V, F, uv), (x, h_ / 2 - 4, z), (0, t * 9 - 8, 0)); por("concreto", caixa(w * .4, 5, d * .4, 0), (x, h_ - 2, z)); por("luz_vermelha", esfera(.35, 6, 4), (x, h_ + 2.2, z))
def poste(px, pz, para=1, alt=8.2):
    """poste de concreto com braco de luz, cruzeta, isolador e transformador"""
    gira("concreto", [(.17, 0), (.165, 2.0), (.14, 5.0), (.12, alt), (0, alt + .02)], (px, 0, pz), 14); cil((px, 3, pz), .18, 6)
    for y in (alt - .6, alt - 1.3):
        cx("concreto", (px, y, pz), (1.9, .11, .11), .015)
        for a in (-.85, -.35, .35, .85): gira("branco", [(.012, 0), (.03, .03), (.018, .05), (.035, .08), (.02, .1), (.03, .13), (0, .15)], (px + a, y + .055, pz), 9)
    tubo("lata_cinza", [(px, 5.2, pz), (px, 5.75, pz + para * .5), (px, 5.8, pz + para * 1.5)], .03, 7, suaviza=5); por("lata_cinza", caixa(.24, .12, .6, .05, 3), (px, 5.78, pz + para * 1.75)); por("luz_quente", quadro(.17, .42), (px, 5.714, pz + para * 1.78), (90, 0, 0))
def fios(p, q, n=4, barriga=.6):
    for i in range(n): a = -.85 + i * 1.7 / max(n - 1, 1); tubo("preto", catenaria((p[0] + a, p[1], p[2]), (q[0] + a, q[1], q[2]), barriga * (.8 + .4 * sorte()), 14), .009, 4)
def jornal(x, z, ry=0, y=.006):
    """folha de jornal largada: amassada, com a pagina impressa de verdade"""
    n = 4; k = sorte() * 6; V = np.array([((i / n - .5) * .4, (j / n - .5) * .56, .012 + .016 * math.sin(i * 1.7 + k) * math.sin(j * 1.3 + k * 2) + (.05 * sorte() if (i in (0, n) and j in (0, n) and sorte() < .4) else 0)) for i in range(n + 1) for j in range(n + 1)])
    m_ = n + 1; F = [[i * m_ + j, (i + 1) * m_ + j, (i + 1) * m_ + j + 1, i * m_ + j + 1] for i in range(n) for j in range(n)]; pg = .5 * int(sorte() * 2); UV = [[(pg + .5 * (q // m_) / n, 1 - (q % m_) / n) for q in f] for f in F]; por("fig_jornal", (V, F, UV), (x, y, z), (-90, ry, 0))
def lata_bebida(x, z, y=0, deitada=False): gira(("vermelho", "branco", "verde")[int(x * 7 + z * 3) % 3], [(0, 0), (.027, 0), (.032, .008), (.032, .112), (.027, .12), (0, .118)], (x, y + (.032 if deitada else 0), z), 12, (90, x * 200, 0) if deitada else (0, 0, 0))
def caixote(x, y, z, t, ry=0, mat="tabua_crua", colide=True, marca=True):
    """caixote de tabua com quadro e travessa. t = (largura, altura, fundura), y = embaixo"""
    w, a, d = t; q = lambda u, v, k: tuple(np.array((x, y, z)) + rot(0, ry, 0) @ np.array((u, v, k))); por("caixote", caixa(w - .04, a - .02, d - .04, 0), q(0, a / 2, 0), (0, ry, 0))
    for l, gx_, larg, prof in ((1, 0, w, d), (-1, 180, w, d), (1, 90, d, w), (-1, 270, d, w)):
        nt = max(3, round(a / .16)); R_ = rot(0, ry + gx_, 0)
        for i in range(nt): por(mat, caixa(larg - .02, a / nt - .012, .02, .004), tuple(np.array((x, y, z)) + R_ @ np.array((0, (i + .5) * a / nt, prof / 2 - .01))), (0, ry + gx_, sorte() * .8 - .4))
        for u in (-larg / 2 + .05, larg / 2 - .05): por(mat, caixa(.09, a, .025, .004), tuple(np.array((x, y, z)) + R_ @ np.array((u, a / 2, prof / 2 + .008))), (0, ry + gx_, 0))
        if marca and larg > .7 and a > .5: por("carimbo", quadro(min(larg * .72, a * 1.3), min(larg * .36, a * .65)), tuple(np.array((x, y, z)) + R_ @ np.array((0, a * .52, prof / 2 + .004))), (0, ry + gx_, 0))
    nt = max(3, round(d / .16)); [por(mat, caixa(w, .02, d / nt - .01, .004), q(0, a - .004, (i + .5) * d / nt - d / 2), (0, ry, 0)) for i in range(nt)]
    if colide: sol((x, y + a / 2, z), (w, a, d), ry)
def tambor(x, z, mat="lata_azul", y=0, fogo=False):
    gira(mat, [(0, .02), (.27, .02), (.28, 0), (.285, .03), (.28, .3), (.295, .31), (.28, .33), (.28, .58), (.295, .6), (.28, .62), (.28, .86), (.295, .88), (.28, .9), (.26, .87)] + ([(.262, .62), (0, .6)] if fogo else [(0, .87)]), (x, y, z), 24); cil((x, y + .45, z), .3, .9)
    if fogo: [tubo("tabua_crua", [(x + math.cos(a) * .1, y + .6, z + math.sin(a) * .1), (x + math.cos(a + 2.6) * .22, y + 1.02 + .08 * (i % 3), z + math.sin(a + 2.6) * .22)], .02, 6) for i, a in enumerate(np.arange(0, 6.2, 1.1))]; gira("luz_quente", [(0, .66), (.24, .64)], (x, y, z), 14)
def freezer(x, z, ry=0, aberto=False):
    q = lambda a, b, c: tuple(np.array((x, 0, z)) + rot(0, ry, 0) @ np.array((a, b, c)))
    for a, b, c, w, h_, d in ((0, .46, .31, 1.5, .8, .06), (0, .46, -.31, 1.5, .8, .06), (.72, .46, 0, .06, .8, .56), (-.72, .46, 0, .06, .8, .56), (0, .1, 0, 1.4, .08, .56)): por("lata_branca", caixa(w, h_, d, .018, 2), q(a, b, c), (0, ry, 0))
    if aberto: por("lata_azul", caixa(1.52, .06, .7, .025, 2), q(0, 1.2, -.42), (-78, ry, 0)); por("gelo", caixa(1.36, .3, .55, .02), q(0, .45, 0), (0, ry, 0)); [por("caroco", esfera(.026 + .012 * sorte(), 6, 4, .85), q(sorte() * 1.2 - .6, .61 + sorte() * .035, sorte() * .46 - .23), (0, sorte() * 90, 0)) for _ in range(150)]
    else: por("lata_azul", caixa(1.52, .06, .7, .025, 2), q(0, .9, 0), (0, ry, 0))
    por("vermelho", texto("Tamanduá", "shrikhand", .24, .004, 0, 1), q(0, .5, .344), (0, ry, 0)); por("inox", caixa(.3, .03, .03, .01), q(0, .88, .37), (0, ry, 0)); sol((x, .47, z), (1.52, .94, .72), ry)
def pendente(x, z, alto, y, mat="lata_verde", acesa=True, r=.33):
    k = r / .33; gira(mat, [(a * k, b * k) for a, b in [(.05, .2), (.07, .2), (.1, .16), (.3, .02), (.33, 0), (.32, -.01), (.29, .015), (.09, .15), (.05, .18)][::-1]], (x, y, z), 26); tubo("ferro", [(x, y + .2 * k, z), (x, alto, z)], .008, 5); por("luz_lampada" if acesa else "branco", esfera(.05 * k, 9, 6), (x, y + .05 * k, z))
def entulho(x, z, w, d, n=30, alt=.25):
    for i in range(n):
        g = r_ent.normal(0, .33, 2); q = math.exp(-(g[0] ** 2 + g[1] ** 2) * 3); por(("concreto", "tijolo", "desc_creme", "concreto")[i % 4], caixa(*[round(v, 2) for v in (.08 + sorte() * .22, .05 + sorte() * .12, .08 + sorte() * .2)], .012), (x + g[0] * w, alt * q * sorte() + .03, z + g[1] * d), (sorte() * 50, sorte() * 180, sorte() * 50))
r_ent = np.random.default_rng(12)
def onibus(x, z, ry=0, linha="EIXO ANHANGUERA", mat="vagao_c", faixa="vagao_v"):
    """onibus urbano dos anos 80, quadradao, pintura inventada"""
    L, W, H = 10.6, 2.45, 2.95; P = lambda a, b, c: tuple(np.array((x, 0, z)) + rot(0, ry, 0) @ np.array((a, b, c))); pp = lambda m_, M, a, b, c, r=(0, 0, 0): por(m_, aplica(M, r=r), P(a, b, c), (0, ry, 0))
    lat = lambda l: [arred(-L / 2 + 1.75 + i * 1.32, 1.5, -L / 2 + 2.9 + i * 1.32, 2.42, .09, 3) for i in range(6)]
    cont = arred(-L / 2, .42, L / 2, H, .22, 5, (.4, .4, 1, 1)); rodas = [(-L / 2 + 2.35), (L / 2 - 2.9)]
    for l in (-1, 1):
        furo = lat(l) + ([arred(-L / 2 + .45, .55, -L / 2 + 1.4, 2.4, .06, 3), arred(L / 2 - 1.5, .55, L / 2 - .5, 2.4, .06, 3)] if l > 0 else [arred(-L / 2 + .45, 1.5, -L / 2 + 1.55, 2.42, .09, 3), arred(L / 2 - 1.45, 1.5, L / 2 - .35, 2.42, .09, 3)])
        pp(mat, grade(placa(cont, .05, furo, ch=.008), PASSO), 0, 0, l * W / 2); pp(faixa, caixa(L - .5, .3, .012, .003), 0, 1.12, l * (W / 2 + .03)); pp(faixa, caixa(L - .5, .05, .012, .003), 0, .9, l * (W / 2 + .03)); pp("preto", caixa(L - .3, 1.0, .01, 0), 0, 1.96, l * (W / 2 - .1))
        for f in furo: cq = [(a, b, l * (W / 2 + .012)) for a, b in f]; por("ferro", cano([P(*c) for c in cq], .022, 6, True))
        if l > 0:
            for a in (-L / 2 + .925, L / 2 - 1.0): pp("lata_cinza", caixa(.9, 1.84, .02, .005), a, 1.47, W / 2 - .03); pp("preto", caixa(.34, 1.4, .01, 0), a - .21, 1.55, W / 2 - .015); pp("preto", caixa(.34, 1.4, .01, 0), a + .21, 1.55, W / 2 - .015)
        for a in rodas:
            pp("borracha", torno([(0, 0), (.56, 0), (.56, .02), (0, .02)], 26), a, .52, l * (W / 2 + .015), (90 * l, 0, 0)); pp("borracha", torno([(.28, 0), (.42, -.01), (.48, .03), (.48, .22), (.42, .26), (.28, .24)], 26), a, .48, l * (W / 2 - .2), (90 * l, 0, 0)); pp("branco", torno([(0, .1), (.09, .1), (.1, .15), (.14, .12), (.27, .18), (.29, .24)], 22), a, .48, l * (W / 2 - .2), (90 * l, 0, 0))
    for f, l in ((1, -1), (-1, 1)):   # frente em -x
        pp(mat, placa(arred(-W / 2, .42, W / 2, H, .16, 4, (.4, .4, 1, 1)), .06, ch=.02), l * L / 2, 0, 0, (0, 90 * l, 0)); pp("preto", placa(arred(-W / 2 + .14, 1.42, W / 2 - .14, 2.36, .12, 4), .012, ch=.003), l * (L / 2 + .032), 0, 0, (0, 90 * l, 0)); pp(faixa, caixa(.012, .3, W - .3, .003), l * (L / 2 + .032), 1.12, 0); pp("inox", caixa(.14, .2, W - .1, .05, 2), l * (L / 2 + .05), .52, 0)
        for s_ in (-1, 1): pp("branco" if l < 0 else "vermelho", torno([(0, 0), (.11, 0), (.115, .02), (.09, .04), (0, .05)], 16), l * (L / 2 + .03), .86, s_ * .88, (0, 0, -90 * l)); pp("amarelo", caixa(.03, .1, .16, .01), l * (L / 2 + .035), .86, s_ * 1.08)
    pp("preto", caixa(.012, .26, 1.5, .003), -L / 2 - .034, 2.6, 0); pp("branco", aplica(texto(linha, "bebas", .19, .003, 0), r=(0, -90, 0)), -L / 2 - .042, 2.6, 0)
    pp(mat, caixa(L - .1, .06, W - .1, .02), 0, H - .03, 0); pp("lata_branca", caixa(.7, .14, .7, .04, 2), -1.8, H + .04, 0); pp("lata_branca", caixa(.7, .14, .7, .04, 2), 2.2, H + .04, 0); pp("ferro", caixa(L - .3, .1, W - .3, 0), 0, .45, 0)
    pp("preto", caixa(.012, .16, .42, .002), L / 2 + .035, .8, 0); sol(P(0, 1.5, 0), (L, 3, W), ry)
