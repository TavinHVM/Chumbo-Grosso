# ---------------------------------------------------------------- casa e predio baixo inteiros (quatro paredes, telhado, caixa d'agua, antena), pra rua ter corpo atras do muro e da fachada
_rc = np.random.default_rng(94)
def _jan(q, r, w, h, est, acesa, mat):
    """janela aplicada: vao escuro, caixilho, folha de veneziana ou vitro, pingadeira. q(a, b, c) = lugar na parede (c pra fora)"""
    por("luz_janela" if acesa else "preto", quadro(w, h), q(0, 0, .012), r); [por(mat, caixa(*t, .008), q(*p), r) for t, p in (((w + .12, .07, .07), (0, h / 2 + .03, .03)), ((w + .16, .06, .12), (0, -h / 2 - .03, .05)), ((.07, h, .07), (-w / 2 - .02, 0, .03)), ((.07, h, .07), (w / 2 + .02, 0, .03)))]
    if acesa: [por("lencol", dois_lados(np.array([q(l * w / 2, b_, .016) for b_ in (-h / 2, h / 2)] + [q(l * (w / 2 - w * (.16 + .10 * k)), b_, .016 + .006 * k) for k, b_ in ((1, -h / 2), (0, h / 2))][::1]), [[0, 1, 3, 2]])) for l in (-1, 1)]
    if est == 0:       # duas folhas de veneziana abertas
        for l in (-1, 1):
            por(mat, caixa(w / 2, h, .035, .006), q(l * (w * .76 + .05), 0, .045), r); [por(mat, caixa(w / 2 - .10, .022, .02, .003), q(l * (w * .76 + .05), -h / 2 + .10 + k * (h - .2) / 9, .068), r) for k in range(10)]
        por(mat, caixa(.05, h, .03, .004), q(0, 0, .03), r); por(mat, caixa(w, .04, .03, .004), q(0, h * .12, .03), r)
    elif est == 1:     # vitro basculante de ferro
        [por("ferro", caixa(w, .025, .025, .003), q(0, -h / 2 + (k + 1) * h / 4, .03), r) for k in range(3)]; [por("ferro", caixa(.025, h, .025, .003), q((k - .5) * w / 3 if k in (0, 1) else 0, 0, .03), r) for k in (0, 1)]
    else:              # grade de ferro na frente
        [por("ferro", cano([q(-w / 2 + (k + .5) * w / 7, -h / 2, .08), q(-w / 2 + (k + .5) * w / 7, h / 2, .08)], .008, 5)) for k in range(7)]; [por("ferro", caixa(w, .02, .012, 0), q(0, d * h, .08), r) for d in (-.32, .32)]; por(mat, caixa(.05, h, .03, .004), q(0, 0, .03), r)
def antena(x, y, z, h=2.6, ry=0):
    """espinha de peixe"""
    por("lata_cinza", cano([(x, y, z), (x, y + h, z)], .016, 6)); d = rot(0, ry, 0) @ np.array([1., 0, 0]); n = rot(0, ry, 0) @ np.array([0, 0, 1.]); b = np.array([x, y + h - .1, z]); por("lata_cinza", cano([b - d * .7, b + d * .9], .009, 5))
    for k in range(8): c = b + d * (-.6 + k * .2); w = .52 - k * .035; por("lata_cinza", cano([c - n * w / 2, c + n * w / 2], .005, 4))
