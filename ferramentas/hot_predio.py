# ---------------------------------------------------------------- Hotel Beira-Mar: a casca. x pra direita, z pra frente (rua), quatro andares empilhados de verdade mais o subsolo
import json as _js
_caixa0 = caixa
def caixa(x, y, z, ch=.012, seg=1):
    """tabua fina nao ganha chanfro: ninguem ve e custa quatro vezes mais vertice"""
    return _caixa0(x, y, z, 0, 1) if min(x, y, z) < .05 or max(x, y, z) < .16 else _caixa0(x, y, z, ch, seg)
_empresta("est_predio", ("coluna", "arcada", "caixilho", "chapa_h", "relogio")); _empresta("est_dentro", ("loc", "colchao", "estante", "mesa_esc", "arquivo")); _empresta("est_pecas", ("porta_solta",)); _empresta("bar_dentro", ("condimentos",))
_fig0 = fig
def fig(nome, p, w, h, r=(0, 0, 0), g="fixo", borda=None):
    """figura grande em quadradinhos: com quatro cantos so, a luz assada vinha toda da sombra da moldura"""
    if nome.startswith("tela") or max(w, h) < .7: return _fig0(nome, p, w, h, r, g, borda)
    por("fig_" + nome, quadro(w, h), p, r, grupo=g, divide=min(.5, max(w, h) / 6))
    if borda: _b = baldes.get(("fixo", "fig_" + nome)); n_ = [len(q) for q in _b[:3]]; _fig0(nome, p, w, h, r, g, borda); _b[0].pop(); _b[3] -= 4; _b[1].pop(); _b[2].pop()
_texto0 = texto
def texto(t, fonte, tam, esp=.02, ch=.003, res=4, alinha='CENTER', gordo=0.): g_ = tam >= .6; return _texto0(t, fonte, tam, esp if g_ else min(esp, .01), ch if g_ else 0, min(res, 2 if tam >= .3 else 1), alinha, gordo)
NV = {"S": (-5.0, -.45), "T": (0., 4.2), "1": (4.5, 7.7), "2": (8.0, 11.2), "3": (11.5, 14.7)}      # chao e forro de cada andar
XE = 15.85; FU = -.15      # face de dentro das paredes de fora
RAMPAS = []                # [x0, x1, z0, y0, z1, y1]: o jogo levanta o piso inclinado
# estilo de parede: [altura do barrado, material do barrado, material de cima, material do roda-pe]
ES_ = {"t": (1.15, "tabua_azul", "papel_t", "madeira_escura"), "sal": (1.15, "tabua_verde", "papel_t", "madeira_escura"), "1": (.95, "tabua_verde", "papel1", "madeira_escura"), "2": (.95, "madeira", "papel2", "madeira_escura"), "3": (.95, "tabua_azul", "papel3", "madeira_escura"),
       "esc": (1.2, "desc_verde", "desc_creme", "granilite"), "ser": (1.2, "lata_verde", "desc_branco", "granilite"), "cop": (2.0, "azulejo", "desc_branco", "granilite"), "poc": (0, "", "tijolo", "concreto"), "pis": (2.1, "azulejo_a", "desc_verde", "pastilha"), "maq": (0, "", "tijolo", "concreto"), "gar": (1.3, "desc_azul", "concreto", "concreto")}
def _fx(e, y): b, m1, m2, rp = ES_[e]; return [(y + .14, rp)] + ([(y + b, m1)] if b else []) + [(None, m2)]
def _fri(e, a, b, y, vaos, lado, esp):
    h_, m1, _, rp = ES_[e]
    if e in ("poc", "maq", "gar"): return
    mt = "granilite" if e in ("cop", "pis", "ser", "esc") else "madeira_escura"
    friso(mt, a, b, [(.022, y), (.022, y + .12), (.008, y + .14), (0, y + .14)], vaos, lado, esp)
    if e not in ("cop", "pis"): friso(mt, a, b, [(0, y + h_ - .02), (.02, y + h_ - .015), (.03, y + h_ + .01), (.012, y + h_ + .04), (0, y + h_ + .045)], vaos, lado, esp)
