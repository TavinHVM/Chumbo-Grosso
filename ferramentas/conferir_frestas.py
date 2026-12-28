# ---------------------------------------------------------------- procura fresta: raio que sai de onde se anda, passa entre duas pecas e foge pro vazio
from mathutils.bvhtree import BVHTree
from mathutils import Vector as Ve
from collections import defaultdict
VS, FS, MT, n = [], [], [], 0
for (g, mt), (Vs, F, UV, _) in baldes.items():
    if not g.startswith("fixo") or mt in ("folhagem", "carimbo") or mt.startswith("pixo_"): continue
    V = np.vstack(Vs); VS.append(V); FS += [[i + n for i in f] for f in F]; MT += [mt] * len(F); n += len(V)
import re
PISOS = [tuple(float(v) for v in q) + (-.3 if FASE == "secretaria" else 0.,) for q in re.findall(r"^\s*piso\((-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+)", open(f"{AQUI}/../scripts/{'boteco' if FASE == 'bar' else FASE}.gd").read(), re.M)]
print("pisos do jogo", len(PISOS))
for c in PISOS or CHAO:   # o piso que o jogo desenha
    x0, x1, z0, z1, y = c[:5]; VS.append(np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], float)); FS.append([n, n + 1, n + 2, n + 3]); MT.append("CHAO"); n += 4
arv = BVHTree.FromPolygons([tuple(v) for v in np.vstack(VS)], FS); r = np.random.default_rng(5)
TODO = os.environ.get("RAIOS"); K = int(TODO or 3000); ol = list(OLHOS); r.shuffle(ol); ol = ol[:int(os.environ.get("OLHOS", 160))]; achou = defaultdict(lambda: [0, None, None, set()]); raios = 0
def preso(o): return any(abs(o[0] - q[0]) < q[3] / 2 + .05 and abs(o[1] - q[1]) < q[4] / 2 and abs(o[2] - q[2]) < q[5] / 2 + .05 for q in SOL)
for o in ol:
    o = tuple(float(q) for q in o); O = Ve(o); O.y = max(O.y, O.y)
    if preso(o) or (arv.find_nearest(O)[3] or 9) < .12: continue
    coberto = sum(arv.ray_cast(O, Ve((a, 1, b)).normalized(), 60)[0] is not None for a in (-.5, 0, .5) for b in (-.5, 0, .5)) >= 8
    D = r.normal(size=(K, 3)); D[:, 1] *= .45; D /= np.linalg.norm(D, axis=1)[:, None]
    for d in D:
        if d[1] > .02 and not (coberto and d[1] > .75): continue   # por cima do muro e pela janela o ceu aparece mesmo
        raios += 1; dv = Ve(d); p = arv.ray_cast(O, dv, 200)[0]
        if p is not None: continue
        # por onde escapou: o ponto do raio que passa mais rente de alguma peca, contando do fim pro comeco
        bom = None
        for t in np.arange(.4, 60, .12):
            q = O + dv * t; c = arv.find_nearest(q, .6)
            if c[0] is not None and (bom is None or c[3] < bom[0]): bom = (c[3], q, MT[c[2]])
        if bom is None: continue
        k = tuple(round(v * 2) / 2 for v in bom[1]); a = achou[k]; a[0] += 1; a[1] = o; a[2] = bom[1]; a[3].add(bom[2])
print("olhos", len(ol), "raios", raios, "fugiram", sum(a[0] for a in achou.values()))
for k, a in sorted(achou.items(), key=lambda q: -q[1][0])[:int(os.environ.get("QUANTAS", 45))]: print("%5d  fresta perto de (%.2f, %.2f, %.2f)  visto de (%.1f, %.1f, %.1f)  entre %s" % (a[0], *a[2], *a[1], ", ".join(sorted(a[3])[:5])))