def caixa_agua(x, y, z, r=.62): gira("concreto", [(0, 0), (r * .86, 0), (r, .85), (r * 1.05, .86), (r * 1.05, .92), (0, 1.0)], (x, y + .24, z), 20); [cx("caixote", (x + d, y + .12, z), (.12, .24, r * 2), .01) for d in (-.35, .35)]; tubo("lata_cinza", [(x + r * .8, y + .5, z), (x + r * 1.3, y + .5, z), (x + r * 1.3, y - .3, z)], .022, 6)
def casa(x, z, w, d, h, mat="desc_creme", teto="telha", ry=0, semente=0, acesas=.16, folha=None, barra="concreto"):
    """w = frente (eixo x local), d = fundura, h = altura ate o beiral. teto: telha (duas aguas), quatro, laje, zinco"""
    r = np.random.default_rng(1000 + semente); R_ = rot(0, ry, 0); P = lambda a, b, c: tuple(np.array((x, 0, z)) + R_ @ np.array((a, b, c), float)); folha = folha or ("tabua_verde", "tabua_azul", "tabua_branca", "madeira_escura")[semente % 4]
    por(mat, caixa(w, h + .02, d, 0), P(0, h / 2, 0), (0, ry, 0), divide=1.6); por(barra, caixa(w + .05, .8, d + .05, .01), P(0, .4, 0), (0, ry, 0), divide=1.6)
    nand = max(1, int(round(h / 3.1))); pe = h / nand; est = int(r.integers(3)); pu = float(r.uniform(-.3, .3)) * w
    for lado, (L_, off, g) in enumerate(((w, d / 2, 0), (w, d / 2, 180), (d, w / 2, 90), (d, w / 2, 270))):
        n = max(1, int(L_ / 2.9))
        if lado > 1 and r.random() < .3: n = max(0, n - 1)
        R2 = rot(0, ry + g, 0)
        for a in range(nand):
            for i in range(n):
                if r.random() < .16: continue
                u = (i + .5) * L_ / n - L_ / 2
                if lado == 0 and a == 0 and abs(u - pu) < 1.35: continue
                y = a * pe + pe * .56; q = lambda aa, b, c, u=u, y=y: tuple(np.array((x, y, z)) + R2 @ np.array((u + aa, b, off + c))); jw, jh = (1.05, 1.15) if est != 1 else (1.2, .8); _jan(q, (0, ry + g, 0), jw, jh, est if r.random() < .8 else 2, r.random() < acesas, folha)
            if a and r.random() < .7: q = lambda aa, b, c, y=a * pe: tuple(np.array((x, y, z)) + R2 @ np.array((aa, b, off + c))); por("creme" if mat != "creme" else "ocre", caixa(L_ + .10, .12, .08, .015), q(0, 0, .03), (0, ry + g, 0))
    # porta da frente com soleira e, em quase metade das casas, uma lampada acesa do lado: e ela que mostra o volume da parede de noite
    u = pu; R2 = rot(0, ry, 0); q = lambda aa, b, c: tuple(np.array((x, 0, z)) + R2 @ np.array((u + aa, b, d / 2 + c))); por(folha, caixa(.86, 2.05, .05, .006), q(0, 1.05, .02), (0, ry, 0)); [por("creme", caixa(*t, .01), q(*p_), (0, ry, 0)) for t, p_ in (((.10, 2.2, .10), (-.49, 1.1, .03)), ((.10, 2.2, .10), (.49, 1.1, .03)), ((1.10, .12, .10), (0, 2.18, .03)))]; por("concreto", caixa(1.2, .14, .5, .02), q(0, .07, .2), (0, ry, 0)); por("latao", esfera(.03, 8, 5), q(.34, 1.02, .07))
    for lado, (L_, off, g) in enumerate(((w, d / 2, 0), (d, w / 2, 90), (d, w / 2, 270))):
        if r.random() < (.55 if lado == 0 else .28): R2 = rot(0, ry + g, 0); a = float(r.uniform(-.35, .35)) * L_; y_ = min(h - .5, 2.55); q = lambda aa, b, c: tuple(np.array((x, y_, z)) + R2 @ np.array((a + aa, b, off + c))); por("ferro", cano([q(0, .05, 0), q(0, .10, .16), q(0, .02, .22)], .012, 5)); por("lata_verde", torno([(.03, .05), (.05, .05), (.14, -.02), (.13, -.03), (.03, .03)][::-1], 14), q(0, 0, .22)); por("luz_lampada", esfera(.045, 9, 6), q(0, -.02, .22)); lamp(q(0, -.10, .26), "ffc078", 1.3, 6, w=float(r.uniform(22, 42)))
    if teto in ("telha", "quatro", "zinco"):
        b = .45; inc = .32 if teto != "zinco" else .12; W2, D2 = w / 2 + b, d / 2 + b; cu = h + D2 * inc; hip = min(D2, W2 - .4) if teto == "quatro" else 0; T_ = "zinco" if teto == "zinco" else "telha"; e = .09
        A = [(-W2, h - b * inc * 0, D2), (W2, h, D2), (W2 - hip, cu, 0), (-W2 + hip, cu, 0)]; B = [(W2, h, -D2), (-W2, h, -D2), (-W2 + hip, cu, 0), (W2 - hip, cu, 0)]; faces = [A, B]
        if hip: faces += [[(W2, h, D2), (W2, h, -D2), (W2 - hip, cu, 0)], [(-W2, h, -D2), (-W2, h, D2), (-W2 + hip, cu, 0)]]
        else: por(mat, dois_lados(np.array([P(l * w / 2, y_, z_) for l in (-1, 1) for y_, z_ in ((h - .05, d / 2), (h - .05, -d / 2), (h + b * inc, -d / 2), (cu, 0), (h + b * inc, d / 2))]), [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]])); [por(mat, dois_lados(np.array([P(-w / 2, h - .05, s_ * d / 2), P(w / 2, h - .05, s_ * d / 2), P(w / 2, h + b * inc, s_ * d / 2), P(-w / 2, h + b * inc, s_ * d / 2)]), [[0, 1, 2, 3]])) for s_ in (-1, 1)]
        for Fc in faces:
            Va = np.array(Fc, float); comp = np.linalg.norm(Va[-1] - Va[0] if len(Fc) == 4 else Va[2] - Va[0]); ax = Va[1] - Va[0]; ax /= np.linalg.norm(ax); nn = np.cross(Va[1] - Va[0], Va[2] - Va[0]); nn /= np.linalg.norm(nn); ay = np.cross(nn, ax); uv = [(float((v - Va[0]) @ ax), -float((v - Va[0]) @ ay)) for v in Va]; Vt = np.vstack([Va + [0, e, 0], Va]); k = len(Va); idx = list(range(k)); por(T_, (np.array([P(*v) for v in Vt[:k]]), [idx], [uv]), divide=1.6); por("viga", (np.array([P(*v) for v in Vt[k:]]), [idx[::-1]], [uv[::-1]]))
        [por("madeira_escura", caixa(2 * W2, .16, .04, .005), P(0, h + .02, s_ * D2), (0, ry, 0)) for s_ in (-1, 1)]; [por("madeira_escura", caixa(.04, .16, 2 * D2, .005), P(s_ * W2, h + .02, 0), (0, ry, 0)) for s_ in (-1, 1)] if hip else [por("madeira_escura", cano([P(s_ * W2, h + .03, D2), P(s_ * W2, cu + .03, 0), P(s_ * W2, h + .03, -D2)], .06, 4)) for s_ in (-1, 1)]
        if T_ == "telha": por("telha", cano([P(-W2 + hip, cu + .09, 0), P(W2 - hip, cu + .09, 0)], .10, 8)); [por("telha", cano([P(sx * W2, h + .10, sz * D2), P(sx * (W2 - hip), cu + .09, 0)], .08, 7)) for sx in (-1, 1) for sz in (-1, 1)] if hip else None
        an = P(w * .2, cu - .1, 0); antena(*an, 2.4, float(r.uniform(0, 180))) if r.random() < .8 else None
        if r.random() < .35: ch_ = P(-w * .28, 0, d * .12); por("tijolo", caixa(.5, 1.3, .5, .02), (ch_[0], cu + .2, ch_[2]), (0, ry, 0)); por("concreto", caixa(.62, .08, .62, .01), (ch_[0], cu + .88, ch_[2]), (0, ry, 0))
    else:
        por("concreto", caixa(w + .5, .16, d + .5, .02), P(0, h + .08, 0), (0, ry, 0), divide=1.6)
        for g, L_, off in ((0, w, d / 2), (180, w, d / 2), (90, d, w / 2), (270, d, w / 2)): por(mat, caixa(L_ + .02, .75, .14, .01), tuple(np.array((x, h + .5, z)) + rot(0, ry + g, 0) @ np.array((0, 0, off - .07))), (0, ry + g, 0), divide=1.6)
        a = P(w * .24, h + .16, -d * .18); caixa_agua(*a, float(r.uniform(.55, .75))); antena(*P(-w * .3, h + .16, d * .2), 2.8, float(r.uniform(0, 180)))
        if r.random() < .6: a, b_ = P(-w * .38, h + 1.9, -d * .3), P(w * .10, h + 1.9, -d * .3); tubo("ferro", [P(-w * .38, h, -d * .3), a], .02, 5); tubo("ferro", [P(w * .10, h, -d * .3), b_], .02, 5); tubo("fio", catenaria(a, b_, .15, 8), .005, 3)
        if r.random() < .5: por(mat, caixa(2.4, 2.3, 2.6, 0), P(-w * .22, h + 1.3, d * .1 - .4), (0, ry, 0), divide=1.6); por("concreto", caixa(2.8, .12, 3.0, .02), P(-w * .22, h + 2.5, d * .1 - .4), (0, ry, 0))
