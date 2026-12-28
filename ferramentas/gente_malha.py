"""Ferramentas de malha usadas pelo gerar_personagens.py: cortar roupa, dar espessura, refinar, dobrar,
montar cinto, corrente, botao, e arrumar o UV pra textura render."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree


class Malha:
    """pos por vertice; uv por canto do triangulo; peso por vertice (ossos do esqueleto); parte por triangulo"""
    def __init__(s, pos, tri, uv, peso, parte=0):
        s.pos = np.asarray(pos, float); s.tri = np.asarray(tri, np.int64).reshape(-1, 3)
        s.uv = np.asarray(uv, float).reshape(-1, 3, 2); s.peso = np.asarray(peso, np.float32)
        s.parte = np.full(len(s.tri), parte) if np.isscalar(parte) else np.asarray(parte)

    def copia(s): return Malha(s.pos.copy(), s.tri.copy(), s.uv.copy(), s.peso.copy(), s.parte.copy())

    def so(s, qual):
        """fica so com os triangulos marcados"""
        t = s.tri[qual]; u, inv = np.unique(t, return_inverse=True)
        return Malha(s.pos[u], inv.reshape(-1, 3), s.uv[qual], s.peso[u], s.parte[qual])

    def normais(s):
        n = np.zeros_like(s.pos); p = s.pos[s.tri]; f = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        for k in range(3): np.add.at(n, s.tri[:, k], f)
        return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)

    def ilhas(s):
        r = s.tri[:, [0, 1]].ravel(); c = s.tri[:, [1, 2]].ravel()
        _, l = connected_components(coo_matrix((np.ones(len(r)), (r, c)), (len(s.pos),) * 2), directed=False)
        return l[s.tri[:, 0]]


def juntar(ms):
    ms = [m for m in ms if m is not None and len(m.tri)]; n = np.cumsum([0] + [len(m.pos) for m in ms])
    return Malha(np.concatenate([m.pos for m in ms]), np.concatenate([m.tri + n[i] for i, m in enumerate(ms)]),
                 np.concatenate([m.uv for m in ms]), np.concatenate([m.peso for m in ms]), np.concatenate([m.parte for m in ms]))


def cortar(m, campo):
    """corta a malha na linha onde o campo passa por zero e fica com o lado negativo. Devolve a malha e as arestas do corte"""
    f = np.asarray(campo, float).copy(); f[np.abs(f) < 1e-6] = -1e-6
    dentro = f < 0; k = dentro[m.tri].sum(1)
    pos, peso, novo = list(m.pos), list(m.peso), {}
    tri, uv, parte, borda = list(m.tri[k == 3]), list(m.uv[k == 3]), list(m.parte[k == 3]), []
    def meio(a, b):
        q = (a, b) if a < b else (b, a)
        t = f[a] / (f[a] - f[b])
        if q not in novo:
            novo[q] = len(pos); pos.append(m.pos[a] * (1 - t) + m.pos[b] * t); peso.append(m.peso[a] * (1 - t) + m.peso[b] * t)
        return novo[q], t
    for i in np.nonzero((k > 0) & (k < 3))[0]:
        t, u = m.tri[i], m.uv[i]; so = k[i] == 1
        r = next(j for j in range(3) if dentro[t[j]] == so)      # vertice que esta sozinho no lado dele
        a, b, c = t[r], t[(r + 1) % 3], t[(r + 2) % 3]; ua, ub, uc = u[r], u[(r + 1) % 3], u[(r + 2) % 3]
        ab, tb = meio(a, b); ac, tc = meio(a, c); uab, uac = ua * (1 - tb) + ub * tb, ua * (1 - tc) + uc * tc
        if so: tri.append([a, ab, ac]); uv.append([ua, uab, uac]); parte.append(m.parte[i]); borda.append((ab, ac))
        else:
            tri += [[ab, b, c], [ab, c, ac]]; uv += [[uab, ub, uc], [uab, uc, uac]]; parte += [m.parte[i]] * 2; borda.append((ac, ab))
    r = Malha(np.array(pos), np.array(tri), np.array(uv), np.array(peso), np.array(parte))
    u, inv = np.unique(r.tri, return_inverse=True); mapa = np.full(len(r.pos), -1); mapa[u] = np.arange(len(u))
    b = mapa[np.array(borda, int).reshape(-1, 2)]; b = b[(b >= 0).all(1) & (b[:, 0] != b[:, 1])]
    return Malha(r.pos[u], inv.reshape(-1, 3), r.uv, r.peso[u], r.parte), b


def soltas(m):
    """arestas que so um triangulo usa, no sentido do triangulo, com o canto de uv de cada ponta"""
    e = np.concatenate([m.tri[:, [0, 1]], m.tri[:, [1, 2]], m.tri[:, [2, 0]]])
    canto = np.concatenate([[(i, a) for i in range(len(m.tri))] for a in range(3)])
    ch = np.sort(e, 1); _, inv, q = np.unique(ch, axis=0, return_inverse=True, return_counts=True)
    so = q[inv.ravel()] == 1
    return e[so], canto[so]


def bainha(m, qual=None, dentro=0.006, volta=0.012, parte=None):
    """da espessura na borda: vira o pano pra dentro. qual(pos) escolhe as bordas"""
    e, canto = soltas(m); n = m.normais()
    if qual is not None:
        ok = qual(m.pos[e].mean(1)); e, canto = e[ok], canto[ok]
    if not len(e): return m
    # direcao, no plano do pano, que aponta pra fora da borda
    fora = np.zeros_like(m.pos); d = m.pos[e[:, 1]] - m.pos[e[:, 0]]; o = np.cross(d, n[e].mean(1))
    for k in (0, 1): np.add.at(fora, e[:, k], o)
    fora /= np.maximum(np.linalg.norm(fora, axis=1, keepdims=True), 1e-12)
    vs = np.unique(e); id1 = {v: len(m.pos) + i for i, v in enumerate(vs)}; id2 = {v: len(m.pos) + len(vs) + i for i, v in enumerate(vs)}
    p1 = m.pos[vs] - n[vs] * dentro + fora[vs] * dentro * .15; p2 = p1 - n[vs] * dentro * .25 - fora[vs] * volta
    tri, uv, pt = [], [], []
    for (a, b), (i, k) in zip(e, canto):
        ua, ub, uc = m.uv[i, k], m.uv[i, (k + 1) % 3], m.uv[i, (k + 2) % 3]
        l3, l2 = np.linalg.norm(m.pos[a] - m.pos[b]), np.linalg.norm(ua - ub); esc = l2 / max(l3, 1e-6)
        t = (ub - ua) / max(l2, 1e-9); f = np.array([t[1], -t[0]])
        if (uc - ua) @ f > 0: f = -f
        u1a, u1b, u2a, u2b = ua + f * dentro * esc, ub + f * dentro * esc, ua + f * (dentro + volta) * esc, ub + f * (dentro + volta) * esc
        tri += [[b, a, id1[a]], [b, id1[a], id1[b]], [id1[b], id1[a], id2[a]], [id1[b], id2[a], id2[b]]]
        uv += [[ub, ua, u1a], [ub, u1a, u1b], [u1b, u1a, u2a], [u1b, u2a, u2b]]; pt += [m.parte[i] if parte is None else parte] * 4
    return Malha(np.concatenate([m.pos, p1, p2]), np.concatenate([m.tri, tri]), np.concatenate([m.uv, uv]),
                 np.concatenate([m.peso, m.peso[vs], m.peso[vs]]), np.concatenate([m.parte, pt]))


def refinar(m, nivel=1, alvo=0):
    """Catmull-Clark no Blender. As malhas do MakeHuman nasceram em quadrados, entao junta os pares antes.
    alvo: se passar disso em triangulos, dizima preservando as costuras"""
    import bpy
    faces, uvs, partes, i = [], [], [], 0
    while i < len(m.tri):
        a = m.tri[i]
        if i + 1 < len(m.tri):
            b = m.tri[i + 1]
            if a[0] == b[0] and a[2] == b[1] and np.allclose(m.uv[i, 0], m.uv[i + 1, 0]) and np.allclose(m.uv[i, 2], m.uv[i + 1, 1]) and m.parte[i] == m.parte[i + 1]:
                faces.append([a[0], a[1], a[2], b[2]]); uvs += [m.uv[i, 0], m.uv[i, 1], m.uv[i, 2], m.uv[i + 1, 2]]; partes.append(m.parte[i]); i += 2; continue
        faces.append(list(a)); uvs += list(m.uv[i]); partes.append(m.parte[i]); i += 1
    me = bpy.data.meshes.new("r"); me.from_pydata(m.pos.tolist(), [], faces)
    me.uv_layers.new(name="uv").data.foreach_set("uv", np.array(uvs, np.float32).ravel())
    me.attributes.new("parte", "INT", "FACE").data.foreach_set("value", np.array(partes, np.int32))
    usados = np.nonzero(m.peso.max(0) > 0)[0]
    for j in usados: me.attributes.new(f"w{j}", "FLOAT", "POINT").data.foreach_set("value", m.peso[:, j].astype(np.float32))
    ob = bpy.data.objects.new("r", me); bpy.context.scene.collection.objects.link(ob)
    if nivel:
        s = ob.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = nivel; s.boundary_smooth = "PRESERVE_CORNERS"
    t = ob.modifiers.new("t", "TRIANGULATE"); t.quad_method = "SHORTEST_DIAGONAL"
    atual = len(m.tri) * 4 ** nivel
    if alvo and atual > alvo:
        d = ob.modifiers.new("d", "DECIMATE"); d.ratio = alvo / atual; d.delimit = {"UV"}; d.use_collapse_triangulate = True
    dep = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dep); r = ev.to_mesh()
    nv, nf = len(r.vertices), len(r.polygons)
    p = np.zeros(nv * 3, np.float32); r.vertices.foreach_get("co", p)
    ls = np.zeros(len(r.loops), np.int32); r.loops.foreach_get("vertex_index", ls)
    tot = np.zeros(nf, np.int32); r.polygons.foreach_get("loop_total", tot); assert (tot == 3).all()
    u = np.zeros(len(r.loops) * 2, np.float32); r.uv_layers["uv"].data.foreach_get("uv", u)
    pt = np.zeros(nf, np.int32); r.attributes["parte"].data.foreach_get("value", pt)
    w = np.zeros((nv, m.peso.shape[1]), np.float32); tmp = np.zeros(nv, np.float32)
    for j in usados: r.attributes[f"w{j}"].data.foreach_get("value", tmp); w[:, j] = tmp
    ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    w = np.maximum(w, 0); w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
    return Malha(p.reshape(-1, 3), ls.reshape(-1, 3), u.reshape(-1, 3, 2), w, pt)


# ---------------------------------------------------------------- superficie: encostar coisas na roupa
class Superficie:
    def __init__(s, m):
        from mathutils.bvhtree import BVHTree
        s.m = m; s.n = m.normais(); s.arv = BVHTree.FromPolygons(m.pos.tolist(), m.tri.tolist()); s.kd = cKDTree(m.pos)
    def raio(s, de, para):
        """primeiro ponto da roupa vindo de fora"""
        from mathutils import Vector
        d = Vector(np.asarray(para, float) - de); r = s.arv.ray_cast(Vector(de), d.normalized())
        if r[0] is None: return None, None
        n = np.array(r[1]); n = n if n @ np.array(d) < 0 else -n
        return np.array(r[0]), n
    def perto(s, p):
        r = s.arv.find_nearest(list(p)); return np.array(r[0]), np.array(r[1])
    def peso(s, pts, k=6):
        d, i = s.kd.query(pts, k=k); w = 1 / (d + .004); w /= w.sum(1, keepdims=True); return (s.m.peso[i] * w[..., None]).sum(1)
    def peso_duro(s, p): return s.peso(np.asarray(p)[None], 8)[0]


def suave(p, n=3, fechado=False):
    p = np.asarray(p, float).copy()
    for _ in range(n):
        if fechado: p = p * .5 + (np.roll(p, 1, 0) + np.roll(p, -1, 0)) * .25
        else: p[1:-1] = p[1:-1] * .5 + (p[2:] + p[:-2]) * .25
    return p

def norm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

def caixa_uv(tile, n=8, folga=.02):
    """retangulo (u0, v0, u1, v1) de um azulejo do atlas de acessorios"""
    x, y = tile % n, tile // n; return (x + folga) / n, (y + folga) / n, (x + 1 - folga) / n, (y + 1 - folga) / n


def fita(pts, nor, larg, esp, tile, peso, fechado=False, passo_uv=.08, n=8, cima=None, tampa=True):
    """tira com espessura correndo pelos pontos, com a face de fora virada pra normal. larg pode variar por ponto"""
    pts, nor = np.asarray(pts, float), norm(np.asarray(nor, float)); N = len(pts); larg = np.broadcast_to(larg, N)
    if fechado: tg = norm(np.roll(pts, -1, 0) - np.roll(pts, 1, 0))
    else: tg = norm(np.gradient(pts, axis=0))
    nor0 = nor
    lado = norm(np.cross(nor, tg)) if cima is None else norm(np.broadcast_to(cima, pts.shape) - tg * (np.broadcast_to(cima, pts.shape) * tg).sum(1, keepdims=True))
    nor = norm(np.cross(tg, lado)); nor *= np.where((nor * nor0).sum(1, keepdims=True) < 0, -1, 1)
    h = larg[:, None] / 2; b = min(esp * .8, float(larg.min()) * .2)
    # perfil com quina quebrada, pra pegar luz na borda
    aneis = [pts + lado * h, pts + lado * h + nor * (esp - b * .5), pts + lado * (h - b) + nor * esp, pts - lado * (h - b) + nor * esp, pts - lado * h + nor * (esp - b * .5), pts - lado * h]
    vs = np.array([0, .06, .12, .88, .94, 1.0]); K = len(aneis)
    pos = np.stack(aneis, 1).reshape(-1, 3); w = np.repeat(peso, K, 0) if len(peso) == N else np.broadcast_to(peso, (N * K, np.shape(peso)[-1]))
    x0, y0, x1, y1 = caixa_uv(tile, n); tri, uv = [], []
    comp = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]); total = comp[-1] + (np.linalg.norm(pts[0] - pts[-1]) if fechado else 0)
    voltas = max(1, round(total / passo_uv)); q = N if fechado else N - 1
    for i in range(q):
        j = (i + 1) % N; a = i / q * voltas; c = (i + 1) / q * voltas; f = np.floor(a + 1e-6); a, c = a - f, min(c - f, 1.0)
        for k in range(K - 1):
            p = [i * K + k, j * K + k, j * K + k + 1, i * K + k + 1]
            t = [(x0 + (x1 - x0) * a, y0 + (y1 - y0) * vs[k]), (x0 + (x1 - x0) * c, y0 + (y1 - y0) * vs[k]), (x0 + (x1 - x0) * c, y0 + (y1 - y0) * vs[k + 1]), (x0 + (x1 - x0) * a, y0 + (y1 - y0) * vs[k + 1])]
            tri += [[p[0], p[1], p[2]], [p[0], p[2], p[3]]]; uv += [[t[0], t[1], t[2]], [t[0], t[2], t[3]]]
    if tampa and not fechado:
        for b0, inv in ((0, False), ((N - 1) * K, True)):
            for k in range(1, K - 1):
                t = [b0, b0 + k, b0 + k + 1]; tri.append(t); uv.append([(x0 + .3 * (x1 - x0), y0 + (y1 - y0) * vs[z]) for z in (0, k, k + 1)])
    return orientar(Malha(pos, tri, uv, np.array(w)), pts, nor)


def orientar(m, pts, nor):
    """garante as faces viradas pra fora do miolo da peca"""
    c = m.pos[m.tri].mean(1); i = cKDTree(pts).query(c)[1]; p = m.pos[m.tri]; f = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    miolo = pts[i] - nor[i] * .002 if len(nor) == len(pts) else pts[i]
    ruim = (f * (c - miolo)).sum(1) < 0; m.tri[ruim] = m.tri[ruim][:, ::-1]; m.uv[ruim] = m.uv[ruim][:, ::-1]; return m


def tubo(pts, raio, tile, peso, lados=6, fechado=False, n=8, ref=(0, 1, 0.01)):
    pts = np.asarray(pts, float); N = len(pts); raio = np.broadcast_to(raio, N)
    tg = norm(np.roll(pts, -1, 0) - np.roll(pts, 1, 0)) if fechado else norm(np.gradient(pts, axis=0))
    r = np.broadcast_to(np.asarray(ref, float), pts.shape); a = norm(np.cross(tg, r)); b = np.cross(tg, a)
    ang = np.arange(lados) / lados * 2 * np.pi
    pos = (pts[:, None] + (a[:, None] * np.cos(ang)[None, :, None] + b[:, None] * np.sin(ang)[None, :, None]) * raio[:, None, None]).reshape(-1, 3)
    x0, y0, x1, y1 = caixa_uv(tile, n); tri, uv = [], []; q = N if fechado else N - 1
    for i in range(q):
        j = (i + 1) % N
        for k in range(lados):
            l = (k + 1) % lados; p = [i * lados + k, j * lados + k, j * lados + l, i * lados + l]
            u = [x0 + (x1 - x0) * (i % 4) / 4, x0 + (x1 - x0) * (i % 4 + 1) / 4]; v = [y0 + (y1 - y0) * k / lados, y0 + (y1 - y0) * (k + 1) / lados]
            tri += [[p[0], p[1], p[2]], [p[0], p[2], p[3]]]; uv += [[(u[0], v[0]), (u[1], v[0]), (u[1], v[1])], [(u[0], v[0]), (u[1], v[1]), (u[0], v[1])]]
    w = np.repeat(peso, lados, 0) if np.ndim(peso) == 2 else np.broadcast_to(peso, (N * lados, len(peso)))
    m = Malha(pos, tri, uv, np.array(w)); return orientar(m, pts, np.zeros((1, 3)))


def bloco(tam, tile, peso, quina=.12, n=8, frente=None):
    """caixa com quina quebrada. tam em x (largura), y (altura), z (grossura). frente: azulejo proprio da face +z"""
    h = np.array(tam, float) / 2; b = min(h) * 2 * quina
    pos, tri, uv = [], [], []; x0, y0, x1, y1 = caixa_uv(tile, n)
    def anel(z, r): return [np.array([sx * (h[0] - r), sy * (h[1] - r), z]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    niv = [(-h[2], b), (-h[2] + b, 0), (h[2] - b, 0), (h[2], b)]
    for z, r in niv: pos += anel(z, r)
    pos = np.array(pos)
    for i in range(3):
        for k in range(4):
            l = (k + 1) % 4; p = [i * 4 + k, i * 4 + l, i * 4 + 4 + l, i * 4 + 4 + k]
            t = [(x0, y0 + (y1 - y0) * i / 3), (x1, y0 + (y1 - y0) * i / 3), (x1, y0 + (y1 - y0) * (i + 1) / 3), (x0, y0 + (y1 - y0) * (i + 1) / 3)]
            tri += [p[:3], [p[0], p[2], p[3]]]; uv += [t[:3], [t[0], t[2], t[3]]]
    fx = caixa_uv(frente if frente is not None else tile, n); q = [(0, 1), (1, 1), (1, 0), (0, 0)]
    for base, inv, c in ((12, False, fx), (0, True, (x0, y0, x1, y1))):
        t = [(c[0] + (c[2] - c[0]) * a, c[1] + (c[3] - c[1]) * d) for a, d in q]
        for f in ((0, 1, 2), (0, 2, 3)):
            f = f[::-1] if inv else f; tri.append([base + k for k in f]); uv.append([t[k] for k in f])
    return Malha(pos, tri, uv, np.broadcast_to(peso, (len(pos), len(peso))))


def torno(perfil, tile, peso, lados=12, n=8):
    """gira o perfil (raio, altura) em volta do eixo z. O uv e visto de cima"""
    perfil = np.asarray(perfil, float); ang = np.arange(lados) / lados * 2 * np.pi; R = perfil[:, 0].max()
    pos = np.array([[r * np.cos(a), r * np.sin(a), z] for r, z in perfil for a in ang])
    x0, y0, x1, y1 = caixa_uv(tile, n); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; k = (x1 - x0) / 2 / R
    puv = np.stack([cx + pos[:, 0] * k, cy - pos[:, 1] * k], 1); tri = []
    for i in range(len(perfil) - 1):
        for a in range(lados):
            b = (a + 1) % lados; p = [i * lados + a, i * lados + b, (i + 1) * lados + b, (i + 1) * lados + a]; tri += [[p[0], p[1], p[2]], [p[0], p[2], p[3]]]
    tri = np.array(tri); f = pos[tri]; ar = np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1); tri = tri[ar > 1e-12]
    return Malha(pos, tri, puv[tri], np.broadcast_to(peso, (len(pos), len(peso))))


def por(m, centro, frente, cima=(0, 1, 0), esc=1.0):
    """leva a peca feita na origem (olhando pra +z) pro lugar"""
    z = norm(np.asarray(frente, float)); x = norm(np.cross(np.asarray(cima, float), z)); y = np.cross(z, x)
    r = m.copia(); r.pos = np.asarray(centro) + (m.pos * esc) @ np.stack([x, y, z]); return r


def corrente(pts, nor, tile, peso_de, elo=.011, fio=.0016, lados=4, voltas=8, fechado=True):
    """elos de verdade, um deitado e um de pe"""
    pts = np.asarray(pts, float); fim = np.vstack([pts, pts[:1]]) if fechado else pts
    c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fim, axis=0), axis=1))]); q = int(c[-1] / (elo * .78)); q += q % 2
    t = np.linspace(0, c[-1], q, endpoint=not fechado); p = np.stack([np.interp(t, c, fim[:, k]) for k in range(3)], 1)
    nf = np.vstack([nor, nor[:1]]) if fechado else nor; nn = norm(np.stack([np.interp(t, c, nf[:, k]) for k in range(3)], 1)); tg = norm(np.gradient(p, axis=0)); r = []
    W = peso_de(p); ang = np.arange(voltas) / voltas * 2 * np.pi
    for i in range(q):
        lado = norm(np.cross(nn[i], tg[i])); l = lado if i % 2 else norm(nn[i] * .75 + lado * .65)
        anel = p[i] + nn[i] * fio + tg[i] * (np.cos(ang) * elo * .56)[:, None] + l * (np.sin(ang) * elo * .33)[:, None]
        r.append(tubo(anel, fio, tile, W[i], lados, True, ref=np.cross(tg[i], l)))
    return juntar(r)


# ---------------------------------------------------------------- uv
def ilhas_uv(m):
    ch = np.concatenate([m.tri.reshape(-1, 1), np.round(m.uv.reshape(-1, 2) * 20000)], 1); _, inv = np.unique(ch, axis=0, return_inverse=True); inv = inv.reshape(-1, 3)
    r = inv[:, [0, 1]].ravel(); c = inv[:, [1, 2]].ravel(); _, l = connected_components(coo_matrix((np.ones(len(r)), (r, c)), (inv.max() + 1,) * 2), directed=False)
    return np.unique(l[inv[:, 0]], return_inverse=True)[1]

def arrumar(m, n, importancia=None, folga=5, proporcional=True):
    """reempacota as ilhas de uv no quadrado, com tamanho proporcional ao tamanho real (vezes a importancia da ilha).
    Devolve o uv novo; o antigo continua em m.uv pra ler a foto original"""
    l = ilhas_uv(m); K = l.max() + 1; p = m.pos[m.tri]; a3 = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
    e = m.uv[:, 1:] - m.uv[:, :1]; a2 = np.abs(e[:, 0, 0] * e[:, 1, 1] - e[:, 0, 1] * e[:, 1, 0])
    A3, A2 = np.bincount(l, a3, K), np.bincount(l, a2, K)
    esc = np.sqrt(A3 / np.maximum(A2, 1e-12)) if proporcional else np.ones(K)
    if importancia is not None: esc = esc * np.array([importancia(m, l == i) for i in range(K)])
    mn = np.array([m.uv[l == i].reshape(-1, 2).min(0) for i in range(K)]); tam = np.array([np.ptp(m.uv[l == i].reshape(-1, 2), 0) for i in range(K)]) * esc[:, None]
    vira = tam[:, 0] > tam[:, 1]; t = np.where(vira[:, None], tam[:, ::-1], tam); ordem = np.argsort(-t[:, 1])
    def tenta(s):
        # linha do ceu: cada ilha cai no lugar mais baixo que couber
        G = n // 4; ceu = np.zeros(G, int); lugar = np.zeros((K, 2))
        for i in ordem:
            w, h = int(np.ceil((t[i, 0] * s * n + 2 * folga) / 4)), int(np.ceil((t[i, 1] * s * n + 2 * folga) / 4))
            if w > G: return None
            topo = np.lib.stride_tricks.sliding_window_view(ceu, w).max(1); x = int(np.argmin(topo)); y = topo[x]
            if y + h > G: return None
            ceu[x:x + w] = y + h; lugar[i] = (x * 4 + folga, y * 4 + folga)
        return lugar / n
    lo, hi = 0.0, 1.5 / max(t.max(), 1e-9)
    for _ in range(22):
        s = (lo + hi) / 2
        if tenta(s) is not None: lo = s
        else: hi = s
    lug = tenta(lo); q = (m.uv - mn[l][:, None]) * esc[l][:, None, None] * lo; v = vira[l]
    q[v] = np.stack([tam[l][v][:, None, 1] * lo - q[v][..., 1], q[v][..., 0]], -1)
    return q + lug[l][:, None]