def _par(a, b, nv, vaos, A, B, esp, colide, y0, y1, reveste):
    y0, y1 = NV[nv][0] if y0 is None else y0, NV[nv][1] if y1 is None else y1; base = NV[nv][0]; V = [(p, q, base + c, base + d) for p, q, c, d in vaos]
    muro(a, b, y0, y1, esp, V, _fx(A, base) if A else (), _fx(B, base) if B else (), colide=colide, reveste=reveste)
    for e, l in ((A, 1), (B, -1)):
        if e: _fri(e, a, b, base, V, l, esp)
def px(z, x0, x1, nv, vaos=(), S=None, N=None, esp=.2, colide=True, y0=None, y1=None, reveste="madeira_escura"):
    """parede ao longo de x. vaos em x do mundo, altura a partir do chao do andar. S = face que olha pra rua (+z), N = pros fundos"""
    _par((x0, z), (x1, z), nv, [(a - x0, b - x0, c, d) for a, b, c, d in vaos], S, N, esp, colide, y0, y1, reveste)
def pz(x, z0, z1, nv, vaos=(), W=None, E=None, esp=.2, colide=True, y0=None, y1=None, reveste="madeira_escura"):
    _par((x, z0), (x, z1), nv, [(a - z0, b - z0, c, d) for a, b, c, d in vaos], W, E, esp, colide, y0, y1, reveste)
def chapa(x0, x1, z0, z1, y, mat, cima=True, passo=None):
    q = [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]; por(mat, (np.array(q if cima else q[::-1], float), [[0, 1, 2, 3]], None), divide=passo or PASSO)
def laje(x0, x1, z0, z1, y, piso_=None, forro_="teto", esp=.3):
    if piso_: chapa(x0, x1, z0, z1, y, piso_)
    if forro_: chapa(x0, x1, z0, z1, y - esp, forro_, False)
    sol(((x0 + x1) / 2, y - esp / 2, (z0 + z1) / 2), (x1 - x0, esp, z1 - z0))
def batente(p, larg, alto, eixo="x", y=0., esp=.26, mat="madeira_escura", e=.09):
    """guarnicao dos dois lados de um vao; p = (centro ao longo da parede, posicao da parede)"""
    for a, b, w, h_ in ((-larg / 2 - e / 2 + .02, alto / 2, e, alto), (larg / 2 + e / 2 - .02, alto / 2, e, alto), (0, alto + e / 2 - .02, larg + e * 2 - .04, e)):
        cx(mat, (p[0] + a, y + b, p[1]) if eixo == "x" else (p[1], y + b, p[0] + a), (w, h_, esp) if eixo == "x" else (esp, h_, w), .012, seg=2)
def porta_fixa(x, z, y, ry, num=None, mat="tinta_porta", w=1.0, luz_=False):
    """porta de quarto fechada, por cima da parede. ry = pra onde ela olha (0 = +z)"""
    q = loc(x, z, ry, y); h_ = 2.1
    for a, b, ww, hh in ((-w / 2 - .05, h_ / 2 + .02, .11, h_ + .1), (w / 2 + .05, h_ / 2 + .02, .11, h_ + .1), (0, h_ + .06, w + .21, .12)): por("madeira_escura", caixa(ww, hh, .1, .012, 2), q(a, b, .02), (0, ry, 0))
    por(mat, caixa(w, h_, .05, .006), q(0, h_ / 2, .02), (0, ry, 0))
    for yy, hh in ((.55, .75), (1.5, .95)): por(mat, placa(arred(-w * .36, -hh / 2, w * .36, hh / 2, .02, 2), .02, [arred(-w * .29, -hh / 2 + .06, w * .29, hh / 2 - .06, .02, 2)], ch=.005), q(0, yy, .05), (0, ry, 0))
    por("latao", esfera(.028, 10, 6), q(w * .4, 1.0, .09)); por("latao", caixa(.05, .16, .012, .004), q(w * .4, .98, .05), (0, ry, 0))
    if num: por("latao", placa(arred(-.09, -.06, .09, .06, .03, 4), .012, ch=.003), q(0, 1.82, .066), (0, ry, 0)); por("preto", texto(num, "bebas", .1, .004, 0, 2), q(0, 1.815, .074), (0, ry, 0))
    if luz_: por("luz_quente", caixa(w - .04, .012, .02, 0), q(0, .012, .05), (0, ry, 0))
