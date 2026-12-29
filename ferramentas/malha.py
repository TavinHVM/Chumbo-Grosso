"""Caixa de ferramentas de modelagem do cenario. Tudo em coordenadas do jogo (Y pra cima, metros).
Cada peca vira (V, F, UV) e cai num balde por material; no fim o Blender junta, assa a luz e exporta."""
import math, functools
import numpy as np
import bpy, bmesh
from mathutils import Vector

FONTES = ""
DIVIDE = False   # quadricular parede era pra luz por vertice; agora a luz mora numa textura
baldes = {}

def rot(rx=0, ry=0, rz=0):
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Y @ X @ Z

# ------------------------------------------------ formas

def _bm(bm):
    bm.verts.ensure_lookup_table()
    V = np.array([v.co[:] for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]
    bm.free(); return V, F, None

@functools.lru_cache(None)
def caixa(x, y, z, ch=.012, seg=1):
    """bloco com quina quebrada; ch e o tamanho do chanfro"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * x, v.co.y * y, v.co.z * z))
    ch = min(ch, min(x, y, z) * .48)
    if ch > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=ch, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    bm.verts.index_update(); return _bm(bm)

def torno(perfil, n=24, ang=360., ini=0., tampa=True):
    """gira um perfil [(raio, altura)] em volta do eixo Y"""
    P = np.array(perfil, float); m = len(P); volta = ang >= 359.9; k = n if volta else n + 1
    th = np.radians(ini) + np.radians(ang) * np.arange(k) / n
    V = np.stack([np.outer(P[:, 0], np.sin(th)), np.repeat(P[:, 1:2], k, 1), np.outer(P[:, 0], np.cos(th))], -1).reshape(-1, 3)
    comp = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); rm = max(P[:, 0].max(), 1e-4)
    F, UV = [], []
    for i in range(m - 1):
        for j in range(n):
            a, b = i * k + j, i * k + (j + 1) % k; c, d = a + k, b + k
            u0, u1 = rm * math.radians(ang) * j / n, rm * math.radians(ang) * (j + 1) / n
            f, uv = [a, b, d, c], [(u0, comp[i]), (u1, comp[i]), (u1, comp[i + 1]), (u0, comp[i + 1])]
            if P[i, 0] < 1e-5: f, uv = [a, d, c], [uv[0], uv[2], uv[3]]
            elif P[i + 1, 0] < 1e-5: f, uv = [a, b, d], [uv[0], uv[1], uv[2]]
            F.append(f); UV.append(uv)
    if tampa and volta:
        for i, s in ((0, -1), (m - 1, 1)):
            if P[i, 0] > 1e-5:
                f = [i * k + j for j in range(n)]; f = f[::-1] if s < 0 else f
                F.append(f); UV.append([(V[q][0], V[q][2]) for q in f])
    return V, F, UV

def _quadros(P, fechado):
    n = len(P); T = np.zeros_like(P)
    for i in range(n):
        a = P[i - 1] if (i or fechado) else P[i]; b = P[(i + 1) % n] if (i < n - 1 or fechado) else P[i]
        T[i] = (b - a) / max(np.linalg.norm(b - a), 1e-9)
    up = np.array([0, 1., 0]) if abs(T[0][1]) < .9 else np.array([1., 0, 0])
    N = np.zeros_like(P); N[0] = up - T[0] * (up @ T[0]); N[0] /= np.linalg.norm(N[0])
    for i in range(1, n):
        v = N[i - 1] - T[i] * (N[i - 1] @ T[i]); N[i] = v / max(np.linalg.norm(v), 1e-9)
    return T, N, np.cross(T, N)

def cano(pts, r, n=8, fechado=False):
    P = np.array(pts, float); R = np.atleast_1d(np.asarray(r, float)); R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R) if len(R) > 1 else np.full(len(P), R[0]); T, N, B = _quadros(P, fechado)
    th = 2 * np.pi * np.arange(n) / n
    V = (P[:, None] + R[:, None, None] * (np.cos(th)[None, :, None] * N[:, None] + np.sin(th)[None, :, None] * B[:, None])).reshape(-1, 3)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); F, UV = [], []; m = len(P)
    for i in range(m if fechado else m - 1):
        i2 = (i + 1) % m; s2 = s[i + 1] if i + 1 < m else s[-1] + np.linalg.norm(P[0] - P[-1])
        for j in range(n):
            j2 = (j + 1) % n; w = 2 * np.pi * R[i] / n
            F.append([i * n + j, i * n + j2, i2 * n + j2, i2 * n + j]); UV.append([(w * j, s[i]), (w * (j + 1), s[i]), (w * (j + 1), s2), (w * j, s2)])
    if not fechado:
        F.append(list(range(n))[::-1]); UV.append([(0, 0)] * n); F.append([(m - 1) * n + j for j in range(n)]); UV.append([(0, 0)] * n)
    return V, F, UV

def varre(caminho, perfil, fechado=False):
    """arrasta um perfil [(pra fora, pra cima)] por um caminho [(x, z)] no plano do chao. 'Fora' e a direita de quem anda."""
    C = np.array(caminho, float); P = np.array(perfil, float); m, k = len(C), len(P); D = []
    seg = [C[(i + 1) % m] - C[i] for i in range(m if fechado else m - 1)]; nor = [np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-9) for d in seg]
    for i in range(m):
        if fechado: a, b = nor[i - 1], nor[i]
        else: a, b = nor[max(i - 1, 0)], nor[min(i, len(nor) - 1)]
        q = a + b; q = q / max(np.linalg.norm(q), 1e-9); D.append(q / max(q @ b, .35))
    V = np.array([[C[i][0] + D[i][0] * p[0], p[1], C[i][1] + D[i][1] * p[0]] for i in range(m) for p in P])
    s = np.concatenate([[0], np.cumsum([np.linalg.norm(d) for d in seg])]); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); F, UV = [], []
    for i in range(m if fechado else m - 1):
        i2 = (i + 1) % m
        for j in range(k - 1):
            F.append([i * k + j, i * k + j + 1, i2 * k + j + 1, i2 * k + j]); UV.append([(s[i], t[j]), (s[i], t[j + 1]), (s[i + 1], t[j + 1]), (s[i + 1], t[j])])
    if not fechado:
        F.append([j for j in range(k)][::-1]); UV.append([(P[j][0], P[j][1]) for j in range(k)][::-1])
        F.append([(m - 1) * k + j for j in range(k)]); UV.append([(P[j][0], P[j][1]) for j in range(k)])
    return V, [f[::-1] for f in F], [u[::-1] for u in UV]   # frente virada pra fora

def _curva_malha(cu):
    ob = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(ob); dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = ob.evaluated_get(dg).to_mesh(); V = np.array([v.co[:] for v in me.vertices]); F = [list(p.vertices) for p in me.polygons]
    ob.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(ob); return V, F, None

def placa(contorno, esp, furos=(), ch=.01, seg=1):
    """recorte de chapa: contorno [(x, y)] com furos, frente virada pra +Z, centrada na espessura"""
    cu = bpy.data.curves.new("p", 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = max(esp / 2 - ch, 0); cu.bevel_depth = ch; cu.bevel_resolution = seg - 1; cu.offset = -ch
    for c in [contorno, *furos]:
        s = cu.splines.new('POLY'); s.points.add(len(c) - 1); s.use_cyclic_u = True
        for p, q in zip(s.points, c): p.co = (q[0], q[1], 0, 1)
    r = _curva_malha(cu); bpy.data.curves.remove(cu)
    # O preenchimento do Blender as vezes se perde quando o furo passa rente a beirada e deixa um triangulo atravessado no vao
    # (a janela do bar ficou assim desde o comeco). Confere a area da frente e, se nao bater, corta de um jeito que nao falha.
    ar = lambda c: abs(sum(c[i - 1][0] * c[i][1] - c[i][0] * c[i - 1][1] for i in range(len(c)))) / 2; pe = lambda c: sum(math.dist(c[i - 1][:2], c[i][:2]) for i in range(len(c)))
    V, F, _ = r; V = np.asarray(V); z = V[:, 2].max(); quer = ar(contorno) - sum(ar(f) for f in furos); tem = sum(ar([V[i] for i in f]) for f in F if all(V[i][2] > z - 1e-5 for i in f))
    if abs(tem - quer) > quer * .01 + 1.6 * ch * sum(pe(c) for c in [contorno, *furos]): print("placa torta: frente %.2f m2, era pra ter %.2f; cortada de novo" % (tem, quer), [tuple(round(float(q), 2) for q in p[:2]) for p in contorno][:6], flush=True); return _placa_reta(contorno, esp, furos)
    return r

def _dentro(p, c):
    d = False
    for i in range(len(c)):
        (x0, y0), (x1, y1) = c[i - 1][:2], c[i][:2]
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0: d = not d
    return d

def _placa_reta(contorno, esp, furos=()):
    """a mesma chapa por triangulacao com as beiradas presas, sem chanfro"""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    P, A = [], []
    for c in [contorno, *furos]:
        c = [q for i, q in enumerate(c) if math.dist(q[:2], c[i - 1][:2]) > 1e-6]; b = len(P); P += [Vector((float(q[0]), float(q[1]))) for q in c]; A += [(b + i, b + (i + 1) % len(c)) for i in range(len(c))]
    v, a, f, *_ = delaunay_2d_cdt(P, A, [], 0, 1e-6); T = []
    for t in f:
        g = sum((v[i] for i in t), Vector((0., 0.))) / len(t)
        if _dentro(g, contorno) and not any(_dentro(g, q) for q in furos): T.append(list(t))
    n = len(v); V = np.array([(q.x, q.y, s * esp / 2) for s in (1, -1) for q in v]); lado = {}
    T = [t if (v[t[1]] - v[t[0]]).cross(v[t[2]] - v[t[0]]) > 0 else t[::-1] for t in T]; F = T + [[i + n for i in t[::-1]] for t in T]
    for t in T:
        for i in range(3): lado[(t[i], t[(i + 1) % 3])] = 1
    F += [[j, i, i + n, j + n] for i, j in lado if (j, i) not in lado]
    return V, F, None

@functools.lru_cache(None)
def texto(t, fonte, tam, esp=.02, ch=.003, res=4, alinha='CENTER', gordo=0.):
    cu = bpy.data.curves.new("t", 'FONT'); cu.body = t; cu.font = bpy.data.fonts.load(f"{FONTES}/{fonte}.ttf", check_existing=True)
    cu.size = tam; cu.extrude = esp / 2; cu.bevel_depth = ch; cu.bevel_resolution = 1 if ch else 0; cu.resolution_u = res; cu.align_x = alinha; cu.align_y = 'CENTER'; cu.offset = gordo
    r = _curva_malha(cu); bpy.data.curves.remove(cu); return r

@functools.lru_cache(None)
def contornos(t, fonte, tam, res=6, gordo=0.):
    """linhas de contorno das letras, pra tubo de neon e fileira de lampada"""
    cu = bpy.data.curves.new("t", 'FONT'); cu.body = t; cu.font = bpy.data.fonts.load(f"{FONTES}/{fonte}.ttf", check_existing=True); cu.size = tam; cu.resolution_u = res; cu.fill_mode = 'NONE'; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.offset = gordo
    V, _, _ = (None, None, None); ob = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(ob); dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = ob.evaluated_get(dg).to_mesh(); V = np.array([v.co[:] for v in me.vertices]); viz = {}
    for e in me.edges:
        a, b = e.vertices; viz.setdefault(a, []).append(b); viz.setdefault(b, []).append(a)
    ob.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); out, visto = [], set()
    for s in viz:
        if s in visto: continue
        l = [s]; visto.add(s); a = s
        while True:
            nx = [q for q in viz[a] if q not in visto]
            if not nx: break
            a = nx[0]; visto.add(a); l.append(a)
        out.append(V[l][:, :2])
    return out

def reamostra(L, passo, fechado=True):
    P = np.array(L, float); P = np.vstack([P, P[:1]]) if fechado else P; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(2, round(s[-1] / passo))
    t = np.linspace(0, s[-1], n, endpoint=not fechado); return np.stack([np.interp(t, s, P[:, i]) for i in range(P.shape[1])], 1)

def arred(x0, y0, x1, y1, r, n=8, cantos=(1, 1, 1, 1)):
    """retangulo de canto redondo; cantos = (baixo-esq, baixo-dir, cima-dir, cima-esq)"""
    out = []
    for (cx, cy, a), k in zip([(x0, y0, 180), (x1, y0, 270), (x1, y1, 0), (x0, y1, 90)], cantos):
        q = r * k
        if q <= 0: out.append((cx, cy)); continue
        ox, oy = cx + (q if cx == x0 else -q), cy + (q if cy == y0 else -q)
        out += [(ox + q * math.cos(math.radians(a + 90 * i / n)), oy + q * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return out

def suave(pts, n=8, fechado=False):
    P = np.array(pts, float); m = len(P); out = []
    for i in range(m if fechado else m - 1):
        a = P[i - 1] if (i or fechado) else P[i]; b = P[i]; c = P[(i + 1) % m]; d = P[(i + 2) % m] if (i + 2 < m or fechado) else P[-1]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not fechado: out.append(P[-1])
    return np.array(out)

def esfera(r, n=12, m=7, achata=1.):
    return torno([(r * math.sin(math.pi * i / m), -r * achata * math.cos(math.pi * i / m)) for i in range(m + 1)], n)

def quadro(w, h):
    """face unica com UV de 0 a 1, frente pra +Z"""
    return np.array([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]]), [[0, 1, 2, 3]], [[(0, 1), (1, 1), (1, 0), (0, 0)]]

# ------------------------------------------------ por no balde

def aplica(M, pos=(0, 0, 0), r=(0, 0, 0), esc=1.):
    V = M[0] * np.asarray(esc); V = V @ rot(*r).T + np.asarray(pos, float); F, UV = M[1], M[2]
    if np.prod(np.broadcast_to(esc, 3)) < 0: F = [f[::-1] for f in F]; UV = [u[::-1] for u in UV] if UV else None
    return V, F, UV

def soma(*Ms):
    V, F, UV, n = [], [], [], 0
    for M in Ms:
        V.append(M[0]); F += [[i + n for i in f] for f in M[1]]; UV += M[2] if M[2] else [None] * len(M[1]); n += len(M[0])
    return np.vstack(V), F, UV

def dois_lados(V, F, UV=None):
    """folha fina vista dos dois lados: o verso ganha vertices proprios, senao o Blender joga a face repetida fora"""
    # corta em triangulo antes de virar: com a diagonal trocada, a frente de um pano torto afunda no verso e assa preta
    if UV: UV = [t for u in UV for t in ([u[0], u[k], u[k + 1]] for k in range(1, len(u) - 1))]
    F = [[f[0], f[k], f[k + 1]] for f in F for k in range(1, len(f) - 1)]
    n = len(V); return np.vstack([V, V]), F + [[i + n for i in f[::-1]] for f in F], UV + [u[::-1] for u in UV] if UV else None

def por(mat, M, pos=(0, 0, 0), r=(0, 0, 0), esc=1., grupo="fixo", divide=0.):
    assert isinstance(mat, str), mat
    V, F, UV = aplica(M, pos, r, esc)
    if divide and DIVIDE: V, F, UV = fatiar(V, F, UV, divide)
    b = baldes.setdefault((grupo, mat), [[], [], [], 0]); n = b[3]
    b[0].append(V); b[1] += [[i + n for i in f] for f in F]; b[3] += len(V)
    if UV is None: UV = [None] * len(F)
    for f, uv in zip(F, UV):
        if uv is None:   # projecao de caixa em metros, seguindo o mundo pra emendar uma peca na outra
            a, bb, c = V[f[0]], V[f[1]], V[f[2]]; nn = np.abs(np.cross(bb - a, c - a)); k = int(np.argmax(nn)); e = [(2, 1), (0, 2), (0, 1)][k]; uv = [(V[i][e[0]], -V[i][e[1]]) for i in f]
        b[2].append(uv)

def fatiar(V, F, UV, passo):
    """corta faces grandes em quadradinhos, pra luz assada ter onde morar"""
    V = list(map(np.asarray, V)); NF, NU = [], []; UV = UV or [None] * len(F); mapa = {}
    def novo(p):
        k = tuple(np.round(p, 4))
        if k not in mapa: mapa[k] = len(V); V.append(np.array(p))
        return mapa[k]
    for i, v in enumerate(V[:]): mapa.setdefault(tuple(np.round(v, 4)), i)
    for f, uv in zip(F, UV):
        if len(f) != 4: NF.append(f); NU.append(uv); continue
        q = [V[i] for i in f]; nu = max(1, math.ceil(max(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[3])) / passo)); nv = max(1, math.ceil(max(np.linalg.norm(q[3] - q[0]), np.linalg.norm(q[2] - q[1])) / passo))
        if nu * nv == 1: NF.append(f); NU.append(uv); continue
        bil = lambda s, t, Q: (1 - s) * (1 - t) * Q[0] + s * (1 - t) * Q[1] + s * t * Q[2] + (1 - s) * t * Q[3]
        U = [np.array(u) for u in uv] if uv else None
        for a in range(nu):
            for b in range(nv):
                st = [(a / nu, b / nv), ((a + 1) / nu, b / nv), ((a + 1) / nu, (b + 1) / nv), (a / nu, (b + 1) / nv)]
                NF.append([novo(bil(s, t, q)) for s, t in st]); NU.append([tuple(bil(s, t, U)) for s, t in st] if U else None)
    return np.array(V), NF, NU

def objetos(cores, quadra=None, prefixo=""):
    """baldes -> objetos do Blender (Z pra cima), um por material e por quadra do mapa"""
    obs = []
    for (g, mat), (Vs, F, UV, _) in baldes.items():
        V = np.vstack(Vs); cel = {}
        for i, f in enumerate(F):
            k = (0, 0)
            if quadra and g.startswith("fixo"):
                c = V[f].mean(0); k = (int(c[0] // quadra), int(c[2] // quadra))
            cel.setdefault(k, []).append(i)
        for k, ids in cel.items():
            usados = {}; fs = []
            for i in ids: fs.append([usados.setdefault(q, len(usados)) for q in F[i]])
            P = V[list(usados)]; me = bpy.data.meshes.new(f"{g}|{mat}"); me.from_pydata(np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1).tolist(), [], fs)
            uvl = me.uv_layers.new(name="UV"); uvl.data.foreach_set("uv", np.array([(u, 1 - v) for i in ids for u, v in UV[i]], np.float32).ravel())
            m = bpy.data.materials.get(mat)
            if m is None:
                m = bpy.data.materials.new(mat); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]; c = cores(mat); bs.inputs["Base Color"].default_value = (*c[:3], 1); bs.inputs["Roughness"].default_value = 1; bs.inputs["Specular IOR Level"].default_value = 0
                if len(c) > 3: bs.inputs["Emission Color"].default_value = (*c[4:7], 1); bs.inputs["Emission Strength"].default_value = c[3]
            me.materials.append(m); me.validate(clean_customdata=False)
            for p in me.polygons: p.use_smooth = True
            me.set_sharp_from_angle(angle=math.radians(85 if mat.startswith(("pano_", "lencol", "colcha", "fig_fri_pano")) else 38)); ob = bpy.data.objects.new(f"{prefixo}{g}|{mat}|{k[0]}_{k[1]}", me); bpy.context.scene.collection.objects.link(ob); obs.append(ob)
    return obs
