# ---------------------------------------------------------------- onibus, perua de carga e cabine de caminhao: mesma lataria recortada do carro (veiculo.py)
class _lataria:
    """Q = poe no mundo; zz(x, y) = meia largura do corpo naquela altura. Frente em +x."""
    def __init__(s, Q, zz, g="fixo"): s.Q, s.zz, s.g = Q, zz, ("fixo_v" if g == "fixo" else g)
    def pp(s, mt, M, p=(0, 0, 0), r=(0, 0, 0), e=1.): por(mt, s.Q(aplica(M, p, r, e)), grupo=s.g)
    def dois(s, mt, M): s.pp(mt, M); s.pp(mt, aplica(M, esc=(1, 1, -1)))
    def lado(s, mt, cont, furos, l=0, passo=.22, esp=.03):
        M = grade(placa(cont, esp, furos, ch=.004), passo); V = M[0].copy(); V[:, 2] += s.zz(V[:, 0], V[:, 1]); M = (V, M[1], None); (s.dois(mt, M) if l == 0 else s.pp(mt, M if l > 0 else aplica(M, esc=(1, 1, -1))))
    def fita(s, P, larg, sobe=.018, passo=.12):
        P = np.array(P, float); d = np.linalg.norm(np.diff(P, axis=0), axis=1); c = np.concatenate([[0], np.cumsum(d)]); t = np.linspace(0, c[-1], max(2, int(c[-1] / passo) + 1)); q = np.stack([np.interp(t, c, P[:, i]) for i in (0, 1)], 1); T = np.gradient(q, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1); V = []
        for k in (-1, 1): e = q + N * k * larg / 2; V.append(np.column_stack([e, s.zz(e[:, 0], e[:, 1]) + sobe]))
        n = len(q); return dois_lados(np.vstack(V), [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)])
    def loft(s, P, cs, m_=17, passo=.12, exp=2.4, dentro=0., sobe=0., vao=None, centro=(0, 1.2)):
        """casca que atravessa de um lado ao outro seguindo o perfil P [(x, y)], barriga cs em cada ponto. vao = (v0, v1) so um pedaco da largura"""
        P = np.array(P, float); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); t = np.unique(np.concatenate([c, np.linspace(0, c[-1], max(2, int(c[-1] / passo) + 1))])); q = np.stack([np.interp(t, c, P[:, i]) for i in (0, 1)], 1); T = np.gradient(q, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); N = np.stack([T[:, 1], -T[:, 0]], 1); N *= 1 if ((q - centro) * N).sum() > 0 else -1; v = np.linspace(*(vao or (-1, 1)), m_); k = np.interp(t, c, np.broadcast_to(cs, len(P)))[:, None] * (1 - np.abs(v) ** exp) + sobe
        V = np.stack([q[:, None, 0] + N[:, None, 0] * k, q[:, None, 1] + N[:, None, 1] * k, v[None] * (s.zz(q[:, 0], q[:, 1])[:, None] + .013 - dentro)], -1).reshape(-1, 3); n = len(t); F = [[i * m_ + j, i * m_ + j + 1, (i + 1) * m_ + j + 1, (i + 1) * m_ + j] for i in range(n - 1) for j in range(m_ - 1)]; f = F[len(F) // 2]; nn = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])[:2]; F = F if nn @ N[n // 2] > 0 else [f[::-1] for f in F]; return dois_lados(V, F)
    def ponto(s, P0, P1, c, t, v, exp=2.4, sobe=0.):
        """lugar na casca entre dois pontos do perfil"""
        A, B = np.array(P0, float), np.array(P1, float); T = (B - A) / np.linalg.norm(B - A); N = np.array([T[1], -T[0]]); q = A + (B - A) * t; N = N if N @ (q - [0, 1.2]) > 0 else -N; k = c * (1 - abs(v) ** exp) + sobe; return (q[0] + N[0] * k, q[1] + N[1] * k, v * (float(s.zz(*q)) + .013))
    def borracha(s, j, r=.014, sobe=.016, mt="borracha"): s.dois(mt, cano([(x, y, float(s.zz(x, y)) + sobe) for x, y in j], r, 5, True))
    def arcos(s, mt, cx_, cy, R, r=.02): s.dois(mt, cano([(x, y, float(s.zz(x, y)) + .012) for x, y in [(cx_ + (R + .008) * math.cos(a), cy + (R + .008) * math.sin(a)) for a in np.linspace(-.12, pi + .12, 20)]], r, 6))
    def poco(s, cx_, cy, R, fora, dentro): P = [(cx_ + R * math.cos(a), cy + R * math.sin(a)) for a in np.linspace(-.2, pi + .2, 16)]; n = len(P); [(s.pp("preto", dois_lados(np.array([(a, b, l * k) for k in (fora, dentro) for a, b in P]), [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)])), s.pp("preto", caixa(R * 2.05, R * 1.3, .02, 0), (cx_, cy + R * .3, l * dentro))) for l in (-1, 1)]
    def roda(s, x, z, r, larg, l, furos=8, calota=False, duplo=False):
        """z = face de fora"""
        e = r / .295; k = larg / .17; R_ = (90 * l, 0, 0)
        for d in ((0,) if not duplo else (0, larg * 1.12)):
            p = (x, r, l * (z - larg - d)); t = lambda P: [(a * e, b * k) for a, b in P]
            s.pp("borracha", torno(t([(.172, .006), (.255, 0), (.283, .012), (.295, .034), (.295, .055), (.288, .058), (.288, .063), (.295, .066), (.295, .098), (.288, .101), (.288, .106), (.295, .109), (.295, .130), (.283, .154), (.262, .167), (.258, .170), (.250, .167), (.205, .168), (.180, .158)]), 30, tampa=False), p, R_)
            if d: continue
            if calota: s.pp("inox", torno(t([(.183, .150), (.180, .164), (.170, .166), (.150, .158), (.118, .150), (.070, .160), (.040, .168), (0, .170)]), 28), p, R_)
            else:
                s.pp("branco" if furos > 8 else "lata_cinza", torno(t([(.183, .150), (.180, .163), (.172, .160), (.162, .140), (.146, .118), (.120, .092), (.100, .090), (.082, .110), (.066, .114), (.054, .106), (0, .104)]), 28), p, R_); s.pp("ferro" if furos > 8 else "inox", torno(t([(.052, .100), (.052, .146), (.040, .160), (0, .164)]), 16), p, R_)
                for i in range(furos): a = 2 * pi * i / furos + .2; s.pp("preto", torno([(0, 0), (.021 * e, 0), (.021 * e, .004), (0, .004)], 9), (x + .131 * e * math.cos(a), r + .131 * e * math.sin(a), l * (z - larg + .100 * k)), R_)
                for i in range(6): a = 2 * pi * i / 6; s.pp("inox", torno([(0, 0), (.011 * e, 0), (.009 * e, .012), (0, .013)], 6), (x + .078 * e * math.cos(a), r + .078 * e * math.sin(a), l * (z - larg + .110 * k)), R_)
