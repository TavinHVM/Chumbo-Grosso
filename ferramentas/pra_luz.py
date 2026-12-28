# ---------------------------------------------------------------- luz da praca
SOLTOS = "praca_pecas"
CHAO = [(-60, 60, -42, 86, 0, (.05, .05, .055)), (45, 59, -9, 15, 0, (.1, .09, .08))]
for x, y, z in POSTES: lamp((x, y + .1, z), "ffd0a0", 5.5, 13, True, w=420, alvo=(x, 0, z), angulo=74, atenua=.7, nevoa=1.0, poste=1)
lamp((KX, 3.5, KZ), "ffcf90", 5.0, 9, True, w=360, alvo=(KX, 0, KZ), angulo=68, coreto=1)
q_ = loc(CX, CZ, 215); lamp(q_(.2, 2.2, .2), "ffd296", 2.4, 5, True, falha=.1)
lamp((0, 5.6, -24.0), "fff0d0", 8, 15, True, w=650, alvo=(0, 1.2, -29.5), angulo=50, atenua=.5, nevoa=1.6); lamp((-8.6, .6, -38.5), "ff9a5a", 9, 14, True, w=420, alvo=(1, 6.5, -35.5), angulo=40, bicho=1); lamp((8.6, .6, -38.5), "8fb4ff", 7, 14, True, w=360, alvo=(0, 6.5, -35.5), angulo=40, bicho=1)
# avenida: sodio dos dois lados
for x, z in ((-8.6, 50), (-8.6, 64), (-8.6, 78), (8.6, 57), (8.6, 71)): lamp((x * 1.44, 5.7, z + 1.7), "ffb060", 14, 14, True, w=1300, alvo=(x * 1.1, 0, z + 1.4), angulo=62, falha=.14 if z == 64 else 0)
lamp((0, 8.0, 54), "f3dfae", 1.4, 6, gente=.4); lamp((0, 11, -39.5), "bfe6ff", 2.0, 9, gente=.3); lamp((-15, 6.8, -38), "ffd9a0", 1.2, 6, gente=.6)
# quarto
lamp((19.6, 2.6, 75.8), "ffcf8c", 1.6, 5.5, True); lamp((18.3, 1.25, 72.6), "ffb868", 1.3, 3.4, gente=.8); lamp((15.6, 1.9, 77.8), "7f9ed8", .8, 4, gente=.5)
# Alencastro
lamp((49.4, 2.75, 3.6), "ffe0b0", 2.6, 8, True); lamp((48.4, 1.6, -.9), "ffc27a", .9, 3.4, gente=.7); lamp((53.8, 2.7, 2.0), "ffd296", 1.4, 6, gente=.7)
for k in range(3): lamp((56.0, k * AH + AH / 2 + 2.6, 14.4), "ffe0b0", 1.9, 6.5, k == 1, gente=.8)
for k in (1, 2):
    for z in (-5.4, 1.2, 7.0): lamp(((KX0 + KX1) / 2, k * AH + 2.8, z), "ffd8a0", 1.5, 5.5, z == 1.2, gente=.7)
lamp((48.9, AH + 1.8, -4.1), "dcefff", 2.4, 5.5, True); lamp((48.6, AH + 1.7, 4.4), "ff7a50", 2.0, 6, True); lamp((50.6, AH + 1.4, 7.0), "ffb060", .8, 4, gente=.6)
lamp((49.2, 2 * AH + 2.8, -4.4), "d8ecdf", 2.8, 8, True, tubo=1, falha=.2); lamp((48.8, 2 * AH + 2.8, 4.6), "d8ecdf", 2.6, 8, True, tubo=1); lamp((46.6, 2 * AH + 1.2, 1.6), "9fb8d8", 1.2, 4, gente=.8)
lamp((55.6, TY + 2.2, 8.4), "ffcf8c", 1.8, 7, True); lamp((56.4, TY + 2.4, -5.0), "ffcf8c", 1.6, 5, True, falha=.08); lamp((49, TY + 4, 2), "8fa8d8", 1.6, 12, gente=.5)
# gabinete
lamp((-1.8, GYY + 2.5, SZ - 4.2), "ffd9a0", 2.2, 7, True); lamp((-2.7, GYY + 1.2, SZ - 6.0), "ffb868", 1.0, 3.2, gente=.8)
# noite azulada na praca toda, so no assado
for x, z in ((0, 0), (-22, 0), (22, 0), (0, 22), (0, -20), (0, 60)): lamp((x, 16, z), "8fa8d8", 15, 38, gente=0)
gr = lambda x0, x1, z0, z1, y=0, p=1.6: [(x, y + a, z) for x in np.arange(x0, x1, p) for z in np.arange(z0, z1, p) for a in (.6, 1.6)]
OLHOS = [p for p in gr(-41, 41, -37, 42, 0, 2.6) if math.hypot(p[0], p[2]) < 39] + gr(-13, 13, 44, 82, 0, 2.2) + gr(15.6, 21, 72.6, 79.6, 0, 1.0) + gr(45.8, 52, -2, 14.4) + gr(45.8, 52, -8.4, 14, AH, 1.2) + gr(45.8, 52, -8.4, 14, 2 * AH, 1.2) + gr(53, 55, -8, 8.6, AH, 1.1) + gr(53, 55, -8, 8.6, 2 * AH, 1.1) + gr(46, 58, -8, 8, TY, 1.6) + gr(-7.4, 4, SZ - 7.6, SZ - .8, GYY, 1.0) + gr(-19.4, -5, SZ + .8, SZ + 3.4, 7.7, 1.2)

lamp((44.2, 2.7, 4.0), "ffe0b0", 4.5, 9, True, w=500, alvo=(43.4, 0, 4.0), angulo=70); lamp((40, 9, 4), "8fa8d8", 5, 18, gente=.3); lamp((-15.6, 6.6, SZ + 5), "ffe6b8", 5, 12, gente=.5)