def plaqueta(num, x, y, z, ry): por("latao", placa(arred(-.11, -.075, .11, .075, .035, 4), .014, ch=.003), (x, y, z), (0, ry, 0)); q = loc(x, z, ry, y); por("preto", texto(num, "bebas", .13, .004, 0, 2), q(0, -.004, .01), (0, ry, 0))
def escotilha(x, y, z, ry, r=.36, vidro_="luz_fria", mat="latao"):
    """janela redonda de navio, a mania do fundador"""
    q = loc(x, z, ry, y); g = lambda m_, pf, n=30: por(m_, aplica(torno(pf, n), r=(90, 0, 0)), q(0, 0, 0), (0, ry, 0)); g(mat, [(r - .03, 0), (r - .03, .03), (r, .055), (r + .06, .055), (r + .085, .03), (r + .09, 0)][::-1]); g(vidro_, [(0, .012), (r - .02, .012)])
    for i in range(8): a = i * pi / 4 + .39; por(mat, torno([(0, 0), (.016, 0), (.012, .014), (0, .017)], 7), q((r + .045) * math.cos(a), (r + .045) * math.sin(a), .05), (90, ry, 0))
def lance(x0, x1, z0, y0, z1, y1, mat="granilite", n=None, corrimao=(1, 1), saia="desc_creme"):
    """um lance de escada, com colisao em rampa. corrimao: 0 sem, 1 com balaustre, 2 preso na parede"""
    n = n or max(5, round(abs(y1 - y0) / .17)); dz, dy = (z1 - z0) / n, (y1 - y0) / n; w = x1 - x0; xm = (x0 + x1) / 2; sobe = y1 > y0; d_ = 1 if z1 > z0 else -1
    for i in range(n):
        yt = y0 + dy * (i + (1 if sobe else 0)); zc = z0 + dz * (i + .5); cx(mat, (xm, yt - .1, zc), (w, .2, abs(dz) + .03), .012, div=PASSO if w > 1.8 else 0)
    L = math.hypot(z1 - z0, y1 - y0); a = math.degrees(math.atan2(y1 - y0, -(z1 - z0))) if True else 0
    por(saia, caixa(w, .12, L, 0), (xm, (y0 + y1) / 2 - .24, (z0 + z1) / 2), (a, 0, 0), divide=PASSO); RAMPAS.append([x0, x1, z0, y0, z1, y1])
    # a viga do lado: tampa o dente dos degraus e a fresta com a parede
    ya, yb, za, zb = (y0, y1, z0, z1) if sobe else (y1, y0, z1, z0); f = (.16 / max(.05, abs(yb - ya))) * abs(zb - za); s_ = 1 if zb > za else -1
    P = [(-(za - s_ * .02), ya + .10), (-(zb), yb + .10), (-(zb), yb - .30), (-(za + s_ * f), ya - .16), (-(za - s_ * .02), ya - .16)]
    for x in (x0 + .035, x1 - .035): por(mat, placa(P if s_ < 0 else P[::-1], .075, ch=.008), (x, 0, 0), (0, 90, 0))
    for l, x, fora in zip(corrimao, (x0 + .07, x1 - .07), (-1, 1)):
        if not l: continue
        y_ = lambda k: y0 + (y1 - y0) * k; z_ = lambda k: z0 + (z1 - z0) * k
        tubo("madeira", [(x, y0 + .78, z0 - d_ * .20), (x, y0 + .92, z0 - d_ * .15), (x, y0 + .95, z0 - d_ * .04), (x, y1 + .95, z1 + d_ * .04), (x, y1 + .92, z1 + d_ * .15), (x, y1 + .78, z1 + d_ * .20)], .029, 9)
        if l == 2:
            for k in np.linspace(.06, .94, max(3, round(L / 1.1))): tubo("ferro", [(x, y_(k) + .925, z_(k)), (x, y_(k) + .87, z_(k)), (x + fora * .07, y_(k) + .85, z_(k))], .009, 5); cx("ferro", (x + fora * .066, y_(k) + .85, z_(k)), (.008, .07, .05), .002)
            continue
        for k in (0., 1.): tubo("ferro", [(x, y_(k) - .02, z_(k)), (x, y_(k) + .96, z_(k))], .026, 9); gira("latao", [(0, .0), (.034, .0), (.036, .03), (.02, .06), (0, .07)], (x, y_(k) + .96, z_(k)), 12)
        for k in (np.arange(n) + .5) / n: tubo("ferro", [(x, y_(k) + .04, z_(k)), (x, y_(k) + .93, z_(k))], .0085, 5)
        tubo("ferro", [(x, y0 + .48, z0), (x, y1 + .48, z1)], .009, 5)