def _quina(P, r, n=4):
    out = []; P = [np.array(p, float) for p in P]
    for i in range(len(P)):
        a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; u, v = (a - b), (c - b); lu, lv = np.linalg.norm(u), np.linalg.norm(v); k = min(r, lu * .45, lv * .45); A, C = b + u / lu * k, b + v / lv * k; out += [tuple((1 - t) ** 2 * A + 2 * t * (1 - t) * b + t * t * C) for t in np.linspace(0, 1, n)]
    return out
def _arco(c, cy, R, base, n=18): a0 = math.asin(max(-1, min(1, (base - cy) / R))); return [(c + R * math.cos(a), cy + R * math.sin(a)) for a in np.linspace(pi - a0, a0, n)]
def _redondo(L_, x, y, z, r, s_=1, acesa=False, mt=None):
    """farol redondo com aro"""
    R_ = (0, 0, -90 * s_); L_.pp("inox", torno([(r * .82, .0), (r * 1.16, 0), (r * 1.18, .02), (r * 1.02, .035), (r * .9, .02)], 22), (x, y, z), R_); L_.pp(mt or ("luz_lampada" if acesa else "branco"), torno([(0, .008), (r * .95, .008), (r * .85, .022), (r * .5, .034), (0, .038)], 20), (x, y, z), R_)

