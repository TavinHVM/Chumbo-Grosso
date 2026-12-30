# ---------------------------------------------------------------- Blender: junta, assa e exporta
import time
MAT["folhagem"] = ["alfa", 1, "folhagem", .7, 0, 0, 0]; MAT["carimbo"] = ["alfa", 1, "carimbo", .8, 0, 0, 0]; MAT["garrafa"] = ["garrafa", 1, "ffffff", .1, 0, 1, 0]; MAT["rotulo"] = ["", 1, "c9bd98", .7, 0, 0, 0]; MAT["vidro"] = ["vidro", 1, "9fb0b0", .05, 0, 0, 0]; LUZ["tela_predio"] = ("6a7078", .5, 0)
_c = cores
def cores(n):
    if n == "carimbo" or n.startswith("pixo_"): return (.2, .03, .02)
    if n == "folhagem": return (.03, .045, .02)
    if n in ("garrafa", "vidro", "vidro_carro"): return (.1, .1, .08)
    return _c(n)
t0 = time.time(); sc = bpy.context.scene; obs = objetos(cores, 8.0)
print("objetos", len(obs), "faces", sum(len(o.data.polygons) for o in obs), "verts", sum(len(o.data.vertices) for o in obs))
fixos = [o for o in obs if o.name.startswith("fixo")]; soltos = [o for o in obs if not o.name.startswith("fixo")]
exec(open(AQUI + "/mapa_de_luz.py").read())   # mapear(), assa_mapa(), assa_chao(), assa_sondas()
def endireita(bm):
    """Parede inteira vira um poligono so, e com janela no meio o Blender as vezes corta os triangulos por cima do vao: no jogo aparecia
    uma cunha de reboco atravessada na janela (e um tapume invisivel no calculo da luz). Onde a conta de area nao bate, corta de novo com as beiradas presas."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    bm.normal_update(); soma = {}
    for t in bm.calc_loop_triangles():
        f = t[0].face
        if len(f.verts) > 4: a, b, c = (l.vert.co for l in t); soma[f] = soma.get(f, 0.) + (b - a).cross(c - a).length / 2
    ruins = [f for f, a in soma.items() if a - f.calc_area() > max(2e-4, .001 * f.calc_area())]; area = 0.
    for f in ruins:
        n = f.normal.copy(); u = max((l.edge.verts[1].co - l.edge.verts[0].co for l in f.loops), key=lambda d: d.length).normalized(); w = n.cross(u); vs, ix, lup = [], {}, {}
        for l in f.loops:
            if l.vert not in ix: ix[l.vert] = len(vs); vs.append(l.vert); lup[l.vert] = l
        anel = [ix[l.vert] for l in f.loops]; P = [Vector((v.co.dot(u), v.co.dot(w))) for v in vs]; q2, _, tri, onde, *_ = delaunay_2d_cdt(P, [(anel[i - 1], anel[i]) for i in range(len(anel)) if anel[i - 1] != anel[i]], [], 0, 1e-7)
        novas = []
        for t in tri:
            g = (q2[t[0]] + q2[t[1]] + q2[t[2]]) / 3; d = False
            for i in range(len(anel)):
                a, b = P[anel[i - 1]], P[anel[i]]
                if (a.y > g.y) != (b.y > g.y) and g.x < (b.x - a.x) * (g.y - a.y) / (b.y - a.y) + a.x: d = not d
            if d and all(onde[i] for i in t): t = [onde[i][0] for i in t]; novas.append(t if (P[t[1]] - P[t[0]]).cross(P[t[2]] - P[t[0]]) > 0 else t[::-1])
        tem = sum(abs((P[t[1]] - P[t[0]]).cross(P[t[2]] - P[t[0]])) / 2 for t in novas)
        if abs(tem - f.calc_area()) > max(2e-4, .002 * f.calc_area()): print("nao endireitou: %.3f contra %.3f" % (tem, f.calc_area())); continue
        area += soma[f] - f.calc_area(); feitas = []
        for t in novas:
            try: nf = bm.faces.new([vs[i] for i in t], f)
            except ValueError: continue
            for l in nf.loops: l.copy_from(lup[l.vert])
            feitas.append(nf)
        bm.faces.remove(f)
        for nf in feitas: nf.smooth = True
    return len(ruins), area
tortos = []
for o in obs:
    if o.name.startswith("fixo_v"): continue
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.4), use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={'UV', 'SHARP', 'MATERIAL'}); r_ = endireita(bm); bm.to_mesh(o.data); bm.free()
    if r_[0]: tortos.append((r_[1], r_[0], o.name))
print("paredes endireitadas:", sum(t[1] for t in tortos), "| area que sobrava em cima de vao: %.2f m2" % sum(t[0] for t in tortos), [(n, round(a, 2)) for a, _, n in sorted(tortos, reverse=True)[:12]], flush=True)
if "tortos" in sys.argv: sys.exit()
print("sem quadriculado: faces", sum(len(o.data.polygons) for o in obs), "verts", sum(len(o.data.vertices) for o in obs), round(time.time() - t0), "s", flush=True)
if fixos:   # as faces grandes e opacas tapam o que esta atras: o jogo nem desenha
    tapa = []
    for o in fixos:
        mt_ = o.name.split("|")[1]
        if mt_ in ("vidro", "vidro_carro", "folhagem", "carimbo", "garrafa") or mt_.startswith(("pixo_", "luz_", "tela_")): continue
        me = o.data; me.calc_loop_triangles(); co_ = np.array([v.co[:] for v in me.vertices], np.float32); ar_ = np.array([p.area for p in me.polygons]); tr_ = np.array([(t.polygon_index, *t.vertices) for t in me.loop_triangles], np.int32)
        if len(tr_): tr_ = tr_[ar_[tr_[:, 0]] > 2.2]; tapa.append(co_[tr_[:, 1:]].reshape(-1, 3)[:, [0, 2, 1]] * (1, 1, -1))
    tapa = np.vstack(tapa).astype(np.float32); q_ = tapa.reshape(-1, 3, 3); ar_ = np.linalg.norm(np.cross(q_[:, 1] - q_[:, 0], q_[:, 2] - q_[:, 0]), axis=1) / 2; tapa = q_[ar_ > .12].reshape(-1, 3); os.makedirs(SAI + "/luz", exist_ok=True); tapa.astype(np.float32).tofile(f"{SAI}/luz/{FASE}_tapa.bin"); print("tapa a vista:", len(tapa) // 3, "triangulos")
if fixos: mapear(fixos)
def gastar(o):
    """arma: a tirinha do chanfro vira face solta marcada como gasta (a mao come a oxidacao da quina). COLOR.r = gasto, COLOR.g = 1"""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); lim = math.radians(20); fs = set()
    for f in bm.faces:
        c = max(e.calc_length() for e in f.edges); a = f.calc_area()
        if a / max(c, 1e-6) > .055 or c < .03: continue
        if sum(1 for e in f.edges for q in e.link_faces if q is not f and q.calc_area() > a * 1.6 and e.is_convex and f.normal.angle(q.normal, 0) > lim) >= 2: fs.add(f)
    cam = bm.verts.layers.float.new("gasto")
    if fs:
        bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if 0 < sum(1 for q in e.link_faces if q in fs) < len(e.link_faces)])
        for f in fs:
            for v in f.verts: v[cam] = 1.
    bm.to_mesh(o.data); bm.free(); return len(fs)
if SOLTOS == "objetos": print("quinas gastas", sum(gastar(o) for o in obs if "arma_" in o.name))
for o in obs:   # quina viva vira quina separada: cada lado guarda a luz dele
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if not e.smooth or len(e.link_faces) != 2]); bm.to_mesh(o.data); bm.free()
    if any(k in o.name for k in ("|caixa", "|aco")): pass
def bl(p): return (p[0], -p[2], p[1])
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 5; sc.cycles.use_adaptive_sampling = False; sc.cycles.sample_clamp_indirect = 6; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; fundo = sc.world.node_tree.nodes["Background"]
# chao so pra rebater luz (o de verdade e feito no jogo por causa do espelho)
def chao(x0, x1, z0, z1, y, c):
    me = bpy.data.meshes.new("chao"); me.from_pydata([bl((x0, y, z0)), bl((x1, y, z0)), bl((x1, y, z1)), bl((x0, y, z1))], [], [[0, 3, 2, 1]]); mt = bpy.data.materials.new("chao"); mt.use_nodes = True; mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1); me.materials.append(mt); o = bpy.data.objects.new("chao", me); sc.collection.objects.link(o); return o
extra = [chao(*c) for c in CHAO]
def luz(p, w, cor_, tipo='POINT', **k):
    l = bpy.data.lights.new("l", tipo); l.energy = w; l.color = linear(cor_)
    for q, b in k.items(): setattr(l, q, b)
    o = bpy.data.objects.new("l", l); o.location = bl(p); sc.collection.objects.link(o); return o
vivas, assadas = [], []
for d in LAMP:
    k = dict(shadow_soft_size=.06)
    if "alvo" in d: k.update(tipo='SPOT', spot_size=math.radians(min(d["angulo"] * 2, 178)), spot_blend=.5)
    o = luz(d["p"], d.get("w", d["forca"] * 20), d["cor"], **k); (vivas if d["viva"] else assadas).append(o)
    if "alvo" in d:
        from mathutils import Vector as Ve; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Ve(bl(d["alvo"])) - Ve(bl(d["p"]))).to_track_quat('-Z', 'Y')
def forca_emissao(k):
    for mt in bpy.data.materials:
        if mt.use_nodes and mt.name in LUZ: mt.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = LUZ[mt.name][2] * k
def assa(alvo, tipo, nome, spp, **k):
    bpy.ops.object.select_all(action='DESELECT')
    for o in alvo:
        a = o.data.color_attributes.get(nome) or o.data.color_attributes.new(nome, 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = a; o.select_set(True)
    bpy.context.view_layer.objects.active = alvo[0]; sc.cycles.samples = spp; bpy.ops.object.bake(type=tipo, target='VERTEX_COLORS', **k); print(nome, round(time.time() - t0), "s", flush=True)
def junta(lista):
    """um malhao so pra assar de uma vez: o Cycles remonta a cena a cada objeto, e com 400 isso nao acaba nunca"""
    V, F, M, mats, n, UL = [], [], [], {}, 0, []
    for o in lista:
        u = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers["Luz"].data.foreach_get("uv", u); UL.append(u)
        a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", a); V.append(a.reshape(-1, 3)); i = mats.setdefault(o.data.materials[0], len(mats))
        for f in o.data.polygons: F.append([q + n for q in f.vertices]); M.append(i)
        n += len(a) // 3
    me = bpy.data.meshes.new("junto"); me.from_pydata(np.vstack(V), [], F); [me.materials.append(x) for x in mats]; me.polygons.foreach_set("material_index", M); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.uv_layers.new(name="Luz").data.foreach_set("uv", np.concatenate(UL)); o = bpy.data.objects.new("junto", me); sc.collection.objects.link(o); return o
junto = junta(fixos) if fixos else None
for o in obs: o.hide_render = True
A3 = 16 if RAPIDO else 32
if fixos: cor_j = radiosidade(junto, extra, 25 if RAPIDO else 64 if MEDIO else 144)
for o in ([junto] if fixos else []) + extra: o.hide_render = True
nomes = sorted({o.name.split("|")[0] for o in soltos})
for g_ in nomes:
    gr = [o for o in soltos if o.name.startswith(g_ + "|")]
    for o in soltos: o.hide_render = o not in gr
    sc.world.light_settings.distance = .4; assa(gr, 'AO', "ao", A3)
def pega(o, n): a = np.empty(len(o.data.vertices) * 4, np.float32); o.data.color_attributes[n].data.foreach_get("color", a); return a.reshape(-1, 4)[:, :3]
def alisa(o, C, voltas=2):
    """tira o chuvisco do traçado misturando com os vizinhos"""
    E_ = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get("vertices", E_); E_ = E_.reshape(-1, 2); n = len(C); gr = np.bincount(E_.ravel(), minlength=n).astype(np.float32)[:, None]
    for _ in range(voltas):
        S = np.stack([np.bincount(E_[:, 0], C[E_[:, 1], k], n) + np.bincount(E_[:, 1], C[E_[:, 0], k], n) for k in range(3)], 1); C = np.where(gr > 0, .5 * C + .5 * S / np.maximum(gr, 1), C)
    return C
if fixos: cor_j = {n: alisa(junto, cor_j[n], 1) for n in ("luz", "ao")}
if fixos:   # pano: a dobra encostada na parede nascia preta e a beira ficava serrilhada; luz mais macia e um pouco que atravessa o tecido
    pn = np.concatenate([np.full(len(o.data.vertices), o.name.split("|")[1].startswith(("pano_", "lencol", "colcha", "fig_fri_pano")) or (o.name.startswith("fixo_v") and "|plastico" in o.name)) for o in obs if o in fixos])
    if pn.any(): m2 = alisa(junto, cor_j["luz"], 5); m9 = alisa(junto, m2, 24); cor_j["luz"] = np.where(pn[:, None], np.maximum(m2, m9 * .55), cor_j["luz"]); cor_j["ao"] = np.where(pn[:, None], np.maximum(alisa(junto, cor_j["ao"], 4), .35), cor_j["ao"])
tot, pos = [], 0
for o in obs:
    if o in fixos:
        k = slice(pos, pos + len(o.data.vertices)); pos = k.stop; ao = cor_j["ao"][k][:, :1]; L = cor_j["luz"][k]; tot.append(L.mean(1))
    else: ao = alisa(o, pega(o, "ao"), 1)[:, :1]; L = np.zeros((len(ao), 3), np.float32)
    C = np.concatenate([np.sqrt(np.clip(L / 4, 0, 1)), np.clip(ao, 0, 1)], 1).astype(np.float32)
    if "gasto" in o.data.attributes:
        a = np.empty(len(o.data.vertices), np.float32); o.data.attributes["gasto"].data.foreach_get("value", a); C[:, 0] = a; C[:, 1] = 1; o.data.attributes.remove(o.data.attributes["gasto"])
    for n in ("ind", "ceu", "ao"):
        if n in o.data.color_attributes: o.data.color_attributes.remove(o.data.color_attributes[n])
    a = o.data.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT'); a.data.foreach_set("color", C.ravel()); o.data.color_attributes.active_color = a
if fixos: tot = np.concatenate(tot); print("luz assada: media %.3f p50 %.3f p90 %.3f p99 %.3f" % (tot.mean(), *np.percentile(tot, [50, 90, 99])))
def exporta(alvo, arq):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in alvo]
    bpy.ops.export_scene.gltf(filepath=arq, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='EXPORT', export_image_format='NONE', export_animations=False, export_tangents=False)
# cor lisa vira pontinho numa paleta: vinte e tantos materiais passam a ser um so
LISOS = [k for k, v in MAT.items() if v[0] == "" and k != "rotulo"]
def remonta(lista):
    gr = {}
    for o in lista:
        g_, mt, q = o.name.split("|"); gr.setdefault((g_, "paleta" if mt in LISOS else mt, q.split(".")[0]), []).append((o, mt))
    out = []
    for (g_, mt, q), itens in gr.items():
        V, F, U, C, n, UL = [], [], [], [], 0, []
        for o, orig in itens:
            if "Luz" in o.data.uv_layers: ul = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers["Luz"].data.foreach_get("uv", ul); UL.append(ul)
            d = o.data; a = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get("co", a); V.append(a.reshape(-1, 3)); c = np.empty(len(d.vertices) * 4, np.float32); d.color_attributes["Col"].data.foreach_get("color", c); C.append(c)
            F += [[i + n for i in f.vertices] for f in d.polygons]; n += len(d.vertices); u = np.empty(len(d.loops) * 2, np.float32); d.uv_layers["UV"].data.foreach_get("uv", u)
            if mt == "paleta": u = u.reshape(-1, 2); u[:, 0] = (LISOS.index(orig) + .5) / 64; u[:, 1] = .5; u = u.ravel()
            U.append(u)
        me = bpy.data.meshes.new(f"{g_}~{mt}~{q}"); me.from_pydata(np.vstack(V), [], F); me.uv_layers.new(name="UV").data.foreach_set("uv", np.concatenate(U)); (me.uv_layers.new(name="Luz").data.foreach_set("uv", np.concatenate(UL)) if UL else None); me.uv_layers.active_index = 0; me.uv_layers["UV"].active_render = True; a = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT'); a.data.foreach_set("color", np.concatenate(C)); me.color_attributes.active_color = a
        me.polygons.foreach_set("use_smooth", [True] * len(F)); me.materials.append(bpy.data.materials.get(mt) or bpy.data.materials.new(mt)); o = bpy.data.objects.new(f"{g_}~{mt}~{q}", me); sc.collection.objects.link(o); out.append(o)
    return out
for o in obs: o.hide_render = False
ef, es = remonta(fixos), remonta(soltos); print("malhas no jogo:", len(ef), "+", len(es))
if fixos: exporta(ef, f"{SAI}/{FASE}.glb")
if es: exporta(es, f"{SAI}/{SOLTOS}.glb")
if fixos: json.dump({"solidos": SOL, "cilindros": CIL, "janelas": JANELAS, "luzes": [l for l in LAMP if l["viva"] or l["gente"]], "chao": CHAO_AREA, "sonda": SONDA_AREA}, open(f"{SAI}/{FASE}.json", "w"))
from PIL import Image
pc, pr = Image.new("RGB", (64, 4)), Image.new("RGB", (64, 4))
for i, k in enumerate(LISOS):
    v = MAT[k]
    for y in range(4): pc.putpixel((i, y), tuple(int(v[2][j:j + 2], 16) for j in (0, 2, 4))); pr.putpixel((i, y), (int(v[3] * 255), int(v[4] * 255), int(v[5] * 255)))
pc.save(SAI + "/tex/paleta.png"); pr.save(SAI + "/tex/paleta_r.png"); MAT["paleta"] = ["paleta", 1, "ffffff", 1, 0, 0, 0]
_mj = SAI + "/materiais.json"; _velho = json.load(open(_mj)) if os.path.exists(_mj) else {"mat": {}, "luz": {}}   # cada fase tem as pichacoes dela: soma, nao troca
json.dump({"mat": _velho["mat"] | MAT, "luz": _velho["luz"] | {k: v[:2] for k, v in LUZ.items()}}, open(_mj, "w"), indent=0)
if "ver" in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=AQUI + "/../build/" + FASE + ".blend")
print("pronto", round(time.time() - t0), "s")