# ------------------------------------------------ casca de fora
JC = [-14.1, -11.3, -8.1, -5.4, -2.7, 1.6, 3.9, 6.9, 9.2, 12.2, 14.6]; ABERTAS = {"1": (), "2": (1.6, 3.9, 6.9, 9.2, 12.2, 14.6), "3": (-14.1, -11.3, 1.6, 3.9, 6.9, 9.2)}; SACADA = -14.1      # a porta-janela do 34
PJ = lambda k, c: 0. if k == "3" and c == SACADA else .9
VT = [(-15.3, -11.1, 0, 3.3), (-6.4, -3.4, .9, 3.2), (-1.5, 1.5, 0, 3.0), (3.4, 6.2, .9, 3.2), (8.2, 11.2, .9, 3.2), (12.2, 15.2, .9, 3.2)]
v_ = [(a + 16.15, b + 16.15, c, d) for a, b, c, d in VT] + [(c - .75 + 16.15, c + .75 + 16.15, NV[k][0] + .9, NV[k][0] + 2.5) for k in "123" for c in ABERTAS[k]]
# cada coluna de janela tem que ter o mesmo comeco e fim: o que nao casa vira parede propria por andar
for k, (y0, y1) in {"T": (0, 4.35), "1": (4.35, 7.85), "2": (7.85, 11.35), "3": (11.35, 15.9)}.items():
    vv = [(a + 16.15, b + 16.15, c, d) for a, b, c, d in VT] if k == "T" else [(c - .75 + 16.15, c + .75 + 16.15, NV[k][0] + PJ(k, c), NV[k][0] + 2.5) for c in ABERTAS[k]]
    muro((-16.15, 0), (16.15, 0), y0, y1, .3, vv, [(1.0, "granilite"), (None, "ocre_h")] if k == "T" else [(None, "ocre_h")], ())
for x, s in ((16.0, 1), (-16.0, -1)):
    a, b = ((x, -24), (x, .15)) if s < 0 else ((x, .15), (x, -24)); muro(a, b, 0, 15.9, .3, (), [(None, "desc_branco")], (), colide=False); sol((x, 5.4, -12), (.3, 21.2, 24.3))