def rua_de_casas(lista, y=0):
    for i, c in enumerate(lista): casa(*c[:5], **{"semente": i * 7 + 3, **(c[5] if len(c) > 5 else {})})
def palmeira_real(x, z, alt=9., semente=0, folhas=15):
    """palmeira imperial: tronco cinza anelado com barriga, palmito verde liso, copa de folha comprida que cai"""
    r = np.random.default_rng(300 + semente); y = np.linspace(0, alt, 46); rr = np.interp(y / alt, [0, .04, .12, .45, .8, 1], [.36, .27, .22, .235, .17, .14]) * (1 + .022 * (np.arange(46) % 2)); por("concreto", torno([(float(a), float(b)) for a, b in zip(rr, y)], 16), (x, 0, z)); gira("planta", [(.14, 0), (.17, .15), (.15, .8), (.10, 1.3), (.05, 1.5), (0, 1.52)], (x, alt, z), 14); cil((x, 1.5, z), .3, 3.); c = np.array([x, alt + 1.25, z]); V, F, n = [], [], 0
    for i in range(folhas):
        a = i * 2.39996 + r.normal(0, .12); el = np.interp(i, [0, folhas - 1], [1.15, .05]) + r.normal(0, .08); L_ = 2.9 * r.uniform(.85, 1.1); d = np.array([math.cos(a), 0, math.sin(a)]); lat = np.array([-d[2], 0, d[0]]); t = np.linspace(0, 1, 15); eixo = c + np.outer(L_ * (t * math.cos(el) + .10 * t ** 2), d) + np.outer(L_ * (t * math.sin(el) - .72 * t ** 2.1), [0, 1, 0]); por("planta", cano(eixo, [.032, .018, .006], 5))
        for k in range(1, 14):
            for s_ in (-1, 1):
                for j in (0, .5):
                    b = eixo[k] * (1 - j) + eixo[min(k + 1, 14)] * j; w = .62 * math.sin(pi * min(1, (k + j) / 14 * .9 + .12)) ** .7 * r.uniform(.85, 1.1); ta = eixo[min(k + 1, 14)] - eixo[k]; ta /= max(np.linalg.norm(ta), 1e-6); di = lat * s_ * .86 + ta * .52 - np.array([0, .42 + .25 * r.random(), 0]); di /= np.linalg.norm(di); m1 = b + di * w * .5 + [0, .03, 0]; p2 = b + di * w - [0, .07, 0]; la = ta * .028; V += [b - la * .6, b + la * .6, m1 + la, m1 - la, p2]; F += [[n, n + 1, n + 2, n + 3], [n + 3, n + 2, n + 4]]; n += 5
    por("planta", dois_lados(np.array(V), F), grupo="fixo_v")
