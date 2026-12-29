CHAO = [(-8.2, 8.2, -10.6, 6.2, 0, (.16, .07, .05)), (-60, 60, 6.2, 60, 0, (.05, .05, .055))]; SOLTOS = "pecas"
for p in ((-4.2, 3.06, .6), (.2, 3.06, -2.2)): lamp(p, "cfe6da", 4.4, 10, True, w=170)
lamp((4.5, 1.98, 2.2), "ffc877", 11, 7, True, w=200, alvo=(4.5, 0, 2.2), angulo=58)
lamp((-6.4, 5.5, 9.95), "ffb060", 16, 15, True, w=1500, alvo=(-6.4, 0, 9.95), angulo=60)
# arandela no beco: sem ela o beco era um buraco preto
gira("lata_verde", [(.02, 0), (.03, .03), (.09, .05), (.17, -.02), (.165, -.03), (.08, .03), (0, .03)], (-15.72, 3.12, -2.6), 20); tubo("lata_verde", [(-16.1, 2.95, -2.6), (-15.98, 3.22, -2.6), (-15.8, 3.26, -2.6), (-15.72, 3.14, -2.6)], .012, 7, suaviza=5); por("luz_lampada", esfera(.045, 10, 7), (-15.72, 3.06, -2.6)); lamp((-15.66, 2.96, -2.6), "ffb878", 3.4, 8, True, w=70, falha=.12)
# o muro do outro lado da rua sumia no preto: refletor de lata em cima do recado
for x_, f_ in ((-5.25, 190.), (5.3, 170.)):
    y_ = 3.3 if x_ < 0 else 4.0; gira("lata_verde", [(.02, 0), (.03, .03), (.09, .05), (.19, -.03), (.185, -.04), (.08, .03), (0, .03)], (x_, y_ + .12, 15.12), 20); tubo("lata_verde", [(x_, y_ - .12, 15.68), (x_, y_ + .24, 15.6), (x_, y_ + .36, 15.3), (x_, y_ + .16, 15.12)], .013, 7, suaviza=5); por("luz_lampada", esfera(.05, 10, 7), (x_, y_ + .05, 15.12)); lamp((x_, y_ - .08, 15.0), "ffb060", 2.2, 9, gente=.7, w=f_)
lamp((5.9, 2.4, -8.6), "ffb060", 1.6, 4.5, True, w=22)
OLHOS = [(x, y, z) for x in np.arange(-7.4, 7.6, .8) for z in np.arange(-5, 15, .8) for y in (.5, 1.6)] + [(x, y, z) for x in (4.8, 5.9, 7.0) for z in np.arange(-10, -6.2, .6) for y in (.5, 1.6)]