# platibanda, cornijas e nervuras
for y, p_, h_ in ((4.4, .16, .16), (7.86, .08, .1), (11.36, .08, .1), (15.2, .2, .14), (15.9, .26, .14)): cx("creme", (0, y, .15 + p_ / 2), (32.5, h_, p_), .03, seg=2, div=PASSO)
for x in (-16.0, -9.6, -.5, 5.3, 10.7, 16.0): cx("creme", (x, 9.9, .22), (.34, 10.7, .16), .05, seg=2, div=PASSO)
for x in (-9.45, -9.2, -.65, -.35): cx("creme", (x, 9.9, .26), (.07, 10.6, .12), .02)
cx("concreto", (0, 15.95, -.1), (32.6, .12, .7), .02, div=1.)
def janela_fora(x, y, k, aberta=False):
    """veneziana, caixilho, peitoril e ar condicionado: k escolhe o estado"""
    cx("creme", (x, y - .06, .22), (1.75, .1, .26), .02, seg=2); cx("creme", (x, y + 1.68, .19), (1.75, .12, .16), .02, seg=2)
    for l in (-1, 1):
        cx("creme", (x + l * .81, y + .8, .18), (.11, 1.66, .1), .015); ab = (k * 7 + (l > 0) * 3) % 5
        if ab == 4: continue
        ry_ = (0 if l < 0 else 180) + (4 if ab else -20) * l if not aberta else (180 + (6, 14)[k % 2] if l < 0 else -(6, 14)[k % 2]); q = loc(x + l * .76, .2, ry_, y); w = .74
        d = 1 if l < 0 else 1
        for a, b, ww, hh in ((.03, .8, .06, 1.58), (w - .03, .8, .06, 1.58), (w / 2, .04, w, .08), (w / 2, 1.56, w, .08), (w / 2, .8, w, .06)): por("tabua_verde", caixa(ww, hh, .035, 0), q(a * d, b, 0), (0, ry_, 0))
        for i in range(11): por("tabua_verde", caixa(w - .1, .1, .008, 0), q(w / 2, .14 + i * .135, 0), (28, ry_, 0))
for a_ in "123":
    for i, c in enumerate(JC):
        if a_ == "3" and c == SACADA: continue
        y = NV[a_][0] + .9; k = i * 3 + int(a_) * 5; viva_ = c in ABERTAS[a_]; janela_fora(c, y, k, viva_)
        caixilho(c - .75, c + .75, y, y + 1.6, .08 if viva_ else .165, 2, 3, "tabua_branca", vid=viva_ and not (a_ == "2" and c in (6.9, 12.2)))
        if not viva_:
            ac_ = k % 7 in (0, 3); por(*_vj(1.5, 1.6, c * 3 + y, 1. if ac_ else 0.), (c, y + .8, .154)); w = .0 if ac_ else (.3, .55, .74)[k % 3]
            for l in (() if ac_ else (-1, 1)): por(("lencol", "colcha", "lencol")[k % 3], caixa(w, 1.56, .006, 0), (c + l * (.75 - w / 2), y + .8, .158))
        if k % 6 == 2: por("lata_cinza", caixa(.72, .46, .5, .03, 2), (c, y + .24, .42)); [cx("ferro", (c, y + .08 + j * .06, .68), (.6, .02, .02), 0) for j in range(6)]; tubo("lata_cinza", [(c + .3, y, .55), (c + .3, y - .9, .3), (c + .3, y - 3.0, .18)], .014, 5)