def bananeira(x, z, alt, seed):
    """touceira: tronco de bainha marrom e verde, folha larga rasgada pelo vento, folha seca caida"""
    r = np.random.default_rng(seed); th = [(.15, 0), (.135, alt * .2), (.115, alt * .55), (.085, alt * .9), (.05, alt + .12), (0, alt + .14)]; por("viga", torno(th[:3], 12), (x, 0, z)); por("planta", torno([(.112, alt * .5), *th[2:]], 12), (x, 0, z)); cil((x, .8, z), .18, 1.6)
    for k in range(5): a = r.uniform(0, 6.3); q = np.array([x + .13 * math.cos(a), alt * r.uniform(.3, .75), z + .13 * math.sin(a)]); por("viga", cano([q, q + [.10 * math.cos(a), -.25, .10 * math.sin(a)], q + [.13 * math.cos(a), -.7, .13 * math.sin(a)]], [.03, .04, .01], 5))
    for i in range(10):
        seca = i >= 8; a = i * 2.4 + r.normal(0, .2); L_ = r.uniform(1.5, 2.1); el = r.uniform(.75, 1.25) if not seca else .3; d = np.array([math.cos(a), 0, math.sin(a)]); lat = np.array([-d[2], 0, d[0]]); t = np.linspace(0, 1, 17); b = np.array([x, alt, z]) + d * .05; eixo = b + np.outer(L_ * t * math.cos(el * .8), d) + np.outer(L_ * (t * math.sin(el) - (.92 if not seca else 1.5) * t ** 2.2), [0, 1, 0]); mt = "viga" if seca else "planta"; por(mt, cano(eixo, [.035, .022, .006], 5)); V, F, n = [], [], 0; lg = .30 * np.interp(t, [0, .16, .3, .75, .95, 1], [0, .25, .95, 1, .4, 0])
        for s_ in (-1, 1):
            k = 1
            while k < 16:
                m2 = min(16, k + int(r.integers(1, 4))); cai = r.uniform(.12, .55); torc = r.normal(0, .05)      # cada tira rasgada cai do seu jeito
                for u in range(k, m2): Q_ = [eixo[u] + [0, .012, 0], eixo[u + 1] + [0, .012, 0]]; pt = [eixo[v] + lat * s_ * lg[v] * .55 + [0, .045 - cai * lg[v] * .3 + torc * .3, 0] for v in (u + 1, u)]; pf = [eixo[v] + lat * s_ * lg[v] * (1 - cai * .22) + d * .05 + [0, -cai * lg[v] + torc, 0] for v in (u + 1, u)]; V += [*Q_, *pt, *pf]; F += [[n, n + 1, n + 2, n + 3], [n + 3, n + 2, n + 4, n + 5]]; n += 6
                k = m2
        por(mt, dois_lados(np.array(V), F), grupo="fixo_v")

