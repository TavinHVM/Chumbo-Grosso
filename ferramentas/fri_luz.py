# ---------------------------------------------------------------- luz do Frigorifico: viva = clima com sombra; o resto assado
F_, A_ = "d2e6dc", "ffd296"
_lamp = lamp
def lamp(p, cor, forca, alcance, viva=False, gente=.0, assa=2.6, **k):
    """a parte assada desta fase vale mais do que a que acende nos bonecos: comodo grande, parede longe"""
    if viva: _lamp(p, cor, forca, alcance, True, gente, **k)
    else: _lamp(p, cor, round(forca * assa, 2), alcance, False, round(gente / assa, 3), **k)
CHAO = [(-26, -12, -11, 0, 0, (.2, .19, .17)), (-12, -8, -11, 0, 0, (.2, .19, .17)), (-8, 11, -11, 0, 0, (.13, .125, .12)), (-26, -6, -28, -11, 0, (.2, .19, .17)), (-6, 13, -28, -11, 0, (.2, .19, .17)), (13, 26, -19, -11, 0, (.2, .22, .23)), (-6, 20.6, -32.5, -28, 0, (.2, .2, .2)), (-26, -6, -46, -28, 0, (.12, .115, .1)), (-5, 20, -50, -32.5, 0, (.3, .34, .36)), (20.6, 26.2, -50, -28, 0, (.13, .125, .12)), (-70, 70, .3, 70, 0, (.05, .05, .055))]
# patio: poste de sodio, holofote do letreiro, luz da doca vazando
for x, z, p in ((-4.6, 6.2, 1), (9.6, 20.6, -1), (20.4, 14.8, 1), (-7.4, 29.2, 1)): lamp((x, 5.65, z + p * 1.75), "ffb060", 21, 18, True, w=2200, alvo=(x, 0, z + p * 2.0), angulo=64, falha=.1 if x > 15 else 0)
lamp((-14.6, 5.65, 13.95), "ffb060", 9, 14, gente=.5); lamp((1.0, 7.6, -5.2), "ffdca8", 5.0, 14, gente=.3); lamp((-19, 4.6, 4.4), "ffca82", 13, 13, True, w=1100, alvo=(-19, .8, 1.4), angulo=50); lamp((-19, 2.6, 1.6), "ffd9a0", 1.8, 6, gente=.7); lamp((GX, 2.2, GZ), "ffcf86", 2.2, 5.5, True); lamp((20.0, 4.4, 1.4), "ffc27a", 2.2, 7, gente=.7); lamp((14.8, 4.4, 1.6), "ffc27a", 1.6, 6, gente=.4)
lamp((26.4, 3.6, 22.0), F_, 2.4, 9, gente=.8); lamp((0, 3.4, 27.0), "7f9ed8", 2.0, 12, gente=.6); lamp((-8, 4.4, 24), "7f9ed8", 1.6, 12, gente=.6); lamp((-22, 4, 24), "7f9ed8", 1.6, 13, gente=.5); lamp((-3.3, 4.1, 13.4), "ff5a30", 1.0, 5, gente=.5)
lamp((-7.3, 1.25, 11.2), "ffe6b8", 9, 26, True, w=700, alvo=(-3.4, .9, 26), angulo=21, atenua=.5, nevoa=3.0); lamp((8, 5.0, 8), "9fb0d0", 2.4, 14, gente=.5); lamp((20, 4.6, 30), "7f9ed8", 1.6, 12, gente=.5)
# vestiario, higiene, embalagem
lamp((-22.4, HV - .3, -5.0), F_, 2.5, 9, True, tubo=1); lamp((-13.8, HV - .3, -5.6), F_, 2.6, 8.5, True, tubo=1, falha=.25); lamp((-19, 2.8, -9.4), F_, 1.0, 6, gente=.7); lamp((-28.2, 2.25, -6.4), "ffcf86", 2.6, 6, True)
lamp((-9.85, HB - .28, -7.4), F_, 3.0, 8, True, tubo=1); lamp((-9.85, 2.6, -2.4), F_, .9, 5, gente=.7)
lamp((-3.4, HC - .64, -5.4), F_, 3.6, 10.5, True, tubo=1); lamp((1.6, HC - .7, -5.6), F_, 2.4, 8, gente=.8); lamp((7.6, 3.0, -6.2), "ffd296", 1.6, 7, gente=.8)
lamp((-17.8, 2.9, -3.2), F_, 1.6, 7, gente=.5); lamp((-17.6, 2.9, -7.6), F_, 1.2, 6, gente=.5)
# desossa: clinica, branca, com um canto roxo
for x, z in ((-21.4, -15.0), (-10.6, -15.0), (-15.4, -21.3)): lamp((x, 3.36, z), F_, 1.9, 13, True, tubo=1, falha=.0 if x < -12 else .18)
lamp((-16.4, 2.7, -14.4), F_, 2.0, 9, gente=.9); lamp((-10.0, 2.7, -21.4), F_, 2.2, 9, gente=.9); lamp((-22.4, 3.2, -24.4), F_, 1.6, 8, gente=.8); lamp((-15.9, 3.2, -27.2), "8fa8ff", 1.3, 5, gente=.7)
# galpao: luar pela telha, escritorio aceso la em cima, lampada baixa em cada curva do trilho
lamp((3.4, 7.3, -15.5), "9fb8dc", 6.5, 13, True, w=900, alvo=(1.8, 0, -18.8), angulo=30, atenua=.3, nevoa=2.4); lamp((3.4, 6.9, -24.0), "9fb8dc", 4.5, 11, True, w=600, alvo=(4.4, 0, -22.8), angulo=30, atenua=.3, nevoa=2.4)
for x, z in ((-3.4, -14.2), (9.8, -25.6)): lamp((x, 4.2, z), "ffca82", 5.5, 10, True, w=170, alvo=(x, 0, z), angulo=62)
lamp((7.0, 2.6, -14.6), "ffb060", 1.4, 5, gente=.9); lamp((-3.6, 3.4, -24.6), F_, 1.6, 8, gente=.9); lamp((11.0, 3.4, -18.0), F_, 1.5, 8, gente=.9); lamp((3.4, 3.6, -20), "9fb0c8", 1.4, 9, gente=.9); lamp((3.6, 5.2, -12.4), "ffd296", 1.2, 6, gente=.8)
# camara 1
lamp((17.1, 2.95, -15.0), "bcd6e8", 2.8, 9, True, tubo=1); lamp((23.0, 2.6, -15.2), "9fb8dc", 1.0, 6, gente=.7)
# antecamara: fluorescente falhando, vermelho em cima da porta 3
lamp((-3.2, HG - .24, -30.1), F_, 2.0, 9, True, tubo=1); lamp((8.0, HG - .24, -30.1), F_, 2.2, 9, True, tubo=1, falha=.3); lamp((18.8, HG - .3, -30.1), F_, 1.5, 7, gente=.8, assa=1); lamp((7.8, 2.9, -31.5), "ff3020", 1.5, 4.5, gente=1.0); lamp((2.8, 2.9, -30.1), F_, .9, 6, gente=.8, assa=1); lamp((13.8, 2.9, -30.1), F_, .8, 6, gente=.8, assa=1)
# maquinas
for x, z, v in ((-20.0, -32.4, 0), (-10.0, -34.0, 1), (-10.0, -41.0, 0), (-20.4, -43.6, 1)): lamp((x, 3.25, z), A_, 9.0 if v else 4.0, 12 if v else 9, bool(v), **(dict(w=520, alvo=(x, 0, z), angulo=66) if v else dict(gente=.9)))
lamp((-8.4, 3.0, -35.4), "ffd9a0", 2.4, 5.5, gente=.6); lamp((-16, 3.4, -37.6), A_, 2.6, 9, gente=.6); lamp((-24.0, 1.9, -29.6), "7fd09a", .5, 3, gente=.5)
# camara 3: azul em tudo, amarelo so na mesa
lamp((-1.2, HK - .64, -41.0), "a4cbee", 2.4, 12, True, tubo=1); lamp((6.9, HK - .64, -46.0), "a4cbee", 2.4, 12, True, tubo=1, falha=.2); lamp((16.4, 2.25, -37.0), "ffca82", 5.0, 9, True, w=190, alvo=(16.4, 0, -37.0), angulo=64)
for x, z in ((2.2, -36.0), (10.6, -41.2), (17.4, -45.6), (-2.6, -47.0)): lamp((x, 3.2, z), "9cc0e0", 1.8, 9, gente=.8, assa=1)
lamp((16.4, 1.9, -37.0), "ffca82", .9, 4.5, gente=.9); lamp((9.0, 3.0, -35.0), "9cc0e0", 1.2, 7, gente=.8, assa=1)
# escada, escritorio, doca
tartaruga((25.96, 2.9, -41.6), 270, A_, 1.5, 7); tartaruga((25.96, 5.6, -36.0), 270, A_, 1.2, 6)
lamp((22.4, 3.05, -43.0), A_, 6.0, 10, True, w=420, alvo=(22.4, 0, -43.0), angulo=64); lamp((23.2, 6.4, -31.0), A_, 5.0, 9, True, w=380, alvo=(23.2, 4, -31.0), angulo=64); lamp((23.4, 2.6, -30.4), F_, .9, 5, gente=.7)
lamp((21.6, 6.25, -19.4), "ffcf86", 6.5, 9, True, w=190, alvo=(21.6, 4, -19.4), angulo=68); lamp((19.6, 6.8, -24.6), "ffe2b0", 2.4, 8, True); lamp((19.6, 6.8, -14.4), "ffe2b0", 1.8, 8, gente=1.0); lamp((24.6, 6.2, -19.4), "ffcf86", .9, 5, gente=.8)
lamp((17.2, 4.0, -5.2), "ffca82", 9.0, 11, True, w=600, alvo=(17.2, 1.1, -5.2), angulo=58, nevoa=2.0); lamp((15.0, 5.4, -8.0), F_, 1.6, 9, gente=.9); lamp((20.6, 5.4, -3.0), F_, 1.8, 9, gente=.9); lamp((23.4, 5.6, -8.4), F_, 1.2, 7, gente=.8)
gr = lambda x0, x1, z0, z1, y0=0, p=1.3: [(x, y0 + y, z) for x in np.arange(x0, x1, p) for z in np.arange(z0, z1, p) for y in (.6, 1.6)]
OLHOS = gr(-25.5, -12.5, -10.5, -.4) + gr(-11.3, -8.3, -10.5, -.4) + gr(-7.3, 10.8, -10.5, -.4) + gr(-25.5, -6.4, -27.5, -11.8) + gr(-5.3, 12.6, -27.5, -11.8) + gr(13.8, 25.8, -18.5, -11.8) + gr(-5.3, 20.2, -31.6, -28.8) + gr(-25.5, -6.6, -45.5, -28.8) + gr(-4.5, 19.6, -49.5, -33) + gr(21, 25.8, -49.5, -28.8) + gr(13.8, 25.8, -27.5, -11.8, 4) + gr(12, 25.8, -10.5, -.4, 1.1) + gr(-29, 29, 1, 35, 0, 2.2)
json.dump({"metal": METAL, "volta": [[round(float(a), 3), round(float(b), 3)] for a, b in VOLTA_T], "trilho_y": YT}, open(f"{SAI}/frigorifico_extra.json", "w"))