# sacada do 34: porta-janela aberta, grade de ferro, e a unica luz acesa da frente
y = NV["3"][0]; cx("creme", (SACADA, y - .12, .75), (2.7, .24, 1.3), .03, seg=2, div=PASSO); chapa(SACADA - 1.3, SACADA + 1.3, .1, 1.4, y + .002, "granilite"); sol((SACADA, y - .15, .7), (2.7, .3, 1.5)); [por("creme", placa([(0, 0), (1.1, 0), (0, -.55)], .16, ch=.02), (SACADA + d, y - .24, .15), (0, -90, 0)) for d in (-1.0, 1.0)]
for a, b in (((SACADA - 1.3, .2), (SACADA - 1.3, 1.36)), ((SACADA - 1.3, 1.36), (SACADA + 1.3, 1.36)), ((SACADA + 1.3, 1.36), (SACADA + 1.3, .2))):
    n = round(math.dist(a, b) / .13); [tubo("ferro", [(a[0] + (b[0] - a[0]) * i / n, y, a[1] + (b[1] - a[1]) * i / n), (a[0] + (b[0] - a[0]) * i / n, y + .95, a[1] + (b[1] - a[1]) * i / n)], .009, 4) for i in range(n + 1)]; [tubo("ferro", [(a[0], y + h_, a[1]), (b[0], y + h_, b[1])], .02, 6) for h_ in (.06, .95)]
for l in (-1, 1):
    cx("creme", (SACADA + l * .81, y + 1.27, .18), (.11, 2.6, .1), .015); r_ = (0, 192 if l < 0 else -12, 0); q = loc(SACADA + l * .76, .2, r_[1], y)
    for a, b, ww, hh in ((.03, 1.24, .06, 2.48), (.71, 1.24, .06, 2.48), (.37, .06, .74, .12), (.37, 2.44, .74, .08), (.37, 1.2, .74, .06)): por("tabua_verde", caixa(ww, hh, .035, 0), q(a, b, 0), r_)
    for i in range(16): por("tabua_verde", caixa(.64, .1, .008, 0), q(.37, .2 + i * .145, 0), (28, r_[1], 0))
cx("creme", (SACADA, y + 2.6, .19), (1.75, .12, .16), .02, seg=2)
for c, h0, h1 in (): por(*vidraca(1.5, h1 - h0, True, np.random.default_rng(int(y * 10 + c * 7) & 255)), (c, y + (h0 + h1) / 2, -.31))      # era uma foto de quarto colada no vao; da sacada dava pra ver que era falsa. Agora se ve o 34 de verdade
# canos de descida e fiacao
for x in (-9.9, 7.95): tubo("lata_cinza", [(x, 15.6, .3), (x, .3, .3), (x + .1, .1, .42)], .055, 8); [cx("ferro", (x, y, .24), (.17, .04, .16), .004) for y in (2, 5, 9, 13)]

# ------------------------------------------------ faces de dentro das paredes de fora
for k, a, b, e in (("T", -9.0, 7.0, "t"), ("T", 7.2, XE, "sal"), ("2", 0., 5.2, "2"), ("2", 5.4, 10.6, "2"), ("2", 10.8, XE, "2"), ("3", -XE, -9.6, "3"), ("3", -.3, 5.2, "3"), ("3", 5.4, 10.6, "3")):
    vv = [q for q in VT if a < q[0] < b] if k == "T" else [(c - .75, c + .75, PJ(k, c), 2.5) for c in ABERTAS[k] if a < c < b]; px(0, a, b, k, vv, None, e, .3, False)
    for c0, c1, h0, h1 in vv: y = NV[k][0]; cx("madeira_escura", ((c0 + c1) / 2, y + h0 - .02, -.22), (c1 - c0 + .24, .05, .2), .012, seg=2) if h0 else None; [cx("madeira_escura", (c + l * .05, y + (h0 + h1) / 2, -.17), (.1, h1 - h0 + .1, .06), .01) for c, l in ((c0, -1), (c1, 1))]; cx("madeira_escura", ((c0 + c1) / 2, y + h1 + .05, -.17), (c1 - c0 + .24, .11, .07), .01)