def banca(x, z, ry=0, y=0, mat="lata_verde", nome="REVISTAS", acesa=False):
    """banca de jornal fechada de noite: porta de enrolar com cadeado, testeira com letreiro, teto abaulado, vitrine lateral com capa desbotada"""
    P = lambda a, b, c: tuple(np.array((x, y, z)) + rot(0, ry, 0) @ np.array((a, b, c), float)); r = (0, ry, 0); W, D_, H = 2.7, 1.5, 2.3; pc = lambda mt, M, p, rr=(0, 0, 0): por(mt, aplica(M, r=rr), P(*p), r)
    pc("concreto", caixa(W + .16, .10, D_ + .16, .02), (0, .05, 0)); [pc(mat, caixa(.10, H, .10, .02, 2), (sx * (W / 2 - .05), .1 + H / 2, sz * (D_ / 2 - .05))) for sx in (-1, 1) for sz in (-1, 1)]
    pc(mat, caixa(W - .1, H, .03, .004), (0, .1 + H / 2, -D_ / 2 + .03)); [pc(mat, caixa(.012, H - .1, .02, .003), (d, .1 + H / 2, -D_ / 2 + .006)) for d in np.arange(-1.1, 1.2, .22)]
    n = 60; pf = [(.018 * abs(math.sin(i * pi / 4)), .18 + i * 1.72 / n) for i in range(n + 1)]; M = varre([(W / 2 - .12, 0), (-W / 2 + .12, 0)], pf); f = M[1][len(M[1]) // 2]; nn = np.cross(M[0][f[1]] - M[0][f[0]], M[0][f[2]] - M[0][f[0]]); M = varre([(-W / 2 + .12, 0), (W / 2 - .12, 0)], pf) if nn[2] < 0 else M; pc("lata_cinza", M, (0, 0, D_ / 2 - .05)); pc("ferro", caixa(W - .2, .09, .05, .01), (0, .16, D_ / 2 - .03)); [(pc("ferro", caixa(.10, .035, .04, .006), (d, .21, D_ / 2 - .005)), pc("latao", caixa(.05, .055, .025, .008, 2), (d, .165, D_ / 2 + .015)), pc("inox", cano([(d - .015, .19, D_ / 2 + .015), (d - .015, .225, D_ / 2 + .015), (d + .015, .225, D_ / 2 + .015), (d + .015, .19, D_ / 2 + .015)], .004, 5), (0, 0, 0))) for d in (-.75, .75)]
    pc(mat, caixa(W, .44, .16, .02, 2), (0, 2.16, D_ / 2 - .02)); pc("luz_letra" if acesa else "creme", caixa(W - .24, .30, .02, .004), (0, 2.16, D_ / 2 + .065)); pc("vermelho" if not acesa else "preto", texto(nome, "bebas", .27, .008, 0), (0, 2.155, D_ / 2 + .082)); [pc("inox", caixa(.02, .32, .03, .003), (d, 2.16, D_ / 2 + .07)) for d in (-W / 2 + .11, W / 2 - .11)]
    teto = [(-D_ / 2 - .12, 2.40), (-D_ / 2 - .10, 2.46), (-.45, 2.56), (0, 2.59), (.45, 2.57), (D_ / 2 + .30, 2.46), (D_ / 2 + .33, 2.40), (D_ / 2 + .28, 2.385), (-D_ / 2 - .08, 2.385)]; V = np.array([(l * (W / 2 + .14), b, a) for l in (-1, 1) for a, b in teto]); k = len(teto); F = [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)] + [list(range(k))[::-1], [k + i for i in range(k)]]; vol = sum(np.dot(V[f[0]], np.cross(V[f[1]], V[f[2]])) for f in F[:-2]); pc(mat, (V, F if vol > 0 else [f[::-1] for f in F], None), (0, 0, 0))
    for l in (-1, 1):
        pc(mat, caixa(.03, H - 1.5, D_ - .12, .004), (l * (W / 2 - .03), .85, 0)); pc("preto", caixa(.02, 1.08, D_ - .2, 0), (l * (W / 2 - .05), 1.80 - .0, 0)); pc("inox", cano([(l * (W / 2 - .02), b, a) for a, b in arred(-D_ / 2 + .12, 1.26, D_ / 2 - .12, 2.30, .03, 2)], .014, 5, True), (0, 0, 0)); pc("vidro", quadro(D_ - .26, 1.02), (l * (W / 2 - .02), 1.78, 0), (0, 90 * l, 0))
        for i, (dz, b) in enumerate(((-.42, 1.98), (0, 1.99), (.42, 1.97), (-.42, 1.52), (0, 1.51), (.42, 1.53))):
            nm = ("fig_cartaz_baile", "fig_cartaz_ouro", "fig_cartaz_circo")[(i + int(abs(x))) % 3]
            pc(nm, quadro(.30, .42), (l * (W / 2 - .034), b, dz), (0, 90 * l, 0))
    pc("branco", caixa(.42, .22, .30, .02), (-.7, 2.66, -.2)); pc("preto", caixa(.34, .14, .01, 0), (-.7, 2.66, -.045)); c = P(0, 1.3, 0); sol(c, (W, 2.6, D_), ry)
    for i in range(3): a = P(-1.05 + i * .34, 0, D_ / 2 + .22); jornal(a[0], a[2], ry + 14 * i, y + .012 + i * .006)
