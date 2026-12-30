# ---------------------------------------------------------------- planta da fase em numeros: colisao, vaos, e um mapa de chao e teto por andar (le ferramentas/medir_mapas.py)
from mathutils.bvhtree import BVHTree
from mathutils import Vector as Ve
from medir_mapas import ANDARES, PASSO_TETO
VS, FS, n = [], [], 0
for (g, mt), (Vs, F, UV, _) in baldes.items():
    if not g.startswith("fixo") or mt in ("folhagem", "carimbo", "planta", "vidro") or mt.startswith(("pixo", "fig_", "luz_", "tela_")): continue
    V = np.vstack(Vs); VS.append(V); FS += [[i + n for i in f] for f in F]; n += len(V)
arv = BVHTree.FromPolygons([tuple(v) for v in np.vstack(VS)], FS); andares = []
A_ = np.array([[q[0] - q[3] / 2, q[0] + q[3] / 2, q[2] - q[5] / 2, q[2] + q[5] / 2] for q in SOL if q[4] < 30 and max(q[3], q[5]) < 80]); ax0, ax1, az0, az1 = max(-60, A_[:, 0].min()), min(70, A_[:, 1].max()), max(-150, A_[:, 2].min()), min(95, A_[:, 3].max())
for nome, y in ANDARES[FASE]:
    X = np.arange(ax0, ax1, PASSO_TETO); Z = np.arange(az0, az1, PASSO_TETO); teto = np.full((len(Z), len(X)), 99., np.float32)
    for j, z in enumerate(Z):
        for i, x in enumerate(X):
            p, *_r = arv.ray_cast(Ve((x, y + 1.9, z)), Ve((0, 1, 0)), 40)
            if p is not None: teto[j, i] = p[1] - y
    andares.append((nome, y, teto.tolist()))
json.dump(dict(sol=SOL, cil=CIL, vaos=[[*map(float, p), *map(float, n_), *map(float, d), float(w), float(e)] for p, n_, d, w, e in PASSAGENS], janelas=JANELAS, x0=float(ax0), z0=float(az0), andares=andares, chao=AREA_CHAO), open(f"{SAI}/{FASE}_medida.json", "w")); print("medida", FASE, len(SOL), "solidos", len(PASSAGENS), "vaos")