# ------------------------------------------------ caixa da escada social: x -7..-1.4, z -16.5..-10.2, do subsolo ao segundo andar
SA, SB, Z0, Z1 = (-7.0, -4.5), (-3.9, -1.4), -10.4, -14.6
for a, b, k in ((-5.0, 0., "S"), (0., 4.5, "T"), (4.5, 8.0, "1"), (8.0, 11.2, "2")):
    pz(-7.1, -16.6, -10.2, k, (), None, "esc", y0=a, y1=b); pz(-1.3, -16.6, -10.2, k, (), "esc", None, y0=a, y1=b); px(-16.6, -7.1, -1.3, k, (), "esc", None, y0=a, y1=b); pz(-4.2, -14.6, -10.2, k, (), "esc", "esc", .6, y0=a, y1=b); muro((-4.5, -14.6), (-3.9, -14.6), a, b, .02, (), (), [(None, "desc_creme")], colide=False)
chapa(-7.1, -1.3, -16.6, -10.2, 11.2, "teto", False); sol((-4.2, 11.3, -13.4), (5.8, .2, 6.4))
def patamar(y, z0=-16.5, z1=Z1): cx("granilite", (-4.2, y - .1, (z0 + z1) / 2), (5.6, .2, z1 - z0), .012, div=PASSO); chapa(-7, -1.4, z0, z1, y - .21, "desc_creme", False); sol((-4.2, y - .15, (z0 + z1) / 2), (5.6, .3, z1 - z0))
lance(*SA, Z0, 0, Z1, 2.25); patamar(2.25); lance(*SB, Z0, 4.5, Z1, 2.25); lance(*SA, Z0, 4.5, Z1, 6.25); patamar(6.25); lance(*SB, Z0, 8.0, Z1, 6.25); lance(*SB, Z0, 0, Z1, -2.5); patamar(-2.5); lance(*SA, Z0, -5.0, Z1, -2.5)
for y in (4.5, 8.0): chapa(-7, -1.4, Z0, -10.0, y, "granilite"); chapa(-7, -1.4, Z0, -10.0, y - .3, "desc_creme", False); sol((-4.2, y - .15, -10.2), (5.8, .3, .4))
escotilha(-4.2, 3.9, -16.49, 0, .5); escotilha(-4.2, 7.9, -16.49, 0, .5); [escotilha(-4.2, y, -14.61 + .0, 180, .3, "preto") for y in (1.2,)]

# ------------------------------------------------ poco do elevador: x 2.2..5.0, z -13.2..-10.2
for a, b, k in ((-.7, 4.5, "T"), (4.5, 8.0, "1"), (8.0, 11.5, "2"), (11.5, 14.7, "3")):
    pz(2.1, -13.3, -10.2, k, (), None, "poc", y0=a, y1=b); pz(5.1, -13.3, -10.2, k, (), "poc", None, y0=a, y1=b); px(-13.3, 2.0, 5.2, k, (), "poc", None, y0=a, y1=b)
chapa(2.2, 5.0, -13.2, -10.2, 14.7, "concreto", False); chapa(2.2, 5.0, -13.2, -10.0, -.4, "concreto"); sol((3.6, -.5, -11.7), (3, .1, 3.2))
for x in (2.27, 4.93): cx("aco", (x, 7, -11.5), (.05, 15, .09), .008)
for dx in (-.12, 0, .12): tubo("ferro", [(3.6 + dx, 14.6, -13.0), (3.6 + dx, -.5, -13.0)], .011, 5)
cx("ferro", (3.6, 14.45, -11.7), (2.8, .22, .16), .01); gira("ferro", [(.04, -.06), (.4, -.06), (.42, 0), (.4, .06), (.04, .06)], (3.6, 14.3, -12.9), 22, (0, 0, 90))
for y0, y1 in ((2.4, 4.5), (6.9, 8.0), (10.4, 11.5), (13.9, 14.7)): por("concreto", caixa(2.8, y1 - y0, .02, 0), (3.6, (y0 + y1) / 2, -10.215), divide=PASSO)
for t, y in (("1", 3.6), ("2", 7.45), ("3", 10.95)): por("vermelho", texto(t, "bebas", .8, .006, 0, 2), (3.6, y, -10.235), (0, 180, 0))
