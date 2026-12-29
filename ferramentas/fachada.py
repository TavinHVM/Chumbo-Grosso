# ================================================================ predio de comercio do centro: loja embaixo, marquise, tres jeitos de fachada, telhado com o que telhado tem
_empresta("cidade", ("antena", "caixa_agua"))
LOJAS = ("Tecidos Abdala", "Pé de Ouro Calçados", "Ótica Cristal", "Relojoeiro", "Aviamentos", "Fotocópia", "Casa do Fumo", "Lotérica Trevo", "Foto 3x4 na hora", "Chaveiro 24 horas", "Pamonha Quente", "Rei do Queijo", "Armarinho Dona Zica", "Botões e Zíperes", "Selaria Goiás", "Mundo dos Colchões", "Pastelaria Oriente")
VITRINES = (("ELETRÔNICA MARAJOARA", "8fb4e8"), ("Barbearia do Neco", "ffe6b8"), ("MÓVEIS USADOS", "ffac58"), ("DROGARIA SANTA LUZIA", "dcf0e6"), ("CINE", "ffb870"), ("Discos e Fitas", "ff8a50"))
def placa_loja(por_, u, y, k, w, t, r, acesa=False, h=.62):
    """caixa de acrilico com moldura de lata; a acesa tem tubo atras. t = nome"""
    fina = t.upper() != t; fundo, letra = (("creme", "vermelho"), ("branco", "azul"), ("amarelo", "preto"), ("verde", "branco"), ("vermelho", "branco"), ("branco", "vermelho"), ("azul", "branco"))[r.integers(7)]
    por_("lata_cinza", caixa(w, h, .2, .02, 2), u, y, k); por_("luz_placa" if acesa else fundo, quadro(w - .07, h - .07), u, y, k + .102); tam = min(h * .72, (w - .3) / max(len(t), 6) * (2.35 if fina else 2.15)); por_(("vermelho", "azul", "preto")[r.integers(3)] if acesa else letra, texto(t, "yellowtail" if fina and r.random() < .7 else "bebas", tam, .006, 0), u, y - .01, k + .106)
    for a in (-1, 1): por_("ferro", caixa(.03, .5, .03, 0), u + a * w * .36, y + h / 2 + .18, k - .05)
def ar_cond(por_, u, y, k, r):
    por_("lata_branca", caixa(.62, .42, .46, .025, 2), u, y, k + .1); [por_("lata_cinza", caixa(.54, .012, .02, 0), u, y - .13 + j * .05, k + .335) for j in range(6)]; [por_("ferro", caixa(.03, .03, .5, 0), u + a * .22, y - .235, k + .08) for a in (-1, 1)]
