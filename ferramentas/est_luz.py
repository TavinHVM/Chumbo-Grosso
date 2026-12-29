# ---------------------------------------------------------------- luz: o que e "viva" o jogo calcula com sombra; o resto fica assado
SOLTOS = "estacao_pecas"
CHAO = [(-7, 7, -11, 0, 0, (.26, .2, .14)), (-14, -7, -11, 0, 0, (.18, .1, .06)), (7, 13.6, -8, 0, 0, (.26, .2, .14)), (-14.5, 31, -17, -11, 0, (.13, .125, .12)), (13.8, 31, -11, 3, 0, (.13, .125, .12)), (-60, 60, .4, 60, 0, (.05, .05, .055))]
# luz da rua entrando pelas janelas altas do saguao
lamp((0, 10.5, 11.5), "9fb8dc", 7.5, 27, True, w=1500, alvo=(0, 1.2, -5.5), angulo=21, atenua=.3, nevoa=1.5)
lamp((0, 4.75, -5.6), "ffd9a0", 3.2, 9, True, falha=.12)
for p in ((.25, 1.15, -8.0), (-2.9, 1.2, 6.2)): lamp(p, "ff8a35", 3.4, 6.5, True, fogo=1)
for x in (-5.5, 5.5): lamp((x, 2.85, -5.0), "ffc27a", 1.0, 5, gente=.7)
lamp((5.3, 5.0, -5.6), "ffd9a0", 1.6, 6, gente=.6)
lamp((-10.6, 2.36, -2.5), "ffd296", 3.0, 6.5, True); lamp((-10.4, 2.33, -8.2), "ffd296", 3.0, 6.5, True); lamp((-8.6, 1.15, -7.2), "ffcf86", .8, 2.6, gente=.6)
lamp((10.3, .75, -3.95), "ffa050", 1.5, 5, True, fogo=1); lamp((10.4, 2.6, -1.0), "7f9ed8", .5, 6, gente=.5)
# plataforma: fluorescente de um lado, noite do outro
for i, x in enumerate((-11.2, 1.5, 9.5, 19.6, 27.6)): lamp((x, HP - .42, -15.6), "d2e6dc", 3.4, 10, i != 3, tubo=1, falha=(.0, .3, .0, .0, .16)[i]) if i != 3 else lamp((x, HP - .42, -15.6), "d2e6dc", .4, 6, gente=.3)
for x in (-8.4, -.4): lamp((x, VH + .1, VZ), "ffd9a0", 1.5, 5.5, True, falha=.1 if x > -1 else 0)
tartaruga((18.7, 2.75, -11.17), 180, "ffb868", 1.7, 7); 
# armazem
for i, (x, z) in enumerate(((19.5, -7.2), (23.0, -6.4), (17.0, -.8), (22.6, -1.2))): lamp((x, 3.28, z), "ffca82", 6.5, 8, True, w=170, alvo=(x, 0, z), angulo=62)
lamp((24.0, 3.4, .6), "bcd4e0", 2.6, 6, gente=.5); lamp((28.4, 3.6, -4), "a9bcd8", 2.6, 7, gente=.35); lamp((16.2, 3.8, -5.2), "d8c9a4", 2.4, 7, gente=.35); lamp((26.4, 4.2, -9.2), "d8c9a4", 2.2, 6, gente=.35); lamp((22.0, 5.2, -4), "9fb0c8", 2.4, 6)
lamp((36.5, 8.2, -3.2), "9fb8dc", 7, 20, True, w=900, alvo=(24.5, 0, -4.4), angulo=17, atenua=.3, nevoa=2.2)
# praca: poste de sodio, poste frio e lua
lamp((-4.6, 5.65, 7.5), "ffb060", 16, 15, True, w=1500, alvo=(-4.6, 0, 6.6), angulo=62); lamp((12.0, 5.65, 9.2), "ffb060", 13, 14, True, w=1200, alvo=(11.6, 0, 8.0), angulo=62, falha=.12)
lamp((0, 3.2, 1.8), "ffd9a0", 1.4, 5.5, gente=.9); lamp((0, 11.0, 6.5), "ffe6b8", 5.0, 9, gente=0); lamp((-9, 4.2, 4), "ffb060", 1.6, 6, gente=.3); lamp((9.6, 4.2, 4), "9fb0d0", 1.6, 6, gente=.3)
gr = lambda x0, x1, z0, z1, p=1.1: [(x, y, z) for x in np.arange(x0, x1, p) for z in np.arange(z0, z1, p) for y in (.6, 1.6)]
OLHOS = gr(-6.5, 6.6, -10.5, -.4) + gr(-13.5, -7.6, -4.6, -.4) + gr(-13.5, -7.6, -10.5, -5.6) + gr(7.8, 13.2, -7.6, -.4) + gr(-14, 30.5, -16.5, -11.6) + gr(14.5, 30, -10.5, 2.5) + gr(-15, 13, 1, 13) + [(x, y, VZ) for x in np.arange(-13.8, 4.2, .7) for y in (.6, 1.6)]
