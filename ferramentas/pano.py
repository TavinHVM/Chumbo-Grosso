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
def coberto(lado=1.75, n=58):
    """lencol jogado por cima de um busto em pedestal. origem no chao, no eixo do pedestal"""
    sc = bpy.context.scene
    def solido(o): o.modifiers.new("c", 'COLLISION'); o.collision.thickness_outer = .012; o.collision.cloth_friction = 12
    for p, e in (((0, -.02, 1.70), (.10, .125, .145)), ((0, 0, 1.52), (.07, .07, .12)), ((0, .01, 1.36), (.25, .13, .17))): bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1, location=p); o = bpy.context.object; o.scale = e; bpy.ops.object.transform_apply(scale=True); solido(o)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.36, depth=.1, location=(0, 0, 1.15)); solido(bpy.context.object); bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.27, depth=1.1, location=(0, 0, .6)); solido(bpy.context.object)
    V = [((i / n - .5) * lado, -(j / n - .5) * lado * .94, 1.90 + .01 * math.sin(i * .7) * math.cos(j * .5)) for j in range(n + 1) for i in range(n + 1)]; F = [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(n) for i in range(n)]
    me = bpy.data.meshes.new("p"); a = math.radians(17); me.from_pydata([(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z) for x, y, z in V], [], F); o = bpy.data.objects.new("p", me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    c = o.modifiers.new("c", 'CLOTH'); s = c.settings; s.quality = 10; s.mass = .25; s.tension_stiffness = s.compression_stiffness = 14; s.shear_stiffness = 5; s.bending_stiffness = .35; s.air_damping = 2; k = c.collision_settings; k.collision_quality = 4; k.distance_min = .008; k.use_self_collision = True; k.self_distance_min = .008
    sc.frame_start = 1; sc.frame_end = 100; c.point_cache.frame_end = 100
    for f in range(1, 101): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); a = np.array([v.co[:] for v in e.vertices]); return np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1), F, [((i / n) * lado, (j / n) * lado) for j in range(n + 1) for i in range(n + 1)]
def tela_obra(sem=0, larg=7.4, alt=2.7, passo=.07):
    """tela de fachada amarrada no andaime: presa em cima de vao em vao, com sobra pra fazer barriga, solta e rasgada embaixo, com vento"""
    r = np.random.default_rng(50 + sem); n, m = int(larg / passo), int(alt / passo); sobra = 1.10; fio = r.normal(0, 1, (n + 1, m + 1)); barra = np.convolve(r.normal(0, .10, n + 9), np.ones(5) / 5, "same")[4:n + 5] + r.normal(0, .03, n + 1)
    V, U = [], []
    for j in range(m + 1):
        for i in range(n + 1): x = larg * sobra * i / n; y = -(alt + (barra[i] if j == m else 0)) * j / m; V.append((x, y, 0.)); U.append((x, -y))
    corte = [(int(i), int(m * r.uniform(.25, .7))) for i in r.choice(np.arange(6, n - 6), 6, replace=False)]; dup = {}
    for ci, j0 in corte:   # rasgo: a linha se abre, cada lado com o seu ponto, e a beirada fica desfiada
        for j in range(j0 + 1, m + 1): a = j * (n + 1) + ci; x, y, z = V[a]; q = .018 * fio[ci, j]; V[a] = (x + q - .006, y, z); U[a] = (x + q, -y); dup[(ci, j)] = len(V); V.append((x + q + .006, y, z)); U.append((x + q, -y))
    idx = lambda i, j, dir_: dup.get((i, j), j * (n + 1) + i) if dir_ else j * (n + 1) + i
    F = [[idx(i, j, 1), idx(i, j + 1, 1), idx(i + 1, j + 1, 0), idx(i + 1, j, 0)] for j in range(m) for i in range(n)]; V = np.array(V); V[:, 0] = V[:, 0] / sobra - larg / 2; esq = V[:, 0].copy(); V[:, 2] = .10 * np.abs(np.sin((esq + larg / 2) / .92 * pi)) + .012 * np.sin(V[:, 1] * 9 + esq * 3)
    pr = {i: 1. for i in range(n + 1) if abs(((esq[i] + larg / 2) / .92) % 1 - .5) > .5 - .5 * passo / .92 or i in (0, n)}; pr[(m // 2) * (n + 1) + n] = 1.
    bpy.ops.object.effector_add(type="WIND", location=(1.0, 3, -1), rotation=(math.radians(74), 0, math.radians(24))); w = bpy.context.object.field; w.strength = 210; w.noise = 5; w.seed = 4 + sem; P = simula(V, F, [], pr, 84, parede=-3., semente=sem, rig=.8, massa=.3); u = np.unique(F); q = np.full(len(P), -1); q[u] = np.arange(len(u)); return P[u], q[np.array(F)], np.array(U)[u]
if __name__ == "__main__":
    D = {}; velho = AQUI + "/materia/panos.npz"
    if "busto" in sys.argv: D = dict(np.load(velho)); limpa(); P, F, U = coberto(); D["busto_v"], D["busto_f"], D["busto_u"] = P.astype(np.float32), np.array(F, np.int32), np.array(U, np.float32); print(P.min(0), P.max(0)); np.savez_compressed(velho, **D); sys.exit()
    if "tela" in sys.argv:
        D = dict(np.load(velho))
        for k in range(2): limpa(); P, F, U = tela_obra(k); D[f"tela{k}_v"], D[f"tela{k}_f"], D[f"tela{k}_u"] = P.astype(np.float32), np.array(F, np.int32), np.array(U, np.float32); print("tela", k, len(P), P.min(0).round(2), P.max(0).round(2), flush=True)
        np.savez_compressed(velho, **D); sys.exit()
    for nome, f, q in (("jaleco", jaleco, 3), ("avental", avental, 2)):
        for s in range(q): limpa(); P, F, U = f(s); D[f"{nome}{s}_v"], D[f"{nome}{s}_f"], D[f"{nome}{s}_u"] = P.astype(np.float32), np.array(F, np.int32), np.array(U, np.float32); print(nome, s, len(P), P.min(0).round(2), P.max(0).round(2), flush=True)
    np.savez_compressed(AQUI + "/materia/panos.npz", **D)