def fachadao(a, b, andares, mat, seed, terreo=3.6, alto=3.2, prof=9, lojas=True, letreiro=None, acesas=.2, fecha=True, col=True, estilo=None, vit=None, marquise=True, cine=None):
    """predio de comercio. a, b no sentido em que a rua fica a direita de quem anda. vit = {numero da loja: vitrine acesa}. estilo 0 deco, 1 brise dos anos 60, 2 sobrado de sacada"""
    r = np.random.default_rng(seed); a, b = np.array(a, float), np.array(b, float); L = math.dist(a, b); d = (b - a) / L; n = np.array([-d[1], d[0]]); ry = math.degrees(math.atan2(-d[1], d[0])); H = terreo + andares * alto + .9; estilo = seed % 3 if estilo is None else estilo; vit = vit or {}
    P = lambda u, y, k=0.: (a[0] + d[0] * u + n[0] * k, y, a[1] + d[1] * u + n[1] * k); vs = []; nl = max(1, int(L / 4.2)); w = L / nl
    def por_(m_, M, u, y, k, g=(0, 0)): por(m_, M, P(u, y, k), (g[0], ry + g[1], 0))
    if lojas:
        for i in range(nl): vs.append((i * w + .5, i * w + w - .5, 0, terreo - .9))
    nj = max(1, int(L / 2.4)); wj = L / nj; f0, f1 = ((.22, .78), (.06, .94), (.24, .76))[estilo]
    for k in range(andares):
        for i in range(nj): vs.append((i * wj + wj * f0, i * wj + wj * f1, terreo + k * alto + (.8 if estilo != 2 or (i + k) % 3 else .12), terreo + k * alto + 2.4))
    global PASSO; p0 = PASSO; PASSO = p0 * 2.2
    muro(a, b, 0, terreo, .36, [v for v in vs if v[2] == 0], [(.8, "granilite"), (None, mat)], (), reveste="creme", colide=False)
    for k in range(andares): y0_ = terreo + k * alto; y1_ = y0_ + alto + (.9 if k == andares - 1 else 0); muro(a, b, y0_, y1_, .36, [v for v in vs if v[2] and y0_ <= v[2] < y1_], [(y0_ + .78, "pastilha" if estilo == 1 else mat), (None, mat)], (), reveste="creme", colide=False)
    PASSO = p0
    # cornija, marquise com lampada embaixo e cano que desce
    por_("creme", caixa(L + .3, .34, .5, .04), L / 2, H - .1, .1); por_("creme", caixa(L + .1, .10, .22, .02), L / 2, H - .42, .08)
    if lojas and marquise:
        por_("concreto", caixa(L, .14, 1.35, .02), L / 2, terreo - .12, .67); por_("granilite", caixa(L + .02, .26, .06, .01), L / 2, terreo - .08, 1.36); sol(P(L / 2, terreo - .12, .67), (L, .2, 1.35), ry)
        for i in range(nl):
            c = (i + .5) * w; on = i in vit or r.random() < .16; por_("lata_branca", torno([(0, 0), (.13, 0), (.15, .03), (.15, .05)], 16), c, terreo - .24, .75); por_("luz_globo" if on else "branco", esfera(.10, 12, 8), c, terreo - .27, .75)
            if on and i not in vit and not cine: lamp(P(c, terreo - .5, .8), "ffcf96", 1.5, 7, w=30.)
    else: por_("creme", caixa(L + .1, .16, .3, .03), L / 2, terreo - .2, .2)
    for u in (.16, L - .16): p = [P(u, H - .5, .12), P(u, .45, .12), P(u, .15, .3)]; por("lata_cinza", cano(p, .05, 7)); [por_("ferro", caixa(.16, .035, .14, 0), u, y, .08) for y in np.arange(1.2, H - 1, 2.6)]
    if cine:   # marquise de cinema: letreiro de letra solta, lampada correndo na borda, cartaz na moldura
        c0 = cine[0] * w; cw = 2 * w; cc = c0 + cw / 2; yb, yt = terreo - .3, terreo + .95; por_("lata_v", caixa(cw - .3, yt - yb, 2.0, .05, 3), cc, (yb + yt) / 2, 1.05); por_("luz_placa", quadro(cw - .8, yt - yb - .34), cc, (yb + yt) / 2, 2.06); sol(P(cc, (yb + yt) / 2, 1.05), (cw - .3, yt - yb, 2.0), ry)
        for j, t_ in enumerate(cine[1]): por_("preto" if j else "vermelho", texto(t_, "bebas", .40 if j == 1 else .25, .006, 0), cc, yt - .30 - (0, .33, .66)[j], 2.075)
        [por_("ferro", caixa(cw - .8, .012, .012, 0), cc, yt - .47 - q * .33, 2.07) for q in range(2)]
        for e in (-1, 1): por_("luz_placa", quadro(1.6, yt - yb - .34), cc + e * (cw / 2 - .145), (yb + yt) / 2, 1.05, (0, 90 * e)); por_("vermelho", texto("CINE", "bebas", .62, .006, 0), cc + e * (cw / 2 - .135), (yb + yt) / 2 - .02, 1.05, (0, 90 * e))
        nb = int((cw - .4) / .24)
        for q in range(nb + 1):
            for y in (yb + .07, yt - .07): por_("luz_lampada" if r.random() < .8 else "branco", esfera(.036, 8, 6), cc - (cw - .4) / 2 + q * (cw - .4) / nb, y, 2.07)
        [por_("luz_globo" if q % 3 else "branco", esfera(.07, 10, 7), cc - cw * .4 + q * cw * .8 / 7, yb - .02, z) for q in range(8) for z in (.6, 1.4)]; lamp(P(cc, yb - .35, 1.1), "ffc98a", 5.0, 10, w=160.); lamp(P(cc, yb + .5, 3.2), "ffd9a8", 2.0, 8, w=60.)
        por_("lata_v", caixa(.9, 5.6, .5, .05, 3), cc, terreo + 4.2, .5); por_("luz_neon_v", texto("C\nI\nN\nE", "bebas", 1.25, .05, .006), cc, terreo + 4.2, .80)
    i_ = -1
    for x0, x1, y0, y1 in vs:
        c = (x0 + x1) / 2; ww = x1 - x0; hh = y1 - y0
        if y0 == 0:
            i_ += 1; y_pl = hh + .36
            if cine and i_ in (cine[0], cine[0] + 1):
                por_("tela_vitrines", (quadro(ww, hh)[0], [[0, 1, 2, 3]], [[((l_ * s_ * .498 + .5) / 2, (2 + t) / 3) for l_ in (1 if i_ == cine[0] else -1,) for s_, t in ((-1, .998), (1, .998), (1, .002), (-1, .002))]]), c, hh / 2, -.24); por_("vidro", quadro(ww, hh), c, hh / 2, -.06)
                for e, n_ in ((-1, "cartaz_circo"), (1, "cartaz_baile")): u = c + e * (ww / 2 + .25); por_("latao", caixa(.46, .72, .05, .012), u, 1.7, .03); por_("fig_" + n_, quadro(.40, .66), u, 1.7, .058)
                continue
            if i_ in vit:   # loja com a luz de dentro esquecida
                v = vit[i_]; por_("tela_vitrines", (quadro(ww, hh)[0], [[0, 1, 2, 3]], [[((v % 2 + s) / 2, (v // 2 + t) / 3) for s, t in ((.002, .998), (.998, .998), (.998, .002), (.002, .002))]]), c, hh / 2, -.24); por_("vidro", quadro(ww, hh), c, hh / 2, -.05); por_("granilite", caixa(ww, .34, .3, .01), c, .17, -.1); [por_("ferro", caixa(.05, hh, .06, 0), c + e * ww / 2, hh / 2, -.05) for e in (-1, 0, 1)]
                nm, cr = VITRINES[v]; placa_loja(por_, c, y_pl + .02, .16, ww + .3, nm, r, True, .6); lamp(P(c, 1.5, .7), cr, 2.6, 8, w=60.); continue
            m_ = ("lata_verde", "lata_cinza", "lata_a", "lata_azul", "zinco", "lata_cinza")[r.integers(6)]; nn = int(hh / .115); V, F = [], []
            for q in range(nn * 3 + 1): z = .018 * abs(math.sin(q * pi / 3)); V += [(-ww / 2, q * hh / (nn * 3), z), (ww / 2, q * hh / (nn * 3), z)]
            F = [[2 * q, 2 * q + 1, 2 * q + 3, 2 * q + 2] for q in range(nn * 3)]; por_(m_, (np.array(V), F, None), c, 0, -.06); por_("lata_cinza", caixa(ww + .1, .24, .26, .015), c, hh + .02, .06); por_("ferro", caixa(.16, .03, .05, .008), c, .5, -.02); [por_("ferro", caixa(.05, .09, .05, .01), c + e * (ww / 2 - .12), .06, -.01) for e in (-1, 1)]; [por_("ferro", caixa(.05, hh, .08, 0), c + e * ww / 2, hh / 2, -.05) for e in (-1, 1)]
            q = r.random()
            if q < .62: placa_loja(por_, c, y_pl + .02, .16, ww * r.uniform(.8, 1.05), LOJAS[(seed * 5 + i_ * 7) % len(LOJAS)], r, r.random() < .22)
            elif q < .82 and not marquise:   # toldo de lona recolhido
                por_("lona", caixa(ww + .2, .2, .22, .08, 3), c, hh + .3, .2); por_("lona", caixa(ww + .2, .16, .012, 0), c, hh + .14, .3)
            continue
        ym = (y0 + y1) / 2; lit = r.random() < acesas; por_(*vidraca(ww, hh, lit, r), c, ym, -.14)
        if estilo == 0:      # vitro de ferro, peitoril de granilite, dois frisos
            [por_("ferro", caixa(.035, hh, .04, 0), c + e * ww / 6, ym, -.08) for e in (-1, 1)]; [por_("ferro", caixa(ww, .03, .04, 0), c, y0 + hh * t, -.08) for t in (.34, .67)]; por_("granilite", caixa(ww + .24, .07, .26, .015), c, y0 - .03, .06); [por_("creme", caixa(ww + .5, .05, .07, .012), c, y0 - .2 - j * .11, .03) for j in range(2)]; por_("creme", caixa(ww + .3, .1, .3, .02), c, y1 + .1, .1)
        elif estilo == 1:    # janela corrida de aluminio e brise de concreto
            [por_("inox", caixa(.035, hh, .05, 0), c + e * ww / 3, ym, -.08) for e in (-1.5, -.5, .5, 1.5)]; [por_("inox", caixa(ww, .035, .05, 0), c, y, -.08) for y in (y0 + .02, y0 + hh * .7, y1 - .02)]
            if i_ >= -1: por_("concreto", caixa(.09, hh + .9, .5, .01), x0 - wj * .06, ym, .24); por_("concreto", caixa(ww, .06, .34, .01), c, y1 + .08, .16)
        else:                # veneziana de madeira; a porta-janela ganha sacada de ferro
            fm = ("tabua_verde", "tabua_azul", "madeira_escura", "tabua_branca")[seed % 4]; por_(fm, caixa(.06, hh, .05, 0), c, ym, -.09); por_(fm, caixa(ww, .05, .05, 0), c, y0 + hh * .72, -.09); [por_("creme", caixa(*t_, .012), c + p_[0], p_[1], .03) for t_, p_ in (((ww + .3, .12, .12), (0, y1 + .07)), ((.1, hh, .1), (-ww / 2 - .06, ym)), ((.1, hh, .1), (ww / 2 + .06, ym)))]
            for e in (-1, 1):
                if r.random() < .16: continue
                ab = -e * (8 + 10 * r.random()); lw = ww / 2 - .02; uu = c + e * (ww / 2 + .10 + lw / 2); por_(fm, caixa(lw, hh, .035, .005), uu, ym, .10, (0, ab)); [por_(fm, caixa(lw - .1, .02, .03, 0), uu, y0 + .1 + q * (hh - .2) / 11, .125, (0, ab)) for q in range(12)]
            if hh > 2:
                por_("concreto", caixa(ww + .7, .12, .72, .015), c, y0 - .08, .34); q = [P(c - ww / 2 - .3, y0 + .92, .06), P(c - ww / 2 - .3, y0 + .92, .66), P(c + ww / 2 + .3, y0 + .92, .66), P(c + ww / 2 + .3, y0 + .92, .06)]; por("ferro", cano(q, .018, 6)); por("ferro", cano([(x, y0 + .06, z) for x, _, z in q], .012, 5)); ng = int((ww + .6) / .12)
                [por("ferro", cano([P(c - ww / 2 - .3 + g * (ww + .6) / ng, y0, .66), P(c - ww / 2 - .3 + g * (ww + .6) / ng, y0 + .92, .66)], .007, 4)) for g in range(ng + 1)]; [por("ferro", cano([P(c + e * (ww / 2 + .3), y0, .06 + g * .12), P(c + e * (ww / 2 + .3), y0 + .92, .06 + g * .12)], .007, 4)) for e in (-1, 1) for g in range(5)]
            else: por_("creme", caixa(ww + .3, .07, .24, .015), c, y0 - .03, .07)
        if r.random() < .26 and hh < 2: ar_cond(por_, c + ww * r.uniform(-.18, .18), y0 + .24, .1, r)
        elif r.random() < .10 and estilo != 1: q = [P(c - ww * .4, y0 + .5, .34), P(c + ww * .4, y0 + .5, .34)]; por("ferro", cano(q, .005, 4)); [por_(("lencol", "tabua_azul", "lona", "papel")[r.integers(4)], placa([(-.2, -.62), (.2, -.6), (.21, 0), (-.21, 0)], .008, ch=0), c + (j - 1) * .5, y0 + .5, .34, (0, r.uniform(-8, 8))) for j in range(3) if r.random() < .75]
    if estilo == 0:   # corpo central mais alto, com nervura e olho de boi
        c = L / 2; ww = min(L * .3, 4.2); por_(mat, caixa(ww, 1.7, .7, .04), c, H + .6, -.2); por_("creme", caixa(ww + .2, .16, .85, .03), c, H + 1.5, -.18); [por_("creme", caixa(.14, H + 1.2 - terreo, .22, .03), c + e * ww * t, (H + 1.2 + terreo) / 2, .1) for e in (-1, 1) for t in (.5, .42)]; por_("creme", torno([(.46, 0), (.52, .05), (.46, .1), (.38, .1), (.38, 0), (.46, 0)], 24), c, H + .62, .14, (90, 0)); por_("preto", quadro(.7, .7), c, H + .62, .155)
    if letreiro:   # letra em cima de armacao de ferro, com o telhado aparecendo por baixo
        yl = H + (1.75 if estilo == 0 else .3) + letreiro[3] * .7; por_(letreiro[1], texto(letreiro[0], letreiro[2], letreiro[3], .1, .01), L / 2, yl, .05); wl = min(L * .9, letreiro[3] * .42 * len(letreiro[0])); [por_("ferro", caixa(wl, .04, .04, 0), L / 2, yl + e * letreiro[3] * .42, -.02) for e in (-1, 1)]
        for q in range(5): u = L / 2 + (q / 4 - .5) * wl; por("ferro", cano([P(u, H - .1, -.02), P(u, yl + letreiro[3] * .42, -.02)], .025, 5)); por("ferro", cano([P(u, H - .1, -.9), P(u, yl + letreiro[3] * .3, -.02)], .018, 5))
    por("concreto", caixa(L, .12, prof, 0), P(L / 2, H - .4, -prof / 2), (0, ry, 0), divide=3.)
    for u, s_ in ((0, 1), (L, -1)): por(mat, caixa(.2, H, prof, 0), P(u + .1 * s_, H / 2, -prof / 2), (0, ry, 0), divide=2.4)
    por(mat, caixa(L, H, .2, 0), P(L / 2, H / 2, -prof + .1), (0, ry, 0), divide=3.)
    if r.random() < .7: por("concreto", caixa(3, 2.2, 3, .03), P(L * .4, H + .7, -prof * .5), (0, ry, 0), divide=2.); caixa_agua(*P(L * .4, H + 1.8, -prof * .5), .8)
    [antena(*P(L * r.uniform(.1, .9), H - .3, -prof * r.uniform(.2, .8)), float(r.uniform(2.2, 3.4)), float(r.uniform(0, 180))) for _ in range(int(r.integers(1, 4)))]
    if col: sol(P(L / 2, 3, -.2), (L, 6, .7), ry)
