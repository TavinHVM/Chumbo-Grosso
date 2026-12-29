# ---------------------------------------------------------------- olha o cenario de onde se anda e reclama de face virada do avesso
from mathutils.bvhtree import BVHTree
from mathutils import Vector as Ve
from collections import Counter
VS, FS, MT, n = [], [], [], 0
for (g, mt), (Vs, F, UV, _) in baldes.items():
    if not g.startswith("fixo") or mt in ("vidro", "vidro_carro", "folhagem", "carimbo"): continue
    V = np.vstack(Vs); VS.append(V); FS += [[i + n for i in f] for f in F]; MT += [mt] * len(F); n += len(V)
arv = BVHTree.FromPolygons([tuple(v) for v in np.vstack(VS)], FS); r = np.random.default_rng(3); D = r.normal(size=(260, 3)); D[:, 1] *= .6; D /= np.linalg.norm(D, axis=1)[:, None]; ruim, tot = Counter(), 0
def preso(o): return any(abs(o[0] - q[0]) < q[3] / 2 + .05 and abs(o[1] - q[1]) < q[4] / 2 and abs(o[2] - q[2]) < q[5] / 2 + .05 for q in SOL)
for o in OLHOS:
    if preso(o): continue
    if arv.find_nearest(Ve(o))[3] is not None and arv.find_nearest(Ve(o))[3] < .12: continue
    dentro = 0; ac = []
    for d in D:
        p, nn, i, dist = arv.ray_cast(Ve(o), Ve(d), 40)
        if p is None: continue
        tot += 1
        if nn.dot(Ve(d)) > 1e-4 and any(MT[k] == MT[i] and n2.dot(Ve(d)) < 0 for _, n2, k, _ in arv.find_nearest_range(p, 2e-3)): continue   # folha de dois lados
        if nn.dot(Ve(d)) > 1e-4: ac.append((MT[i], tuple(round(q * 2) / 2 for q in p))); dentro += 1
    if dentro < len(D) * .6: ruim.update(ac)   # mais que isso e porque o olho nasceu dentro de um movel
print("raios", tot, "no avesso", sum(ruim.values()))
for k, v in ruim.most_common(40): print(v, *k)
