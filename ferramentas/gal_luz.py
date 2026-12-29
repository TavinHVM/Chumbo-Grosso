# ---------------------------------------------------------------- luz da galeria
CHAO = []
lamp((0, 8.4, .2), "9fb8dc", 9, 14, True, w=700, alvo=(0, 0, -.6), angulo=16, atenua=.3, nevoa=3.0)
for z, v in ((-7, 1), (-19, 1)): lamp((1.9, 2.1, z), "ffb868", 1.5, 6.5, z == -7, gente=.7)
lamp((0, 2.4, -13), "8fa8d8", 1.6, 8, gente=.4)
for z in (-31, -46.5, -58.5): lamp((1.4, 3.2, z), "ff4a30", 1.7, 9, z == -46.5, gente=.6, falha=.3)
lamp((-3, 2.8, -38), "8fa8d8", 1.5, 10, gente=.5); lamp((-3, 2.8, -52), "8fa8d8", 1.6, 10, gente=.4); lamp((3.6, 2.4, -54), "ffd296", 2.0, 6, gente=.8)
lamp((12.4, 3.4, -57.6), "ffd296", 3.4, 9, True); lamp((8, 3.6, -50), "ffb868", 1.4, 8, gente=.7); lamp((25.5, 5.2, -49.5), "9fb8dc", 7, 14, True, w=520, alvo=(18, 0, -49.5), angulo=34, nevoa=2.4)
# salao: um facho so, de cima
lamp((SX, 7.9, SZ_), "b8cce8", 16, 16, True, w=1900, alvo=(SX, -1, SZ_), angulo=44, atenua=.35, nevoa=2.6); lamp((SX, 3.4, SZ_), "8fa8d8", 4.5, 16, gente=.6); lamp((SX, 2.2, -69.4), "ffd296", 1.6, 6, True)
for n_, (x, z, ry) in COMP.items(): q = loc(x, z, ry); lamp(q(0, 3.0, 1.0), "ffb868", 1.5, 5, gente=.7)
tartaruga((1.56, 1.55, -90.5), 270, "ffb868", 1.5, 5); tartaruga((-1.57, 1.2, -97.4), 90, "ff8a50", 1.0, 4)
lamp((0, 1.9, -95), "ff6a40", 1.4, 6, gente=.8)
for x in (-6, 6):
    for z in (-105, -115, -125):
        if (x, z) not in ((6, -115), (-6, -125)): lamp((x, 4.3, z), "ffd296", 4.0, 10, True, falha=.1 if z == -115 else 0)
for z in (-125.8, -118.8, -111.8, -104.8): lamp((17, 7.5, z), "8fb0e8", 6, 20, z == -111.8, w=560, alvo=(-4, -1, z - 2), angulo=18, nevoa=2.4) if z == -111.8 else lamp((12, 5.2, z), "8fb0e8", 1.2, 9, gente=.4)
lamp((0, -1.6, -115), "4f7fb0", 1.6, 14, gente=0); lamp((0, 2.4, -135), "ffb868", 2.6, 8, gente=.7); lamp((0, 3.4, -158), "9fb8dc", 6, 14, True, w=500, alvo=(0, 0, -146), angulo=26, nevoa=2.6); lamp((0, 9, -166), "8fa8d8", 4, 24, gente=0)
lamp((-1.2, 2.0, -149.4), "ffd9a8", 1.6, 5, True); lamp((0, 2.2, -143), "8fa8d8", 1.6, 8, gente=.6)
for x in (-9, 9): lamp((x, 5.6, -115), "ffd9b0", 2.4, 16, gente=.5)
gr = lambda x0, x1, z0, z1, y=0, p=1.2: [(x, y + a, z) for x in np.arange(x0, x1, p) for z in np.arange(z0, z1, p) for a in (.6, 1.5)]
OLHOS = gr(-1.6, 1.7, -27, 1.5) + gr(-3.4, 3.5, -65, -29) + gr(5, 20, -63, -47) + [p for p in gr(-9, 9, -88, -70, 0) if math.hypot(p[0], p[2] + 79) < 9.6] + gr(-1, 1.2, -98, -91) + gr(-12, 12, -130, -100, 0, 1.6) + gr(-1.6, 1.7, -146.8, -132)
