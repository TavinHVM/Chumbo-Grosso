# ---------------------------------------------------------------- luz da Secretaria
CHAO = [(-60, 60, 4.6, 80, -.3, (.05, .05, .055))]
lamp((0, 6.3, -3.4), "ffdca4", 4.2, 12, True); lamp((-3.6, 7.6, -8.4), "ffe2b0", 5.0, 9, True, w=360, alvo=(-8.8, 5.2, -8.4), angulo=46, nevoa=1.0); lamp((6.6, 3.8, -2), "ffb868", 1.0, 5, gente=.6)
lamp((0, 3.0, 4.0), "8fb0e8", 6.0, 13, True, w=600, alvo=(0, 0, -5), angulo=40, nevoa=2.0); [lamp((x, 1.7, -5.2), "ffd9a0", .9, 4, gente=.6) for x in (-2.15, 2.15)]
for z, v in ((-3, 1), (-9, 0), (-16, 1), (-20, 1)): lamp((14.5, 3.7, z), "d8ecdf", 2.8 if v else .5, 9, z in (-3, -16), gente=.7, **({"falha": .25} if z == -16 else {}))
for x, z in ((-14, -24), (-4, -16), (6, -32), (6, -16), (-4, -32)): lamp((x, 7.9, z), "d8ecdf", 2.6, 9.5, (x, z) in ((-14, -24), (6, -16), (-4, -32)), gente=.7, **({"falha": .3} if x == -14 else {}))
for z in (-31, -21): lamp((-23.5, 8.0, z), "8fb0e8", 7.0, 16, True, w=700, alvo=(-13, 4.2, z), angulo=38, nevoa=2.2)
for x, z in ((-14, -33), (-15, -15), (2, -24)): lamp((x, 7.6, z), "8fa8d8", 1.0, 9, gente=.4)
lamp((16, 7.8, -18), "ffe0b0", 2.8, 8, True); lamp((18.8, 5.6, -12.9), "5fd08a", .8, 3, gente=.6); lamp((18.8, 5.3, -17.6), "ffb060", 1.0, 3, gente=.6)
lamp((16, 2.8, -26), "d8ecdf", 2.4, 8, True, falha=.1); lamp((16, 7.2, -31), "d8ecdf", 1.6, 7, gente=.7); lamp((16, -1.6, -33.5), "ffb060", 1.8, 7, gente=.7); lamp((14, -1.9, -26), "ffb060", 1.6, 6, True)
# subsolo
lamp((13.4, HS + 1.6, -18.8), "ffcf86", 1.6, 5, True); lamp((10.5, HS + 3.2, -20), "ffd8a0", 2.0, 8, gente=.7); lamp((10.6, HS + 3.0, -16.0), "ffd8a0", 1.8, 6, True)
for x, v in ((-16, 1), (-8.5, 0), (-1, 1), (4, 1)): lamp((x, HT - .3, -22), "cfe4d8", 2.6 if v else .6, 9, x in (-16, -1), gente=.7, **({"falha": .22} if x == -1 else {}))
for x in (-17, -8, 1): lamp((x, HT - .4, -29), "ffb868", 1.5, 7, gente=.5)
for x in (-16, -10, -4.35, 2): lamp((x, HT - .3, -16), "ffb868", 1.3, 6, gente=.6)
lamp((-4.4, HS + 2.9, -8.4), "ffcf86", 2.4, 8, True, falha=.06); lamp((AX, HS + .3, AZ), "6f9fd8", 1.8, 4, gente=.8); lamp((-10, HS + 2.6, -8), "ffb060", 1.0, 5, gente=.5)
gr = lambda x0, x1, z0, z1, y=0, p=1.2: [(x, y + a, z) for x in np.arange(x0, x1, p) for z in np.arange(z0, z1, p) for a in (.6, 1.6)]
OLHOS = gr(-8, 8, -11, 0) + gr(10, 19, -21, -.6) + gr(-19, 11, -35, -12.8, H1, 1.5) + gr(13, 19, -23, -13, H1) + gr(13, 19, -27, -24.6, 0) + gr(7, 19, -23, -15, HS) + gr(-19, 5, -23, -21, HS) + gr(-11, 1, -11, -5, HS)