def onibus(x, z, ry=0, linha="EIXO ANHANGUERA", mat="vagao_c", faixa="vagao_v"):
    """onibus urbano dos anos 80, quadradao, pintura inventada. Frente em -x, como sempre foi. mat de ferrugem vira lata pintada"""
    mat = {"vagao_c": "lata_branca", "vagao_a": "lata_azul", "vagao_v": "lata_v"}.get(mat, mat); faixa = {"vagao_c": "creme", "vagao_a": "lata_azul", "vagao_v": "lata_v"}.get(faixa, faixa); Q = lambda M: aplica(M, (x, 0, z), (0, ry + 180, 0)); H = 2.98
    zz = lambda a, b: 1.225 - np.interp(b, [.3, .5, .95, 1.42, 2.5, 2.62, 2.74, 2.84, 2.92], [.03, .008, 0, .004, .055, .075, .125, .205, .33]); L = _lataria(Q, zz); F, T = 5.28, -5.28; RD, RT, RA, YR = 3.05, -2.55, .53, .50
    por_lado = {}
    jan = lambda a, b: _quina([(a, 1.44), (b, 1.44), (b, 2.40), (a, 2.40)], .09)
    porta_d, porta_t = _quina([(4.98, .42), (4.98, 2.44), (3.98, 2.44), (3.98, .42)], .05), _quina([(-3.55, .42), (-3.55, 2.44), (-4.55, 2.44), (-4.55, .42)], .05); LJ = [jan(2.52 - i * 1.18, 3.60 - i * 1.18) for i in range(5)]
    cont = [(T + .05, .44), *_arco(RT, YR, RA, .36), *_arco(RD, YR, RA, .36), (F - .05, .44), (F, .75), (F - .02, 1.40), (F - .20, 2.55), (F - .30, 2.80), (F - .42, 2.90), (T + .30, 2.90), (T + .16, 2.80), (T + .06, 2.55), (T, 1.40), (T, .75)]
    esq = LJ + [jan(-3.42, -2.30), jan(-4.72, -3.52), jan(3.72, 4.86)]; dir_ = LJ + [jan(-3.40, -2.30), porta_d, porta_t]
    L.lado(mat, cont, dir_, 1); L.lado(mat, cont, esq, -1)
    M1 = lambda l, M: M if l > 0 else aplica(M, esc=(1, 1, -1))
    for y, w_, m_, xi, xf_ in ((1.14, .30, faixa, T + .03, F - .02), (.93, .045, faixa, T + .02, F - .01), (2.60, .05, faixa, T + .11, F - .24)):
        for l in (-1, 1): cortes = ([(-4.60, -3.50), (3.93, 5.03)] if l > 0 else []); a = T + .02; [L.pp(m_, M1(l, L.fita([(p, y), (q, y)], w_, .0175))) for p, q in ([(xi, cortes[0][0]), (cortes[0][1], cortes[1][0]), (cortes[1][1], xf_)] if cortes else [(xi, xf_)]) if q - p > .1]
    for l in (-1, 1):
        cortes = [(-4.60, -3.50), (3.93, 5.03)] if l > 0 else []; tr = [(T + .05, -4.60), (-3.50, RT - RA - .05), (RT + RA + .05, RD - RA - .05), (RD + RA + .05, 3.93)] if l > 0 else [(T + .05, RT - RA - .05), (RT + RA + .05, RD - RA - .05), (RD + RA + .05, F - .05)]
        for a, b in tr: L.pp("inox", M1(l, L.fita([(a, .74), (b, .74)], .035, .024))); [L.pp("preto", M1(l, L.fita([(u, .42), (u, .92)], .006, .0165))) for u in np.arange(a + .55, b - .2, 1.1)]; L.pp("preto", M1(l, L.fita([(a, .915), (b, .915)], .006, .0165)))
        for j in (dir_[:6] if l > 0 else esq):
            c = [(a, b, float(zz(a, b)) + .014) for a, b in j]; L.pp("inox", M1(l, cano(c, .019, 6, True))); a0, a1 = min(p[0] for p in j), max(p[0] for p in j); am = (a0 + a1) / 2; q = lambda a, b, d=-.012: (a, b, float(zz(a, b)) + d)
            L.pp("inox", M1(l, cano([q(am, 1.45), q(am, 2.02), q(am, 2.39)], .013, 5))); L.pp("inox", M1(l, cano([q(a0 + .01, 2.12), q(a1 - .01, 2.12)], .011, 5)))
            for u0, u1, d in ((a0, am + .02, -.006), (am - .02, a1, -.020)): V = np.array([q(u0, 1.44, d), q(u1, 1.44, d), q(u1, 2.4, d), q(u0, 2.4, d)]); L.pp("vidro_carro", M1(l, (V, [[0, 1, 2, 3]], None)))
        for c in (RD, RT): L.pp(mat, M1(l, cano([(a, b, float(zz(a, b)) + .014) for a, b in [(c + (RA + .008) * math.cos(t), YR + (RA + .008) * math.sin(t)) for t in np.linspace(-.15, pi + .15, 22)]], .022, 6)))
        L.roda(RD, 1.19, .49, .24, l, 10); L.roda(RT, 1.19, .49, .24, l, 10, duplo=True)
    for c in (RD, RT): L.poco(c, YR, RA + .006, 1.18, .62)
    for j, (a, b) in ((porta_d, (3.98, 4.98)), (porta_t, (-4.55, -3.55))):      # porta de fole, quatro folhas com vidro
        L.pp("preto", cano([(u, v, float(zz(u, v)) + .012) for u, v in j], .02, 6, True)); n = 4; w = (b - a - .06) / n
        for i in range(n):
            u = a + .03 + w * (i + .5); gi = 9 * (1 if i % 2 else -1); f = placa(arred(-w / 2 + .004, .46, w / 2 - .004, 2.41, .02, 2), .028, [arred(-w / 2 + .038, 1.30, w / 2 - .038, 2.30, .03, 3), arred(-w / 2 + .038, .62, w / 2 - .038, 1.18, .03, 3)], ch=.004); L.pp("lata_cinza", f, (u, 0, 1.185), (0, gi, 0)); L.pp("vidro_carro", quadro(w - .07, 1.02), (u, 1.80, 1.185), (0, gi, 0)); L.pp("vidro_carro", quadro(w - .07, .58), (u, .90, 1.185), (0, gi, 0))
        [L.pp("preto", caixa(b - a, .04, .34, .006), ((a + b) / 2, .40 + k * .24, 1.02 - k * .30)) for k in range(3)]
    # frente: para-brisa em duas folhas, letreiro, farol duplo, grade; tras com vigia e lanternas
    PF = [(F - .02, .42), (F, .75), (F - .02, 1.40), (F - .165, 2.36), (F - .20, 2.55), (F - .30, 2.80), (F - .42, 2.90)]; CF = [.055, .060, .060, .055, .055, .050, .045]; PT = [(T + .30, 2.90), (T + .16, 2.80), (T + .06, 2.55), (T, 1.40), (T, .75), (T + .02, .42)]
    L.loft([(F - .42, 2.90), (T + .30, 2.90)], .075, 17); [0 for _ in ()]; L.pp(mat, L.loft([(F - .42, 2.90), (T + .30, 2.90)], .075, 17, .8)); L.pp(mat, L.loft(PF[:3], CF[:3])); L.pp(mat, L.loft(PF[3:], CF[3:])); L.pp(mat, L.loft(PT, [.045, .045, .04, .04, .045, .045]))
    A, B = PF[2], PF[3]
    for v0, v1 in ((-.97, -.03), (.03, .97)):
        L.pp("vidro_carro", L.loft([A, B], [.060, .055], 9, .3, vao=(v0, v1), dentro=.02, sobe=-.012)); bo = [L.ponto(A, B, .058, .03, v) for v in np.linspace(v0, v1, 9)] + [L.ponto(A, B, .058, t, v1) for t in (.3, .6)] + [L.ponto(A, B, .058, .97, v) for v in np.linspace(v1, v0, 9)] + [L.ponto(A, B, .058, t, v0) for t in (.6, .3)]; L.pp("borracha", cano(bo, .024, 6, True))
    for v in (-.985, 0, .985): L.pp(mat, cano([L.ponto(A, B, .058, t, v) for t in (-.02, .5, 1.02)], .034 if v else .020, 7))
    for v in (-.62, .28): a = L.ponto(A, B, .06, .0, v, sobe=.03); b = L.ponto(A, B, .06, .62, v + .12, sobe=.02); L.pp("preto", cano([a, b], .009, 5)); L.pp("borracha", cano([L.ponto(A, B, .06, .20, v + .02, sobe=.012), L.ponto(A, B, .06, .92, v + .19, sobe=.012)], .011, 4))
    le = PF[4]; L.pp("preto", caixa(.05, .25, 1.72, .02, 2), (F - .155, 2.60, 0), (0, 0, 12)); L.pp("luz_letra", aplica(texto(linha, "bebas", .19, .003, 0), r=(0, 90, 0)), (F - .118, 2.60, 0), (0, 0, 12))
    for l in (-1, 1):
        L.pp("lata_cinza", caixa(.03, .20, .50, .05, 3), (F + .038, .86, l * .82), (0, -l * 4, 0)); [_redondo(L, F + .052, .86, l * u, .078) for u in (.70, .93)]; L.pp("amarelo", caixa(.03, .07, .16, .012, 2), (F + .022, 1.06, l * .98), (0, -l * 8, 0)); L.pp("amarelo", caixa(.03, .05, .14, .012, 2), (F - .235, 2.78, l * .92)); L.pp("vermelho", caixa(.03, .05, .14, .012, 2), (T + .13, 2.78, l * .92))
        z_ = l * 1.40; L.pp("preto", cano([(F - .10, 2.30, l * 1.15), (F + .16, 2.34, l * 1.30), (F + .18, 2.20, z_), (F + .18, 1.72, z_)], .013, 6)); L.pp("preto", caixa(.05, .40, .20, .03, 3), (F + .18, 1.93, z_)); L.pp("inox", caixa(.006, .36, .17, .01), (F + .152, 1.93, z_))
        L.pp("preto", caixa(.03, .46, .17, .02, 2), (T - .030, .98, l * .98)); [_redondo(L, T - .040, .84 + k * .145, l * .98, .058, -1, mt=m_) for k, m_ in enumerate(("vermelho", "amarelo", "vermelho"))]
    L.pp("preto", caixa(.02, .22, .72, .02, 2), (F + .055, .86, 0)); [L.pp("inox", caixa(.016, .012, .70, .002), (F + .070, .78 + k * .04, 0)) for k in range(5)]
    for s_, a in ((1, F), (-1, T)):
        ca = suave([(a - s_ * .45, -1.235), (a - s_ * .12, -1.235), (a + s_ * .09, -1.12), (a + s_ * .15, -.5), (a + s_ * .16, 0), (a + s_ * .15, .5), (a + s_ * .09, 1.12), (a - s_ * .12, 1.235), (a - s_ * .45, 1.235)], 4); ca = [tuple(q) for q in ca][::-1 if s_ > 0 else 1]; pf = [(-.04, .36), (.02, .36), (.045, .39), (.045, .55), (.02, .58), (-.04, .58)]; v = varre(ca, pf); f = v[1][len(v[1]) // 2 - 3]; nn = np.cross(v[0][f[1]] - v[0][f[0]], v[0][f[2]] - v[0][f[0]]); v = varre(ca[::-1], pf) if nn[0] * s_ < 0 else v; L.pp("lata_cinza", v); L.pp("branco", caixa(.01, .13, .42, .003), (a + s_ * .212, .47, 0)); L.pp("preto", texto("KE 0%d38" % (int(abs(x)) % 9 + 1), "bebas", .1, .002, 0), (a + s_ * .220, .47, 0), (0, 90 * s_, 0))
    vig = arred(-.62, 1.62, .62, 2.30, .10, 4); L.pp("preto", placa(vig, .02, ch=.004), (T - .040, 0, 0), (0, -90, 2)); L.pp("borracha", cano([(T - .052 + .0008, b, a) for a, b in vig], .02, 6, True)); [L.pp("preto", caixa(.012, .016, .80, .002), (T - .048, .70 + k * .05, 0)) for k in range(7)]; L.pp("inox", caixa(.02, .02, .3, .004), (T - .055, 1.10, 0)); L.pp("preto", texto("%d" % (1100 + int(abs(z * 7)) % 800), "bebas", .2, .002, 0), (T - .046, 1.40, .0), (0, -90, 0)) if False else None
    [L.pp(mat, caixa(.72, .13, .72, .05, 3), (u, H + .02, 0)) for u in (1.8, -2.2)]; L.pp("ferro", caixa(9.8, .10, 2.0, 0), (0, .38, 0))
    # por dentro: piso, teto claro, banco de fibra dos dois lados, balaustre, motorista, catraca
    L.pp("borracha", caixa(10.2, .03, 2.30, 0), (0, .88, 0)); L.pp("branco", dois_lados(np.array([(5.0, 2.80, -1.0), (5.0, 2.80, 1.0), (-5.0, 2.80, 1.0), (-5.0, 2.80, -1.0)]), [[0, 1, 2, 3]]))
    def banco(u, w, vira=1): L.pp("lata_azul", caixa(.42, .05, .42, .02, 2), (u, 1.32, w)); L.pp("lata_azul", caixa(.05, .52, .42, .02, 2), (u - .20 * vira, 1.58, w), (0, 0, 8 * vira)); L.pp("inox", cano([(u - .24 * vira, 1.62, w - .20), (u - .26 * vira, 1.92, w - .18), (u - .26 * vira, 1.92, w + .18), (u - .24 * vira, 1.62, w + .20)], .013, 5)); L.pp("ferro", cano([(u, .90, w), (u, 1.30, w)], .02, 5))
    for i in range(10):
        u = 2.9 - i * .74
        for w in (-.92, -.48): banco(u, w)
        if -3.4 < u: [banco(u, w) for w in (.92, .48)]
    for l in (-1, 1): L.pp("amarelo", cano([(4.0, 2.62, l * .28), (-4.8, 2.62, l * .28)], .015, 6)); [L.pp("amarelo", cano([(u, .9, l * .28), (u, 2.62, l * .28)], .015, 6)) for u in (3.4, 1.2, -1.0, -3.3)]
    banco(4.05, -.72); L.pp("borracha", cano([(4.62 + .08 * math.sin(a), 1.72 + .10 * math.sin(a), -.72 + .23 * math.cos(a)) for a in np.linspace(0, 2 * pi, 20, endpoint=False)], .014, 5, True)); L.pp("preto", caixa(.35, .42, 2.0, .05, 2), (4.92, 1.22, 0)); L.pp("inox", cano([(3.3, .9, .02), (3.3, 1.85, .02)], .03, 7)); [L.pp("inox", cano([(3.3, 1.75, .02), (3.3 + .32 * math.cos(a), 1.55, .02 + .32 * math.sin(a))], .014, 5)) for a in (0, 2.09, 4.19)]
    c = np.array((x, 0, z)); sol((x, 1.5, z), (10.6, 3, 2.45), ry)

def kombi(g):
    """perua de carga dos anos 70, inventada. Frente em -x"""
    Q = lambda M: aplica(M, r=(0, 180, 0)); zz = lambda a, b: .855 - np.interp(b, [.3, .45, .9, 1.08, 1.10, 1.78, 1.86, 1.93, 1.98], [.035, .008, 0, 0, .016, .075, .100, .150, .225]) - np.interp(a, [1.55, 2.0, 2.15], [0, .025, .075]); L = _lataria(Q, zz, g); RD, RT, RA, YR = 1.32, -1.30, .375, .345
    cont = [(-2.08, .42), *_arco(RT, YR, RA, .34), *_arco(RD, YR, RA, .34), (2.06, .42), (2.13, .62), (2.13, 1.06), (2.08, 1.14), (1.80, 1.80), (1.66, 1.95), (1.50, 1.98), (-1.82, 1.98), (-1.98, 1.94), (-2.07, 1.80), (-2.14, 1.10), (-2.13, .62)]
    J = [_quina([(1.90, 1.17), (1.60, 1.74), (1.02, 1.74), (1.02, 1.17)], .07)] + [_quina([(a, 1.17), (a, 1.74), (b, 1.74), (b, 1.17)], .08) for a, b in ((.90, .10), (.00, -.80), (-.90, -1.74))]
    L.lado("lata_azul", [(-2.08, .42), *_arco(RT, YR, RA, .34), *_arco(RD, YR, RA, .34), (2.06, .42), (2.13, .62), (2.13, 1.085), (-2.137, 1.085), (-2.13, .62)], [], 0, .16); L.lado("lata_branca", [(2.12, 1.085), (2.08, 1.14), (1.80, 1.80), (1.66, 1.95), (1.50, 1.98), (-1.82, 1.98), (-1.98, 1.94), (-2.07, 1.80), (-2.138, 1.085)], J, 0, .16)
    L.dois("inox", L.fita([(-2.10, 1.085), (2.08, 1.085)], .022, .021)); [L.dois("preto", L.fita(P, .007, .0185)) for P in ([(.96, .40), (.96, 1.80)], [(1.78, .74), (1.93, 1.10)], [(.05, .36), (.05, 1.80)], [(-.85, .36), (-.85, 1.80)])]
    for j in J: L.borracha(j, .016); a, b = min(p[0] for p in j), max(p[0] for p in j); V = [(p[0], p[1], float(zz(*p)) - .004) for p in j]; L.dois("vidro_carro", (np.array(V), [list(range(len(V)))], None))
    for l in (-1, 1): L.pp("branco", texto("RECOLHIMENTO MUNICIPAL", "bebas", .17, .003, 0), (-.02, .93, l * .884), (0, 0 if l > 0 else 180, 0)); L.pp("inox", caixa(.15, .024, .03, .008, 2), (1.10, .985, l * .885)); L.pp("inox", caixa(.15, .024, .03, .008, 2), (-.02, .945, l * .885)) if False else None
    for c in (RD, RT): L.arcos("lata_azul", c, YR, RA, .016); L.poco(c, YR, RA + .004, .83, .50); [L.roda(c, .835, .325, .165, l, 8) for l in (-1, 1)]
    PF = [(2.06, .42), (2.13, .62), (2.13, 1.06), (2.08, 1.14), (1.80, 1.80), (1.66, 1.95), (1.50, 1.98)]; PT = [(-1.82, 1.98), (-1.98, 1.94), (-2.07, 1.80), (-2.14, 1.10), (-2.13, .62), (-2.08, .42)]
    L.pp("lata_azul", L.loft(PF[:3], [.10, .11, .11], exp=2.2)); L.pp("lata_branca", L.loft(PF[2:4], [.11, .10], exp=2.2)); L.pp("lata_branca", L.loft(PF[4:], [.07, .06, .055], exp=2.2)); L.pp("lata_branca", L.loft([PF[-1], PT[0]], .055, 17, .5, exp=2.2)); L.pp("lata_branca", L.loft(PT[:4], [.055, .06, .06, .07], exp=2.2)); L.pp("lata_azul", L.loft(PT[3:], [.07, .07, .06], exp=2.2)); A, B = PF[3], PF[4]
    for v0, v1 in ((-.95, -.035), (.035, .95)): L.pp("vidro_carro", L.loft([A, B], [.10, .07], 9, .3, vao=(v0, v1), sobe=-.010, exp=2.2)); f = lambda t, v: L.ponto(A, B, .10 - .03 * t, t, v, 2.2); L.pp("borracha", cano([f(.04, v) for v in np.linspace(v0, v1, 9)] + [f(t, v1) for t in (.3, .65)] + [f(.95, v) for v in np.linspace(v1, v0, 9)] + [f(t, v0) for t in (.65, .3)], .018, 6, True)); L.pp("preto", cano([L.ponto(A, B, .10, 0, v0 + .30, 2.2, .02), L.ponto(A, B, .085, .62, v0 + .62, 2.2, .012)], .008, 5))
    L.pp("lata_branca", cano([L.ponto(A, B, .112, -.05, v, 2.2) for v in np.linspace(-1.0, 1.0, 17)], .042, 8)); L.pp("lata_branca", cano([L.ponto(A, B, .066, 1.02, v, 2.2) for v in np.linspace(-.99, .99, 17)], .024, 7))
    for v in (-.99, 0, .99): L.pp("lata_branca", cano([L.ponto(A, B, .10 - .03 * t, t, v, 2.2) for t in (-.02, .5, 1.02)], .026 if v else .016, 7))
    fx = lambda w: 2.13 + .11 * (1 - (abs(w) / .8) ** 2.2)
    for l in (-1, 1): _redondo(L, fx(.56) - .012, .80, l * .56, .095, 1, True); L.pp("amarelo", caixa(.03, .055, .11, .014, 2), (fx(.62) - .012, 1.0, l * .62), (0, -l * 14, 0)); L.pp("vermelho", caixa(.03, .20, .095, .02, 2), (-2.155, .84, l * .66)); L.pp("luz_vermelha", caixa(.012, .06, .06, .01), (-2.172, .88, l * .66)); L.pp("preto", cano([(1.95, 1.18, l * .80), (2.02, 1.30, l * .98), (2.02, 1.52, l * .98)], .009, 5)); L.pp("preto", caixa(.03, .22, .13, .025, 3), (2.02, 1.42, l * .98)); L.pp("inox", caixa(.005, .19, .11, .01), (2.003, 1.42, l * .98))
    vg = arred(-.55, 1.25, .55, 1.70, .10, 4); L.pp("preto", placa(vg, .02, ch=.004), (-2.180, 0, 0), (0, -90, 5)); L.pp("preto", placa(arred(-.66, .55, .66, 1.80, .06, 3), .004, [arred(-.654, .556, .654, 1.794, .056, 3)], ch=0), (-2.196, 0, 0), (0, -90, 2)) if False else None; L.pp("inox", caixa(.03, .03, .20, .01), (-2.215, 1.02, 0)); [L.pp("preto", caixa(.012, .012, .62, .002), (fx(0) - .002, .66 + k * .035, 0)) for k in range(5)]
    for s_, a in ((1, 2.16), (-1, -2.14)):
        ca = suave([(a - s_ * .34, -.885), (a - s_ * .10, -.885), (a + s_ * .055, -.76), (a + s_ * .12, -.35), (a + s_ * .125, 0), (a + s_ * .12, .35), (a + s_ * .055, .76), (a - s_ * .10, .885), (a - s_ * .34, .885)], 4); ca = [tuple(q) for q in ca][::-1 if s_ > 0 else 1]; pf = [(-.03, .37), (.015, .37), (.035, .395), (.035, .49), (.015, .52), (-.03, .52)]; v = varre(ca, pf); f = v[1][len(v[1]) // 2 - 3]; nn = np.cross(v[0][f[1]] - v[0][f[0]], v[0][f[2]] - v[0][f[0]]); L.pp("lata_branca", varre(ca[::-1], pf) if nn[0] * s_ < 0 else v); L.pp("branco", caixa(.008, .12, .38, .003), (a + s_ * .166, .445, 0)); L.pp("preto", texto("OF 0177", "bebas", .09, .002, 0), (a + s_ * .172, .445, 0), (0, 90 * s_, 0))
    L.pp("preto", caixa(3.9, .04, 1.5, 0), (0, .46, 0)); L.pp("preto", caixa(.25, .30, 1.5, .04, 2), (1.92, 1.0, 0)); L.pp("borracha", cano([(1.62 + .07 * math.sin(a), 1.18 + .09 * math.sin(a), -.42 + .20 * math.cos(a)) for a in np.linspace(0, 2 * pi, 20, endpoint=False)], .012, 5, True))
    for w in (-.42, .42): L.pp("couro", caixa(.46, .14, .62, .05, 3), (1.18, .80, w)); L.pp("couro", caixa(.12, .56, .62, .05, 3), (.93, 1.10, w), (0, 0, 8))
    [L.pp("couro", caixa(2.6, .10, .34, .04, 2), (-.70, .80, l * .60)) for l in (-1, 1)]; [L.pp("ferro", cano([(.80, y, -.70), (.80, y, .70)], .012, 5)) for y in np.arange(.6, 1.85, .14)]; [L.pp("ferro", cano([(.80, .48, w), (.80, 1.88, w)], .008, 4)) for w in np.linspace(-.65, .65, 9)]
    L.pp("vermelho", caixa(.34, .10, .34, .04, 2), (.9, 2.07, 0)); L.pp("luz_vermelha", torno([(0, 0), (.095, 0), (.095, .10), (.07, .14), (0, .15)], 16), (.9, 2.12, 0)); [L.pp("lata_cinza", cano([(1.2, 2.13, w), (-1.7, 2.13, w)], .016, 6)) for w in (-.56, .56)]; [L.pp("lata_cinza", cano([(u, 2.02, -.56), (u, 2.13, -.56), (u, 2.13, .56), (u, 2.02, .56)], .012, 6)) for u in (1.0, .1, -.8, -1.6)]

def cabine(L, cor, farol=False):
    """cabine de caminhao medio, x de .35 a 2.15"""
    zz = L.zz; RA = .56; cont = [(.38, .60), (.70, .60), *_arco(1.25, .50, RA, .60)[::1], (2.02, .60), (2.14, .74), (2.14, 1.48), (2.10, 1.60), (1.72, 2.52), (1.60, 2.66), (1.46, 2.72), (.44, 2.72), (.36, 2.62), (.36, .70)]
    cont = [(.40, .60), *[(a, b) for a, b in _arco(1.25, .50, RA, .60)], (2.02, .60), (2.14, .74), (2.14, 1.48), (2.10, 1.60), (1.72, 2.52), (1.60, 2.66), (1.46, 2.72), (.44, 2.72), (.36, 2.62), (.36, .70)]
    J = [_quina([(1.93, 1.62), (1.58, 2.44), (.66, 2.44), (.66, 1.62)], .07)]; L.lado(cor, cont, J, 0, .2); L.borracha(J[0], .018); q = lambda a, b, d=-.004: (a, b, float(zz(a, b)) + d); L.dois("vidro_carro", (np.array([q(*p) for p in J[0]]), [list(range(len(J[0])))], None)); L.dois("preto", cano([q(1.50, 1.62, .004), q(1.50, 2.44, .004)], .011, 5))
    [L.dois("preto", L.fita(P, .008, .0185)) for P in ([(.56, .66), (.56, 2.60), (1.62, 2.60)], [(.56, 1.10), (.76, .92)], [(1.86, .90), (1.98, 1.20), (2.00, 1.55)])]; L.dois("inox", L.fita([(.40, 1.50), (2.10, 1.50)], .03, .022)); L.arcos("borracha", 1.25, .50, RA, .024); L.poco(1.25, .50, RA + .004, 1.07, .55)
    PF = [(2.02, .60), (2.14, .74), (2.14, 1.48), (2.10, 1.60), (1.72, 2.52), (1.60, 2.66), (1.46, 2.72)]; L.pp(cor, L.loft(PF[:4], [.05, .06, .06, .06])); L.pp(cor, L.loft(PF[4:], [.055, .05, .05])); L.pp(cor, L.loft([PF[-1], (.44, 2.72)], .05, 17, .4)); L.pp(cor, grade(placa([(-1.06, .62), (1.06, .62), (1.04, 2.70), (-1.04, 2.70)], .03, [arred(-.55, 1.75, .55, 2.35, .08, 3)], ch=.004), .5), (.36, 0, 0), (0, -90, 0)); L.pp("vidro_carro", quadro(1.1, .6), (.355, 2.05, 0), (0, -90, 0)); A, B = PF[3], PF[4]
    L.pp("vidro_carro", L.loft([A, B], [.06, .055], 13, .3, vao=(-.95, .95), sobe=-.010)); f = lambda t, v, s_=0.: L.ponto(A, B, .058, t, v, 2.4, s_); L.pp("borracha", cano([f(.03, v) for v in np.linspace(-.95, .95, 15)] + [f(t, .95) for t in (.3, .65)] + [f(.97, v) for v in np.linspace(.95, -.95, 15)] + [f(t, -.95) for t in (.65, .3)], .022, 6, True)); [L.pp(cor, cano([f(t, v) for t in (-.02, .5, 1.02)], .032, 7)) for v in (-.99, .99)]; [L.pp("preto", cano([f(0, v, .025), f(.60, v + .34, .014)], .010, 5)) for v in (-.62, .10)]
    L.pp("preto", caixa(.03, .40, 1.18, .02, 2), (2.190, 1.16, 0)); [L.pp("lata_cinza", caixa(.022, .022, 1.14, .004), (2.212, 1.00 + k * .065, 0)) for k in range(6)]; [L.pp("lata_cinza", caixa(.018, .38, .018, .003), (2.206, 1.16, w)) for w in (-.38, 0, .38)]
    for l in (-1, 1):
        _redondo(L, 2.165, 1.13, l * .80, .105, 1, farol); L.pp("amarelo", caixa(.03, .07, .15, .014, 2), (2.150, 1.36, l * .86), (0, -l * 8, 0)); L.pp("inox", caixa(.16, .03, .03, .008, 2), (.76, 1.40, l * (float(zz(.76, 1.4)) + .03))); L.pp("ferro", caixa(.44, .03, .20, .008), (.62, .52, l * .98)); L.pp("ferro", caixa(.34, .02, .16, .006), (.62, .78, l * .99)) if False else None
        w = l * 1.40; L.pp("ferro", cano([(1.92, 1.66, l * 1.04), (2.06, 1.72, l * 1.30), (2.08, 1.80, w), (2.06, 2.36, w), (1.80, 2.52, l * 1.03)], .013, 6)); L.pp("preto", caixa(.05, .40, .21, .03, 3), (2.07, 2.08, w)); L.pp("inox", caixa(.006, .36, .18, .01), (2.042, 2.08, w)); L.pp("amarelo", caixa(.05, .04, .10, .012, 2), (1.55, 2.755, l * .80))
    L.pp("ferro", caixa(1.7, .04, 2.0, 0), (1.25, .64, 0)); L.pp("preto", caixa(.30, .34, 1.9, .05, 2), (1.92, 1.40, 0)); L.pp("borracha", cano([(1.60 + .10 * math.sin(a), 1.62 + .10 * math.sin(a), -.50 + .23 * math.cos(a)) for a in np.linspace(0, 2 * pi, 20, endpoint=False)], .014, 5, True)); L.pp("couro", caixa(.50, .16, 1.8, .05, 3), (.90, 1.16, 0)); L.pp("couro", caixa(.14, .62, 1.8, .05, 3), (.60, 1.48, 0), (0, 0, 8))
    ca = [(1.72, -1.13), (2.12, -1.13), (2.30, -.98), (2.34, 0), (2.30, .98), (2.12, 1.13), (1.72, 1.13)][::-1]; pf = [(-.04, .46), (.03, .46), (.055, .49), (.055, .72), (.03, .75), (-.04, .75)]; v = varre(ca, pf); f_ = v[1][len(v[1]) // 2 - 3]; nn = np.cross(v[0][f_[1]] - v[0][f_[0]], v[0][f_[2]] - v[0][f_[0]]); L.pp("lata_cinza", varre(ca[::-1], pf) if nn[0] < 0 else v); [_redondo(L, 2.385, .61, l * .70, .075, 1, False, "amarelo") for l in (-1, 1)]; L.pp("branco", caixa(.01, .13, .42, .003), (2.400, .60, 0)); L.pp("preto", texto("KBO 7731", "bebas", .1, .002, 0), (2.408, .60, 0), (0, 90, 0))