# ---------------------------------------------------------------- o que fica atras dos muros de cada fase: (x, z, frente, fundura, altura, {...})
CASARIO = {
 "bar": [(-27.6, 20.2, 10.8, 8.2, 6.15, dict(mat="creme", teto="laje", acesas=.1)), (-39.5, 25.0, 9.5, 8, 6.6, dict(mat="desc_azul", teto="laje")), (-50.5, 24.5, 8, 9, 3.6, dict(mat="desc_branco", teto="telha", ry=90)), (-17.0, 24.6, 8.6, 7.6, 3.7, dict(mat="ocre", teto="quatro")), (-7.6, 25.4, 8.2, 8, 6.5, dict(mat="desc_creme", teto="telha")), (3.4, 24.8, 9.5, 7.5, 3.8, dict(mat="desc_verde", teto="telha")), (14.6, 25.6, 8.6, 9, 9.4, dict(mat="desc_branco", teto="laje", acesas=.3)),
         (22.2, 4.0, 8, 8.5, 7.2, dict(mat="ocre", teto="laje", ry=-90)), (22.6, 13.6, 8.4, 8, 5.9, dict(mat="tijolo", teto="zinco", ry=-90)), (13.2, -5.0, 8.4, 8.0, 6.3, dict(mat="desc_azul", teto="telha", ry=90)), (14.0, -15.6, 9, 9, 9.6, dict(mat="desc_creme", teto="laje", ry=-90)),
         (-11.5, -26.5, 8.4, 8, 3.7, dict(mat="tijolo", teto="telha")), (-1.8, -28.2, 8.2, 7.5, 6.6, dict(mat="desc_branco", teto="laje", acesas=.3)), (8.6, -27.0, 9.4, 8, 3.8, dict(mat="desc_verde", teto="quatro")), (-20.4, -14.6, 9, 8.4, 6.2, dict(mat="creme", teto="telha", ry=90)), (-21.0, -25.6, 9, 9, 3.6, dict(mat="desc_azul", teto="telha", ry=90)),
         (-28.6, -7.6, 9, 8, 6.3, dict(mat="desc_verde", teto="laje")), (-39.2, -6.8, 10, 8.4, 3.7, dict(mat="tijolo", teto="telha")), (-53.4, 2.0, 10, 8.4, 6.6, dict(mat="desc_creme", teto="laje", ry=90)), (-54.0, 12.8, 9.6, 9, 3.8, dict(mat="ocre", teto="quatro", ry=90))],
 "estacao": [(-13.8, 23.4, 9.6, 8.4, 6.5, dict(mat="desc_creme", teto="laje")), (-3.2, 23.0, 9, 8, 3.8, dict(mat="tijolo", teto="telha")), (6.8, 24.0, 9, 9, 9.4, dict(mat="desc_azul", teto="laje", acesas=.3)), (17.0, 23.0, 9.4, 8, 3.8, dict(mat="ocre", teto="quatro")), (-22.4, 1.0, 9.4, 9, 6.4, dict(mat="desc_verde", teto="telha", ry=90)), (-22.8, 12.0, 10, 9, 3.8, dict(mat="creme", teto="telha", ry=90)), (-22.0, -9.4, 9, 8.4, 9.3, dict(mat="desc_branco", teto="laje", ry=90, acesas=.3)),
         (21.6, 12.0, 11, 9.6, 6.4, dict(mat="desc_creme", teto="telha", ry=-90)), (36.6, 4.4, 9, 9, 6.4, dict(mat="tijolo", teto="laje", ry=-90)), (36.8, -8.4, 12, 9, 3.9, dict(mat="desc_azul", teto="telha", ry=-90)), (-19.0, -41.6, 17, 10, 6.8, dict(mat="tijolo", teto="zinco")), (1.2, -42.6, 18, 11, 7.6, dict(mat="desc_branco", teto="zinco")), (21.8, -41.8, 17, 10, 6.6, dict(mat="tijolo", teto="telha"))],
 "hotel": [(-41.0, 4.6, 9.4, 9, 6.4, dict(mat="desc_creme", teto="laje", ry=90)), (-41.4, 15.0, 9.4, 9.6, 3.8, dict(mat="tijolo", teto="telha", ry=90)), (41.4, 3.4, 9, 9, 9.4, dict(mat="desc_verde", teto="laje", ry=-90, acesas=.3)), (41.0, 13.6, 10, 9, 6.3, dict(mat="ocre", teto="telha", ry=-90)), (-26.0, -12.6, 13, 9, 6.6, dict(mat="desc_azul", teto="laje")), (-39.6, -6.6, 9.6, 9, 9.4, dict(mat="desc_branco", teto="laje", ry=90, acesas=.3)), (24.6, -13.0, 12, 9, 6.6, dict(mat="tijolo", teto="telha")), (39.8, -8.0, 10, 9, 6.4, dict(mat="desc_creme", teto="telha", ry=-90)), (-24.0, 43.6, 19, 10, 7.2, dict(mat="tijolo", teto="zinco", ry=180)), (-1.6, 44.4, 20, 11, 6.4, dict(mat="desc_branco", teto="zinco", ry=180)), (22.6, 43.4, 19, 10, 8.0, dict(mat="tijolo", teto="telha", ry=180))],
 "frigorifico": [(-42.6, 6.0, 10, 9, 3.8, dict(mat="tijolo", teto="telha", ry=90)), (-43.4, 18.4, 9.4, 9, 6.4, dict(mat="desc_azul", teto="laje", ry=90)), (-42.4, 30.6, 10, 9, 3.8, dict(mat="ocre", teto="quatro", ry=90)), (43.0, 16.0, 10, 9, 3.9, dict(mat="desc_verde", teto="telha", ry=-90)), (42.4, 28.4, 9.6, 9, 6.4, dict(mat="tijolo", teto="laje", ry=-90)), (-14.6, 49.6, 10, 9, 3.8, dict(mat="desc_creme", teto="telha", ry=180)), (11.4, 50.2, 10, 9, 6.4, dict(mat="desc_branco", teto="laje", ry=180)), (24.6, 49.0, 10, 8.4, 3.8, dict(mat="tijolo", teto="telha", ry=180))],
 "praca": [(-9.6, 95.0, 14, 9, 12.6, dict(mat="desc_creme", teto="laje", ry=180, acesas=.25)), (9.4, 96.0, 14, 9, 9.6, dict(mat="desc_azul", teto="laje", ry=180, acesas=.25)), (-26.6, 94.0, 12, 10, 9.4, dict(mat="ocre", teto="laje", ry=180)), (27.0, 94.0, 12, 10, 12.8, dict(mat="desc_branco", teto="laje", ry=180, acesas=.25)), (-54.0, -46.0, 14, 11, 12.6, dict(mat="desc_verde", teto="laje", ry=50, acesas=.2)), (62.0, -22.0, 12, 11, 12.8, dict(mat="desc_azul", teto="laje", ry=-60, acesas=.2)), (66.8, 22.0, 14, 10, 9.4, dict(mat="ocre", teto="laje", ry=-90, acesas=.2)), (26.0, -58.0, 13, 10, 15.6, dict(mat="desc_branco", teto="laje", ry=20, acesas=.25)), (-30.0, -58.6, 14, 10, 12.6, dict(mat="desc_creme", teto="laje", ry=-20, acesas=.25))],
}
if "FASE" in globals() and FASE in CASARIO and "SO_DEFINE" not in globals(): rua_de_casas(CASARIO[FASE])
if "FASE" in globals() and FASE == "praca" and "SO_DEFINE" not in globals(): [palmeira_real(x, z, a, i) for i, (x, z, a) in enumerate(((0, 62.7, 10.5), (0, 68.2, 11.2), (0, 73.7, 10.0), (0, 79.4, 10.8), (-56, -4.4, 11.5), (-56, 8.6, 10.8), (-56, -13.0, 11.0)))]
