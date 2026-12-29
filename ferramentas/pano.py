"""python3.13 pano.py: pendura jaleco e avental de verdade (simulacao de tecido do Blender) e guarda a malha pronta em materia/panos.npz"""
import bpy, numpy as np, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); pi = math.pi
def limpa(): bpy.ops.wm.read_factory_settings(use_empty=True)
def simula(V, F, costura, preso, quadros=90, parede=-.012, rig=6., massa=.28, semente=0):
    """V em metros, x pro lado, y pra cima, z pra fora da parede. volta os vertices assentados"""
    sc = bpy.context.scene; me = bpy.data.meshes.new("p"); r = np.random.default_rng(semente); V = np.array(V, float); V = V + r.normal(0, .0015, V.shape); me.from_pydata([(x, -z, y) for x, y, z in V], costura, F); me.update(); o = bpy.data.objects.new("p", me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    g = o.vertex_groups.new(name="preso"); [g.add([i], w, 'REPLACE') for i, w in preso.items()]
    c = o.modifiers.new("c", 'CLOTH'); s = c.settings; s.quality = 10; s.mass = massa; s.tension_stiffness = s.compression_stiffness = 14; s.shear_stiffness = 6; s.bending_stiffness = rig * .1; s.tension_damping = s.compression_damping = 8; s.air_damping = 2.5; s.vertex_group_mass = "preso"; s.pin_stiffness = 1; s.use_sewing_springs = bool(costura); s.sewing_force_max = 12
    k = c.collision_settings; k.collision_quality = 4; k.distance_min = .006; k.use_self_collision = True; k.self_distance_min = .006
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, -parede, 0), rotation=(pi / 2, 0, 0)); w = bpy.context.object; w.modifiers.new("col", 'COLLISION'); w.collision.thickness_outer = .004
    sc.frame_start = 1; sc.frame_end = quadros; c.point_cache.frame_end = quadros
    for f in range(1, quadros + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); a = np.array([v.co[:] for v in e.vertices]); return np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)
def jaleco(sem=0, alt=1.02, n=44, m=30):
    """aberto na frente, gola e duas mangas. u vai da beira direita da frente, passa pelas costas e volta na beira esquerda"""
    V, F, U = [], [], []; T = np.linspace(-pi / 2 + .10, 3 * pi / 2 - .10, n)
    perf = [(-.035, .085, .075), (.0, .080, .070), (-.012, .13, .080), (-.045, .205, .085), (-.10, .235, .10)] + [(-.10 - (alt - .10) * k / m, .235 + .07 * (k / m), .10 + .03 * (k / m)) for k in range(1, m + 1)]
    for j, (y, a, b) in enumerate(perf):
        for i, t in enumerate(T): V.append((a * math.cos(t), y, .125 - b * math.sin(t))); U.append((i / (n - 1) * 1.5, -y))
    L = len(perf); F = [[j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1] for j in range(L - 1) for i in range(n - 1)]; cost = []; furo = set()
    for l in (1, -1):   # manga: tubo que nasce na cava e cai de lado, costurado no corpo
        q = 14; ba = len(V); dirx = math.sin(math.radians(24)) * l; R = 22
        for j in range(R):
            s = j / (R - 1); c = np.array([l * (.232 + .02 + s * .56 * abs(dirx)), -.085 - s * .56 * .91, .125]); ra = .072 - .016 * s
            for i in range(q): a = 2 * pi * i / q; V.append(tuple(c + ra * np.array([math.cos(a) * .91 * l, math.cos(a) * dirx * l * .9, math.sin(a)]))); U.append((i / q * .42, s * .56))
        F += [[ba + j * q + i, ba + j * q + (i + 1) % q, ba + (j + 1) * q + (i + 1) % q, ba + (j + 1) * q + i][::l] for j in range(R - 1) for i in range(q)]
        P = np.array(V[:L * n]); [cost.append((ba + i, int(np.argmin(((P - np.array(V[ba + i])) ** 2).sum(1))))) for i in range(q)]
    meio = n // 2; preso = {1 * n + i: 1. for i in range(meio - 2, meio + 3)}; preso.update({i: 1. for i in range(meio - 1, meio + 2)})
    P = simula(V, F, cost, preso, 110, semente=sem, rig=5); return P, F, U
def avental(sem=0, larg=.66, alt=1.08, n=26, m=34):
    """peitilho que alarga na cintura, alca no gancho e cordao solto"""
    V, U = [], []
    for j in range(m + 1):
        v = j / m; w = larg * (.46 if v < .22 else min(1, .46 + (v - .22) * 4.2))
        for i in range(n + 1): u = i / n - .5; V.append((u * w * .82, -.16 - alt * v, .05 + .035 * math.sin(i * .9 + sem) * (.3 + v))); U.append((u * w, alt * v))
    F = [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(m) for i in range(n)]
    preso = {0: 1., 1: .6, n: 1., n - 1: .6}; ini = np.array(V)
    P = simula(V, F, [], preso, 70, semente=sem, rig=7, massa=.45); return P, F, U
if __name__ == "__main__":
    D = {}
    for nome, f, q in (("jaleco", jaleco, 3), ("avental", avental, 2)):
        for s in range(q): limpa(); P, F, U = f(s); D[f"{nome}{s}_v"], D[f"{nome}{s}_f"], D[f"{nome}{s}_u"] = P.astype(np.float32), np.array(F, np.int32), np.array(U, np.float32); print(nome, s, len(P), P.min(0).round(2), P.max(0).round(2), flush=True)
    np.savez_compressed(AQUI + "/materia/panos.npz", **D)
