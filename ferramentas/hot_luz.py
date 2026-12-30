# ---------------------------------------------------------------- luz do hotel. viva = o jogo calcula com sombra; o resto fica assado
SOLTOS = "hotel_pecas"
CHAO = [(-9, 7, -10, 0, 0, (.2, .16, .12)), (7, 16, -13, 0, 0, (.18, .11, .07)), (5, 7, -16, -10, 0, (.13, .13, .12)), (7, 16, -19.6, -13, 0, (.22, .2, .17)), (-70, 70, .15, 60, 0, (.05, .05, .055))]
_lamp0 = lamp
def lamp(p, cor, forca, alcance, viva=False, gente=.0, **k):
    """dentro do hotel o teto e baixo: menos luz direta, mais rebote"""
    if p[2] > .2: return _lamp0(p, cor, forca, alcance, viva, gente, **k)
    if viva: k.setdefault("w", forca * 44); return _lamp0(p, cor, forca * .55, alcance, True, gente, **k)
    return _lamp0(p, cor, forca * .5, alcance, False, gente * 1.7, **k)
def cone(p, cor, f, alc, ang=62, w=None, alvo=None, **k): lamp(p, cor, f, alc, True, w=w or f * 30, alvo=alvo or (p[0], p[1] - 4, p[2] + .01), angulo=ang, **k)
# rua: neon vermelho, sodio, marquise, frio da ferrovia
lamp((-4.0, 5.3, 4.2), "ff3038", 5.0, 13, True, w=150); lamp((4.6, 5.2, 4.0), "ff3038", 3.6, 9, gente=.7); lamp((-9.6, 10.0, 3.0), "ff3038", 4.5, 12, gente=.5)
lamp((0, 3.0, 1.9), "ffd9a0", 3.2, 7, True); cone((-9.0, 5.65, 11.4), "ffb060", 15, 14, 62, 1200); cone((9.5, 5.65, 4.8), "ffb060", 15, 14, 62, 1200); cone((-27, 5.65, 11.4), "ffb060", 12, 13, 62, 1000, falha=.12); cone((27, 5.65, 11.4), "ffb060", 13, 13, 62, 1000)
lamp((OX, 2.0, OZ - .55), "cfe4f0", 2.2, 4.5, True); lamp((-20, 7, 9), "8fa6cc", 3.2, 14, gente=.3); lamp((18, 7, 9), "8fa6cc", 3.2, 14, gente=.3); lamp((2, 8, 24), "8fa6cc", 5, 20); lamp((-6, 9.5, 11.5), "9fb0d0", 7, 22); lamp((14, 9.5, 11.5), "9fb0d0", 6, 22); lamp((-22, 7, 26), "ffb060", 6, 16); lamp((24, 7, 27), "ffb060", 5, 16)
lamp((-4.2, 3.4, -13.5), "ffd296", 2.4, 6, gente=.7)
# portaria
lamp((-.3, 2.95, -5.4), "ffd9a0", 4.6, 9, True); lamp((-7.05, 1.75, -5.35), "ffcf86", 1.8, 4.2, gente=1.0); lamp((-8.3, 2.9, -3.0), "ffcf86", 2.4, 3.6, gente=1.0); lamp((-8.0, 3.0, -8.4), "ffcf86", 2.0, 4.5, gente=.7); lamp((-6.6, 2.7, -3.4), "ffcf86", 2.0, 4.5, True, alvo=(-7.6, 0, -3.5), angulo=66, w=70); lamp((.6, 3.4, -8.4), "e8f0e4", .8, 5, gente=1.2); cone((.6, 3.9, -7.6), "f2efd8", .22, 6, 34, 60, (.6, 1.7, -10)); lamp((5.2, 2.6, -4.0), "ffd9a0", 1.4, 6, gente=.6); lamp((3.6, 2.2, -9.2), "ffd296", 1.1, 4, gente=.7)
# salao
for x, z, v in ((10.2, -4.4, 1), (10.2, -8.8, 0), (13.2, -8.8, 1)): lamp((x, YB - 1.1, z), "ffd9a0", 2.8 if v else 2.0, 7.5, bool(v), gente=.7)
lamp((VX - .2, 2.3, VZ_), "fff0cc", 2.0, 2.6, gente=.6); cone((VX - 1.7, 3.6, VZ_), "fff0cc", 5.0, 5, 26, 110, (VX, 1.1, VZ_)); lamp((9.7, 2.4, 1.0), "ff5040", 1.6, 5); lamp((13.7, 2.4, 1.0), "ff5040", 1.4, 5)
# passagem e copa
lamp((6.1, 2.8, -11.4), "dcefe4", 1.5, 5, gente=.7); lamp((6.1, 2.7, -15.0), "dcefe4", 1.0, 4, gente=.7); lamp((11.0, 2.25, -15.4), "f4ead0", 3.4, 8, True); lamp((14.6, 2.6, -17.4), "cfe4ee", 1.6, 5, gente=.5); lamp((8.6, 2.6, -17.6), "cfe4ee", .8, 4, gente=.5); lamp((11.3, 2.0, -18.7), "ffb060", 1.3, 3.5, gente=.5)
# andares
def lc(x, k, v, f=2.4, cor="ffcf8c", **q): lamp((x, NV[k][1] - .45, -8.9), cor, f, 6.5, v, gente=.7, **q)
lc(3.6, "1", True); lc(8.6, "1", False, 1.6); lc(-4.4, "1", False, 1.2); lamp((1.4, 5.5, -12.4), "a8bcd8", 1.6, 4, True, falha=.8)
lc(-7.6, "2", True); lc(-1.0, "2", False); lc(5.6, "2", True, falha=.2); lc(11.8, "2", True)
lamp((13.0, 10.2, -3.9), "ffd296", 3.4, 6.5, True); lamp((15.4, 9.0, -3.7), "ffcf86", 1.0, 3, gente=.6); lamp((8.4, 9.75, -4.2), "ffd296", 3.4, 6.5, True); lamp((9.8, 9.2, -6.2), "cfe0f0", .8, 3, gente=.6); lamp((3.6, 9.1, -.7), "ffcf86", 2.4, 5.5, True); lamp((1.4, 10, -5.5), "ff8060", .6, 5, gente=.5)
lamp((8.0, 10.6, -11.4), "dcefe4", 2.6, 6.5, True); lamp((10.6, 10.6, -13.6), "dcefe4", 1.8, 5, gente=.7); lamp((.5, 10.2, -12.2), "ffd296", 2.2, 5, True)
lamp((14.8, 10.4, -10.9), "ffd296", 2.0, 5, gente=.7); lamp((14.1, 12.2, -16.0), "dcefe4", 3.2, 8, True)
lc(-13.4, "3", True, 2.0, "ffc078"); lc(-3.0, "3", True, 2.2, "c8d8e4", falha=.35); lc(3.6, "3", True, 2.2); lc(13.7, "3", True, 2.4)
lamp((-15.4, 12.75, -4.45), "ffcf86", 3.4, 6.5, True); lamp((-12.4, 13.6, 1.0), "ff3038", 2.4, 9, True, w=220, alvo=(-12.6, 12.2, -7), angulo=48, falha=.5); lamp((-12.6, 13.4, -1.8), "ff8a70", 1.0, 4.5, gente=.6); lamp((-10.6, 13.6, -4.0), "ffd9b0", 2.0, 4.5, gente=.4)
lamp((7.9, 14.4, -3.6), "9fb8dc", 3.0, 6.5, True); lamp((7.4, 13, .9), "ff5048", 1.4, 5)
# escada
for y in (1.9, 6.4): lamp((-4.2, y + 2.0, -15.4), "ffd296", 4.4, 8, True)
lamp((-5.7, 2.3, -11.6), "ffd296", 2.2, 5, gente=.8); lamp((-2.6, 6.6, -11.4), "ffd296", 2.2, 5, gente=.8); lamp((-5.7, 6.6, -11.4), "ffd296", 1.6, 5, gente=.8); lamp((-2.6, 10.2, -11.4), "ffd296", 2.4, 5, gente=.8)
lamp((-4.2, -.6, -15.6), "cfe4d8", 2.4, 6.5, True); lamp((-5.75, -2.6, -11.4), "cfe4d8", 1.2, 4.5, gente=.8)
# subsolo: verde frio, um tubo falhando, e o alaranjado da caldeira
lamp((-5.0, -1.2, -6.2), "cfe8dc", 3.0, 8, True, falha=.15); lamp((-3.0, -2.0, -9.0), "cfe8dc", .9, 4, gente=.6)
for z, f in ((-18.8, .0), (-8.0, .25)): lamp((7.5, YF - .75, z), "c4e8dc", 4.6, 13, True, tubo=1, falha=f, w=170)
lamp((7.5, YF - .75, -2.9), "c4e8dc", 1.6, 7, gente=.6); cone((3.6, YF - .3, -18.9), "f0f0dc", 1.7, 9, 44, 90, (4.8, YS + 2.0, -23.5)); cone((11.4, YF - .3, -18.9), "f0f0dc", 1.7, 9, 44, 90, (10.2, YS + 2.0, -23.5)); lamp((3.0, -2.4, -13), "9fc8d0", 1.8, 8, gente=.6); lamp((13.8, -2.4, -13), "9fc8d0", 1.6, 8, gente=.6); lamp((7.5, -6.3, -16.4), "7fb0c0", 1.4, 6, gente=.7); lamp((14.6, -3.4, -5.0), "ffc27a", 1.2, 5, gente=.6)
lamp((-3.0, YS + .7, -17.0), "ff8a35", 3.4, 6, True, falha=.3); lamp((-4.6, YS + 2.55, -20.4), "ffd296", 2.8, 6.5, True); lamp((-12.6, YF - .5, -20.4), "d2e6dc", 3.6, 9, True, tubo=1, falha=.1); lamp((-12.6, YF - .5, -14.2), "d2e6dc", 2.6, 8, gente=.7); lamp((-13.2, 2.2, -5), "9fb0d0", 3.6, 9, gente=.4); lamp((-13.2, -1.2, -9.6), "ffb060", 3.0, 7, True)
gr = lambda x0, x1, z0, z1, y=0, p=1.2: [(x, y + h_, z) for x in np.arange(x0, x1, p) for z in np.arange(z0, z1, p) for h_ in (.6, 1.6)]
OLHOS = gr(-8.5, 6.6, -9.6, -.6) + gr(7.6, 15, -12.6, -.6) + gr(5.6, 6.8, -15.6, -10.6) + gr(7.9, 15, -18.6, -13.6) + gr(-31, 32, .8, 13.6, 0, 1.7) + gr(-8, 9.6, -9.6, -8, 4.5) + gr(-.8, 1.8, -14.6, -10.6, 4.5) + gr(-15.4, 15.4, -9.6, -8, 8) + gr(-.8, 1.8, -14.6, -10.6, 8) + gr(.4, 5, -7, -.6, 8) + gr(5.8, 10.4, -7, -.6, 8) + gr(11.2, 15.6, -7, -.6, 8) + gr(5.8, 12, -15, -10.6, 8) + gr(-15.4, 15.4, -9.6, -8, 11.5) + gr(-15.4, -9.9, -7, -.6, 11.5) + gr(5.8, 10.4, -7, -.6, 11.5) + gr(-7.6, -1.4, -9.8, -3.2, -5) + gr(-.6, 15.4, -23, -3, -5) + gr(3, 12, -18.6, -14.4, -7.8) + gr(3, 12, -9.8, -6.4, -6.2) + gr(-7.6, -1.6, -23, -17.4, -5) + gr(-15.4, -8.6, -23, -16.4, -5) + [(-5.75, 1.6, -12), (-5.75, 3.6, -15.2), (-2.6, 5.0, -12.5), (-5.75, 6.8, -12.5), (-2.6, 8.4, -12.5), (-2.6, .2, -12), (-5.75, -2.4, -12.5), (13.2, 12.4, -13), (15, 10.4, -13), (13.6, 11.2, -16.2), (3.6, 3, -11.5), (3.6, 9, -11.5)] + [(-13.2, -5 + (z + 16) * .3125 + 1.5, z) for z in np.arange(-15, 0, 1.3)]
_regua()      # daqui pra baixo tudo esta na medida do jogo: o predio ja abriu (regua.py)
CHAO[:] = [(-9, 8, -11.2, 0, 0, (.2, .16, .12)), (8, 19, -14.2, 0, 0, (.18, .11, .07)), (5, 8, -17.2, -11.2, 0, (.13, .13, .12)), (8, 19, -20.8, -14.2, 0, (.22, .2, .17)), (-70, 73, .15, 60, 0, (.05, .05, .055))]
KCH = {n_: _rg.leva("hotel", p_) for n_, p_ in KCH.items()}; TEL = _rg.leva("hotel", TEL); OX, _, OZ = _rg.leva("hotel", (OX, 1., OZ))
exec(open(f"{AQUI}/hot_folga.py").read())
_js.dump({"rampas": [[round(float(v), 3) for v in r] for r in RAMPAS], "chaves": KCH, "telefone": [float(v) for v in TEL], "orelhao": [OX, OZ]}, open(f"{SAI}/hotel_mapa.json", "w"))
# cada andar vira um lote separado, pra o jogo esconder o que nao se ve (e o reflexo do terreo nao enxergar o porao)
if "confere" in sys.argv: [chapa(a, b, c, d, 0., "granilite", passo=9) for a, b, c, d in ((-9.1, 8.1, -11.3, .15), (8.1, 19, -20.8, .15), (5.1, 8.1, -17.3, -11.3), (-34, 37, .15, 15))]
if "confere" not in sys.argv:
    _velho = dict(baldes); baldes.clear()
    for (g_, mt), (Vs, F, UV, _) in _velho.items():
        if g_ not in ("fixo", "fixo_v"): baldes[(g_, mt)] = [Vs, F, UV, _]; continue
        V = np.vstack(Vs); lot = {}
        for i, f in enumerate(F):
            c = V[f].mean(0); nv_ = "R" if c[2] > -.14 else "S" if c[1] < -.12 else "T" if c[1] < 4.3 else "1" if c[1] < 7.85 else "2" if c[1] < 11.35 else "3"; lot.setdefault((nv_, int(c[0] // (16 if nv_ == "R" else 11)), int(c[2] // 12)), []).append(i)
        for (n_, a, b), ids in lot.items():
            us = {}; fs = [[us.setdefault(q, len(us)) for q in F[i]] for i in ids]; baldes[(f"{g_}_{n_}_{a}_{b}", mt)] = [[V[list(us)]], fs, [UV[i] for i in ids], len(us)]
