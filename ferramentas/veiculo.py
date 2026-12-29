# ---------------------------------------------------------------- carro de rua dos anos 80, inventado: lateral recortada de verdade (caixa de roda, janela), por dentro tem banco e volante
def carro(px, pz, ry, mat, g="fixo", tipo=None, estofo=None, extra=None):
    """frente pra +x. tipo: seda, hatch ou perua (None sorteia pelo lugar)"""
    g = "fixo_v" if g == "fixo" else g
    s0 = int(abs(px * 7.3 + pz * 13.1) * 10); tipo = tipo or ("seda", "hatch", "seda", "perua")[s0 % 4]; estofo = estofo or ("couro", "borracha", "colcha", "couro_verde")[s0 // 4 % 4]
    Q = lambda M, p=(0, 0, 0), r=(0, 0, 0), e=1.: aplica(aplica(M, p, r, e), (px, 0, pz), (0, ry, 0)); pp = lambda mt, M, p=(0, 0, 0), r=(0, 0, 0), e=1.: por(mt, Q(M, p, r, e), grupo=g)
    traz = {"seda": -2.06, "hatch": -1.80, "perua": -2.06}[tipo]; RF, RT = 1.30, {"seda": -1.27, "hatch": -1.20, "perua": -1.27}[tipo]; RA, YR = .345, .315
    W = lambda x: np.interp(x, [-2.1, -1.9, -1.2, 0, 1.2, 1.85, 2.08], [.735, .785, .815, .825, .815, .78, .715])
    def zz(x, y):
        z = W(x) - np.interp(y, [.22, .34, .5, .695, .706, .90, .918], [.045, .012, 0, 0, .009, .030, .044]); return z - np.maximum(0, np.asarray(y) - .918) * .33
    arco = lambda c, n=18: [(c + RA * math.cos(a), YR + RA * math.sin(a)) for a in np.linspace(pi + .23, -.23, n)]
    teto = {"seda": [(.30, 1.372), (-.2, 1.39), (-.68, 1.375), (-.80, 1.345)], "hatch": [(.30, 1.372), (-.2, 1.388), (-.86, 1.368), (-1.02, 1.335)], "perua": [(.30, 1.372), (-.2, 1.392), (-1.60, 1.372), (-1.78, 1.33)]}[tipo]
    tras = {"seda": [(-1.335, .948), (-1.42, .925), (-1.96, .888), (-2.045, .845), (-2.06, .60), (-2.05, .42)], "hatch": [(-1.58, .95), (-1.70, .915), (-1.785, .845), (-1.80, .60), (-1.79, .42)], "perua": [(-1.965, .95), (-2.03, .90), (-2.055, .84), (-2.06, .60), (-2.05, .42)]}[tipo]
    frente = [(2.05, .42), (2.055, .66), (2.02, .738), (1.62, .832), (1.05, .908), (.985, .930), (.465, 1.342)]
    cont = [(traz + .10, .29), *arco(RT), *arco(RF), (1.97, .29), *frente, *teto, *tras]
    def quina(P, r, n=4):
        """poligono de canto arredondado"""
        out = []; P = [np.array(p, float) for p in P]
        for i in range(len(P)):
            a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; u, v = (a - b), (c - b); lu, lv = np.linalg.norm(u), np.linalg.norm(v); k = min(r, lu * .45, lv * .45); A, C = b + u / lu * k, b + v / lv * k; out += [tuple((1 - t) ** 2 * A + 2 * t * (1 - t) * b + t * t * C) for t in np.linspace(0, 1, n)]
        return out
    B0 = -.16 if tipo != "hatch" else -.36      # coluna do meio
    J = [quina([(.905, .962), (.445, 1.318), (B0 + .035, 1.332), (B0 + .035, .962)], .035)]
    J += {"seda": [quina([(B0 - .035, .962), (B0 - .035, 1.332), (-.70, 1.325), (-1.045, 1.06), (-1.06, .962)], .035)], "hatch": [quina([(B0 - .04, .962), (B0 - .04, 1.330), (-.90, 1.318), (-1.29, .985), (-1.29, .962)], .035)], "perua": [quina([(B0 - .035, .962), (B0 - .035, 1.332), (-.95, 1.330), (-1.02, .962)], .035), quina([(-1.09, .962), (-1.03, 1.330), (-1.64, 1.318), (-1.80, .962)], .035)]}[tipo]
    lado = grade(placa(cont, .022, J, ch=.0035), .125); V = lado[0].copy(); V[:, 2] += zz(V[:, 0], V[:, 1]); lado = (V, lado[1], None); vira = lambda M: aplica(M, esc=(1, 1, -1))
    pp(mat, lado); pp(mat, vira(lado))
    def fita(P, larg, sobe=.0125, passo=.07):
        """risco fininho acompanhando a lataria"""
        P = np.array(P, float); d = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(d)]); t = np.linspace(0, s[-1], max(2, int(s[-1] / passo))); q = np.stack([np.interp(t, s, P[:, i]) for i in (0, 1)], 1); T = np.gradient(q, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1); V = []
        for k in (-1, 1): e = q + N * k * larg / 2; V.append(np.column_stack([e, zz(e[:, 0], e[:, 1]) + sobe]))
        n = len(q); return dois_lados(np.vstack(V), [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)])
    def nos2(mt, M): pp(mt, M); pp(mt, vira(M))
    portas = {"seda": [[(.935, .26), (.955, .62), (.925, .945)], [(B0, .25), (B0, 1.345)], [(-.875, .27), (-.90, .52), (-1.03, .74), (-1.085, .955)]], "perua": [[(.935, .26), (.955, .62), (.925, .945)], [(B0, .25), (B0, 1.345)], [(-.875, .27), (-.90, .52), (-1.03, .74), (-1.055, .955), (-.99, 1.345)]], "hatch": [[(.935, .26), (.955, .62), (.925, .945)], [(B0, .25), (B0, 1.345)]]}[tipo]
    for P in portas: nos2("preto", fita(P, .0055))
    nos2("preto", fita([(.935, .262), (-.875 if tipo != "hatch" else B0, .262)], .005)); nos2("preto", fita([(1.05, .893), (1.62, .818), (2.0, .727)], .005))
    ab = [(RT + .30 - k, .72 + j) for k, j in ((0, 0), (.13, 0), (.13, .12), (0, .12), (0, 0))]; pp("preto", fita(ab, .004))
    fr = RF + RA + .03; at = RT - RA - .03        # friso de borracha com filete, interrompido nas rodas
    for a, b in ((RF - RA - .03, RT + RA + .03),): nos2("borracha", fita([(a, .515), (b, .515)], .052, .021)); nos2("inox", fita([(a, .515), (b, .515)], .010, .0225))
    [nos2("borracha", cano([(x, y, zz(x, y) + .011) for x, y in j], .0075, 5, True)) for j in J]; nos2("inox", cano([(x, .936, float(zz(x, .936)) + .012) for x in np.linspace(.90, {"seda": -1.24, "hatch": -1.48, "perua": -1.88}[tipo], 16)], .007, 5))
    for c in (RF, RT): nos2(mat, cano([(x, y, float(zz(x, y)) + .008) for x, y in [(c + (RA + .006) * math.cos(a), YR + (RA + .006) * math.sin(a)) for a in np.linspace(-.2, pi + .2, 20)]], .0125, 6))
    for x in ((B0 + .10, -1.02 + .10) if tipo != "hatch" else (B0 + .10,)): y = .80; q = float(zz(x, y)); [(pp("preto", caixa(.15, .045, .012, .004), (x, y, l * (q + .010))), pp("inox", caixa(.135, .018, .022, .006, 2), (x, y + .008, l * (q + .020)))) for l in (-1, 1)]
    # ---- chapas que atravessam: capo, teto, traseira, para-brisa
    def loft(P, c, m_=13, passo=.07, exp=2., vinco=0., dentro=0., cs=None):
        P = np.array(P, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); t = np.unique(np.concatenate([s, np.linspace(0, s[-1], max(2, int(s[-1] / passo)))])); q = np.stack([np.interp(t, s, P[:, i]) for i in (0, 1)], 1); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([T[:, 1], -T[:, 0]], 1); mi = q.mean(0); N *= 1 if ((q - [0, .6]) * N).sum() > 0 else -1; v = np.linspace(-1, 1, m_); cc = np.interp(t, s, cs) if cs else np.full(len(t), c); vi = vinco * np.clip((q[:, 0] - 1.02) * 5, 0, 1) * np.clip((1.98 - q[:, 0]) * 5, 0, 1); k = cc[:, None] * (1 - np.abs(v) ** exp) + vi[:, None] * np.exp(-((np.abs(v) - .52) / .05) ** 2); V = np.stack([q[:, None, 0] + N[:, None, 0] * k, q[:, None, 1] + N[:, None, 1] * k, v[None] * (zz(q[:, 0], q[:, 1])[:, None] + .009 - dentro)], -1).reshape(-1, 3); n = len(t)
        F = [[i * m_ + j, i * m_ + j + 1, (i + 1) * m_ + j + 1, (i + 1) * m_ + j] for i in range(n - 1) for j in range(m_ - 1)]; f = F[len(F) // 2]; nn = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])[:2]; F = F if nn @ N[n // 2] > 0 else [f[::-1] for f in F]; return dois_lados(V, F)
    pp(mat, loft([(2.05, .42), (2.055, .66), (2.02, .738), (1.62, .832), (1.05, .908)], 0, 25, exp=2.4, vinco=.006, cs=[.050, .050, .046, .040, .040])); pp("preto", loft([(1.05, .908), (.985, .930)], .040, exp=2.6)); pp(mat, loft([(.465, 1.342), *teto], .040, exp=2.4)); 
    vp = [(.985, .930), (.465, 1.342)]; pp("vidro_carro", loft(vp, .046, dentro=.045, exp=2.2)); vt = [teto[-1], tras[0]]; pp("vidro_carro", loft(vt, .040, dentro=.05, exp=2.2)); pp(mat, loft(tras, 0, 21, exp=2.4, cs=[.036] * (len(tras) - 3) + [.042, .045, .045])); 
    fim_v = lambda P, c, dn: [np.array([P[i][0], P[i][1]]) for i in (0, 1)]
    for P, c in ((vp, .046), (vt, .040)):      # borracha em volta do vidro
        A, B = np.array(P[0]), np.array(P[1]); T = (B - A) / np.linalg.norm(B - A); N = np.array([T[1], -T[0]]); N = N if N @ (A - [0, .6]) > 0 else -N; L = lambda q, v: (q[0] + N[0] * c * (1 - abs(v) ** 2.2), q[1] + N[1] * c * (1 - abs(v) ** 2.2), v * (float(zz(*q)) - .036)); borda = [L(A, v) for v in np.linspace(-1, 1, 11)] + [L(A + (B - A) * t, 1) for t in np.linspace(.1, .9, 6)] + [L(B, v) for v in np.linspace(1, -1, 11)] + [L(A + (B - A) * t, -1) for t in np.linspace(.9, .1, 6)]; pp("borracha", cano(borda, .013, 6, True))
        for l in (-1, 1): e = [(q[0], q[1], l * (float(zz(*q)) - .012)) for q in (A + (B - A) * t for t in np.linspace(-.03, 1.03, 8))]; pp(mat, cano(e, .022, 7))
    def risca(q, c, exp=2.4, n=(0, 1), ate=.985):
        n = np.array(n, float) / np.hypot(*n); return cano([(q[0] + n[0] * (c * (1 - abs(v) ** exp) + .001), q[1] + n[1] * (c * (1 - abs(v) ** exp) + .001), v * (float(zz(*q)) + .009)) for v in np.linspace(-ate, ate, 25)], .0035, 4)
    pp("preto", risca((2.020, .7385), .046, n=(.62, .78))); pp("preto", risca(tras[3] if tipo == "seda" else tras[2], .042, n=(-.7, .72)))
    # ---- frente: grade, farol, pisca; tras: lanterna em gomos
    xf = lambda z: 2.056 + .050 * (1 - (z / .72) ** 2); xt = lambda z: traz - .045 * (1 - (z / .74) ** 2)
    pp("preto", placa(quina([(-.40, -.062), (.40, -.062), (.40, .062), (-.40, .062)], .012), .03, ch=.004), (xf(0) - .012, .655, 0), (0, 90, 0)); [pp("inox" if k in (0, 4) else "ferro", caixa(.014, .008, .79, .002), (xf(0) + .008, .601 + k * .027, 0)) for k in range(5)]; [pp("ferro", caixa(.010, .11, .006, .001), (xf(0) + .004, .655, z)) for z in np.linspace(-.36, .36, 13)]
    for l in (-1, 1):
        z = l * .535; a = -l * 7; pp("preto", caixa(.05, .142, .285, .010), (xf(z) - .012, .655, z), (0, a, 0)); pp("inox", caixa(.03, .122, .262, .012, 2), (xf(z) + .004, .655, z), (0, a, 0)); pp("branco", caixa(.022, .112, .250, .010, 3), (xf(z) + .012, .655, z), (0, a, 0)); [pp("inox", caixa(.004, .104, .004, 0), (xf(z) + .0245, .655, z + d), (0, a, 0)) for d in np.linspace(-.10, .10, 9)]
        pp("amarelo", caixa(.09, .128, .045, .012, 2), (2.030, .655, l * .700), (0, -l * 38, 0)); pp("amarelo", caixa(.055, .03, .012, .004), (1.78, .60, l * (float(zz(1.78, .6)) + .014)))
        z = l * .545; pp("preto", caixa(.03, .172, .345, .010), (xt(z) + .008, .705, z), (0, l * 6, 0)); [pp(m_, caixa(.022, .145, w_, .008, 2), (xt(z) - .012, .705, z + l * d), (0, l * 6, 0)) for m_, w_, d in (("vermelho", .150, -.080), ("amarelo", .075, .040), ("vermelho", .080, .122))]; pp("branco", caixa(.024, .045, .148, .004), (xt(z) - .0135, .668, z - l * .080), (0, l * 6, 0)); [pp("preto", caixa(.004, .004, .325, 0), (xt(z) - .0245, .705 + d, z), (0, l * 6, 0)) for d in (-.036, 0, .036)]
    if tipo != "seda": pp("preto", fita([(0, 0), (0, 0)], .001)) if False else None; [pp("preto", caixa(.004, .005, 1.30, 0), (xt(0) - .002, .815, 0))]
    # ---- para-choque que da a volta
    def choque(s_, x0):
        ca = suave([(x0 - s_ * .40, -.800), (x0 - s_ * .16, -.800), (x0 + s_ * .035, -.735), (x0 + s_ * .085, -.40), (x0 + s_ * .098, 0), (x0 + s_ * .085, .40), (x0 + s_ * .035, .735), (x0 - s_ * .16, .800), (x0 - s_ * .40, .800)], 4); ca = [tuple(q) for q in (ca if s_ < 0 else ca)]; pf = [(-.05, .355), (.022, .360), (.046, .385), (.050, .43), (.050, .49), (.040, .530), (.014, .548), (-.05, .552)]
        ca = ca[::-1] if s_ > 0 else ca; v = varre(ca, pf); c = np.mean(v[0], 0); f = v[1][len(v[1]) // 2 - 4]; nn = np.cross(v[0][f[1]] - v[0][f[0]], v[0][f[2]] - v[0][f[0]]); ce = v[0][f].mean(0)
        if nn[0] * s_ < 0: ca = ca[::-1]; v = varre(ca, pf)
        c2 = v[0][:, 0].max() if s_ > 0 else v[0][:, 0].min(); pp("borracha", v); pp("inox", varre(ca, [(.049, .444), (.055, .447), (.055, .473), (.049, .476)])); return c2
    xa, xb = choque(1, 2.055), choque(-1, traz); pp("branco", caixa(.008, .115, .37, .004), (xa + .004, .455, 0)); pl = "K%s%s %04d" % ("DEFGH"[s0 % 5], "ABCXZ"[s0 // 3 % 5], 1000 + s0 * 37 % 8999); pp("preto", texto(pl, "bebas", .085, .002, 0), (xa + .010, .455, 0), (0, 90, 0)); pp("branco", caixa(.008, .115, .37, .004), (xb - .004, .455, 0)); pp("preto", texto(pl, "bebas", .085, .002, 0), (xb - .010, .455, 0), (0, -90, 0))
    # ---- roda: pneu com friso, aro de ferro ou calota
    for l in (-1, 1):
        for x in (RF, RT):
            p_, r_ = (x, .295, l * .612), (90 * l, 0, 0); pp("borracha", torno([(.172, .006), (.255, 0), (.283, .012), (.295, .034), (.295, .055), (.288, .058), (.288, .063), (.295, .066), (.295, .098), (.288, .101), (.288, .106), (.295, .109), (.295, .130), (.283, .154), (.262, .167), (.258, .170), (.250, .167), (.205, .168), (.180, .158)], 30, tampa=False), p_, r_)
            if s0 % 3: pp("lata_cinza", torno([(.183, .150), (.180, .163), (.172, .160), (.162, .146), (.146, .138), (.120, .118), (.100, .117), (.082, .134), (.066, .136), (.054, .128), (0, .126)], 28), p_, r_); pp("inox", torno([(.050, .120), (.050, .146), (.040, .156), (0, .160)], 16), p_, r_); C_ = 8
            else: pp("inox", torno([(.183, .150), (.180, .164), (.170, .166), (.150, .158), (.118, .150), (.070, .160), (.040, .168), (0, .170)], 28), p_, r_); C_ = 14
            for k in range(C_): a = 2 * pi * k / C_ + .2; rr_, hh = (.128, .1215) if C_ == 8 else (.135, .1555); pp("preto", torno([(0, 0), (.017 if C_ == 8 else .011, 0), (.017 if C_ == 8 else .011, .004), (0, .004)], 9), (x + rr_ * math.cos(a), .295 + rr_ * math.sin(a), l * (.612 + hh)), r_)
            poco = [(x + (RA + .004) * math.cos(a), YR + (RA + .004) * math.sin(a)) for a in np.linspace(-.23, pi + .23, 16)]; V = np.array([(a, b, l * k) for k in (.79, .50) for a, b in poco]); n = len(poco); pp("preto", dois_lados(V, [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)])); pp("preto", caixa(.70, .44, .02, 0), (x, .44, l * .495))
    pp("preto", caixa(3.7 if tipo != "hatch" else 3.4, .06, 1.44, .01), (0 if tipo != "hatch" else .12, .27, 0)); pp("ferro", cano([(-1.2, .23, .42), (traz + .1, .235, .44), (traz - .06, .23, .44)], .022, 8))
    # ---- por dentro
    pp("preto", caixa(2.5, .03, 1.42, 0), (-.25, .36, 0)); pp("preto", caixa(.34, .17, 1.34, .03, 2), (.80, .855, 0)); pp("preto", caixa(.16, .09, .34, .03, 2), (.70, .945, -.36)); pp("borracha", cano([(.545 + .060 * math.sin(a), .925 + .165 * math.sin(a), -.36 + .175 * math.cos(a)) for a in np.linspace(0, 2 * pi, 22, endpoint=False)], .012, 6, True)); pp("borracha", cano([(.545, .925, -.52), (.555, .925, -.36), (.545, .925, -.20)], .014, 5)); pp("preto", cano([(.555, .925, -.36), (.74, .87, -.36)], .022, 6))
    for z in (-.36, .36): pp(estofo, caixa(.50, .15, .50, .05, 3), (.06, .52, z), (0, 0, 5)); pp(estofo, caixa(.13, .58, .48, .05, 3), (-.235, .80, z), (0, 0, 14)); pp(estofo, caixa(.08, .15, .26, .035, 3), (-.325, 1.155, z), (0, 0, 14))
    xb_ = {"seda": -.80, "hatch": -.82, "perua": -.80}[tipo]; pp(estofo, caixa(.46, .16, 1.24, .05, 3), (xb_, .53, 0), (0, 0, 5)); pp(estofo, caixa(.13, .52, 1.24, .05, 3), (xb_ - .27, .78, 0), (0, 0, 16)); pp("preto", caixa(.42 if tipo != "perua" else .95, .02, 1.26, 0), (xb_ - .50 if tipo != "perua" else xb_ - .72, .925 if tipo != "perua" else .60, 0)); pp("preto", caixa(.02, .045, .20, .008), (.40, 1.285, 0)); pp("inox", cano([(.02, .36, -.02), (.10, .62, -.02)], .008, 5)); pp("preto", esfera(.022, 8, 6), (.105, .635, -.02))
    # ---- miudeza: retrovisor, limpador, antena, bagageiro
    for l in (-1, 1): z = float(zz(.80, .98)); pp("preto", caixa(.055, .105, .165, .022, 3), (.80, 1.005, l * (z + .105)), (0, l * 8, 0)); pp("inox", caixa(.006, .085, .140, .004), (.770, 1.005, l * (z + .105)), (0, l * 8, 0)); pp("preto", cano([(.83, .955, l * (z - .01)), (.81, .985, l * (z + .06))], .016, 6))
    for z in (-.42, .18): pp("preto", cano([(1.005, .968, z), (.965, 1.010, z + .06), (.70, 1.215, z + .40)], .0065, 5)); pp("borracha", caixa(.010, .012, .46, .002), (.745, 1.180, z + .27), (0, 38, -38)) if False else None
    pp("ferro", cano([(1.10, .895, .72), (1.06, 1.25, .76), (1.0, 1.72, .80)], [.006, .003, .002], 5))
    if extra == "bagageiro" or (tipo == "perua" and extra is None):
        for z in (-.52, .52): pp("inox", cano([(.25, 1.475, z), (-1.45, 1.475, z)], .013, 7)); [pp("preto", cano([(x, 1.385, z), (x, 1.475, z)], .012, 6)) for x in (.20, -.60, -1.40)]
        [pp("inox", cano([(x, 1.475, -.52), (x, 1.475, .52)], .010, 6)) for x in np.linspace(.15, -1.35, 6)]
