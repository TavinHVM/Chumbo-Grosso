"""Acabamento das armas: junta as pecas do modelador, abre UV, arredonda quina e assa cor, desgaste e relevo numa textura so.
Uso: python gerar_fase.py armas <fontes> [so=ak,doze] [px=2048] [am=48]     (precisa de Blender 5 como modulo; usa a placa de video se tiver)"""
import random
from mathutils.bvhtree import BVHTree
from mathutils import Vector
ARG = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
PX = int(ARG.get("px", 2048)); AM = int(ARG.get("am", 32)); SAIDA = os.path.abspath(AQUI + "/../assets/armas"); os.makedirs(SAIDA + "/tex", exist_ok=True)
# canto e tamanho da gravacao na lateral (unidade do modelador) e a casa dela em cunhos.png
CUNHO = {"revolver": (0, .905, .425, .40, .125), "doze": (1, -.30, .53, .62, .235), "metralha": (2, -.47, .60, .50, .19), "aguia": (3, .801, .54, .59, .13), "ak": (4, -.594, .511, .413, .161), "spas": (5, -.299, .73, .634, .234),
 "thompson": (6, -.38, .571, .752, .201), "m4": (7, -.337, .695, .586, .194), "scar": (9, -.43, .722, .675, .215)}
TIPOS = ["revolver", "aguia", "doze", "spas", "metralha", "thompson", "ak", "m4", "scar"]
if "so" in ARG: TIPOS = ARG["so"].split(",")
# cor crua (linear), aspereza, metal, quanto gasta na quina, cor do gasto, aspereza do gasto
NU = (.47, .455, .44)
ACAB = {
 "oxidado": ((.088, .094, .108), .34, 1, .85, NU, .30), "fosfato": ((.098, .100, .100), .56, 1, .60, NU, .36), "preto": ((.010, .010, .011), .62, 0, 0, NU, .5),
 "aco": ((.40, .39, .375), .33, 1, .5, (.6, .59, .57), .22), "niquel": ((.50, .485, .46), .27, 1, .45, (.66, .65, .62), .2), "latao": ((.46, .30, .115), .34, 1, .5, (.72, .52, .24), .24), "cobre": ((.40, .17, .08), .4, 1, .4, (.6, .3, .15), .3),
 "polimero": ((.021, .021, .022), .60, 0, .5, (.050, .049, .047), .42), "borracha": ((.017, .016, .016), .86, 0, .3, (.035, .033, .031), .8),
 "areia": ((.215, .160, .098), .66, 0, .55, (.36, .29, .20), .5), "oliva": ((.060, .072, .040), .62, 0, .5, (.13, .14, .09), .5),
 "nogueira": ((.150, .066, .028), .44, 0, .55, (.30, .165, .080), .60), "coronha": ((.190, .062, .022), .40, 0, .55, (.34, .165, .070), .58), "cabo": ((.105, .036, .017), .40, 0, .5, (.23, .105, .050), .55), "coronha_e": ((.06, .03, .016), .6, 0, .3, (.2, .1, .05), .6),
 "lente": ((.010, .014, .030), .05, 0, 0, NU, .05), "barbante": ((.26, .20, .12), .95, 0, .2, (.34, .28, .18), .95),
}
LENHO = {"nogueira", "coronha", "cabo", "coronha_e"}

class Nos:
    """conta de no em no, pra escrever material como quem escreve formula"""
    def __init__(s, mat): s.t = mat.node_tree; s.t.nodes.clear()
    def no(s, tipo, **k):
        n = s.t.nodes.new(tipo)
        for a, v in k.items(): setattr(n, a, v)
        return n
    def liga(s, de, para):
        if isinstance(de, (int, float)): para.default_value = float(de) if para.type == "VALUE" else (de, de, de, 1) if para.type == "RGBA" else (de, de, de)
        elif isinstance(de, tuple): para.default_value = (*de, 1) if para.type == "RGBA" else de
        else: s.t.links.new(de, para)
    def m(s, op, a, b=0., c=0.):
        n = s.no("ShaderNodeMath", operation=op); [s.liga(v, n.inputs[i]) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def rampa(s, v, a, b, x=0., y=1.):
        n = s.no("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); [s.liga(q, n.inputs[i]) for i, q in enumerate((v, a, b, x, y))]; return n.outputs[0]
    def mix(s, f, a, b, modo="MIX"):
        n = s.no("ShaderNodeMix", data_type="RGBA", blend_type=modo); s.liga(f, n.inputs[0]); s.liga(a, n.inputs[6]); s.liga(b, n.inputs[7]); return n.outputs[2]
    def fmix(s, f, a, b): return s.m("ADD", s.m("MULTIPLY", a, s.m("SUBTRACT", 1., f)), s.m("MULTIPLY", b, f))
    def ruido(s, esc, det=4., rug=.55, dist=0., estica=(1, 1, 1), gira=(0, 0, 0), sem=0.):
        mp = s.no("ShaderNodeMapping"); s.liga(s.obj, mp.inputs[0]); mp.inputs[1].default_value = (sem * 3.7, sem * 1.3, sem * 2.9); mp.inputs[2].default_value = gira; mp.inputs[3].default_value = estica
        n = s.no("ShaderNodeTexNoise"); s.t.links.new(mp.outputs[0], n.inputs["Vector"]); n.inputs["Scale"].default_value = esc; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = rug; n.inputs["Distortion"].default_value = dist; return n.outputs[0]

def material(nome, tipo, imgs):
    """devolve (material, dicionario de saidas) com cor, aspereza, metal, oclusao e normal"""
    cor, asp, metal, gasta, cg, ag = ACAB.get(nome, ((.2, .2, .2), .6, 0, .3, NU, .5)); mt = bpy.data.materials.new(nome); mt.use_nodes = True; n = Nos(mt)
    tc = n.no("ShaderNodeTexCoord"); n.obj = tc.outputs["Object"]; sem = (sum(map(ord, tipo + nome)) % 97) * .31
    geo = n.no("ShaderNodeNewGeometry"); xyz = n.no("ShaderNodeSeparateXYZ"); n.t.links.new(n.obj, xyz.inputs[0]); X, Y, Z = xyz.outputs; nx = n.no("ShaderNodeSeparateXYZ"); n.t.links.new(geo.outputs["Normal"], nx.inputs[0]); NZ = nx.outputs[2]
    # quina viva (por dentro) e canto fundo (por fora)
    dq = n.no("ShaderNodeAmbientOcclusion", inside=True, samples=16); dq.inputs["Distance"].default_value = .016; quina = n.m("SUBTRACT", 1., dq.outputs["AO"])
    dl = n.no("ShaderNodeAmbientOcclusion", inside=True, samples=16); dl.inputs["Distance"].default_value = .055; quina2 = n.m("SUBTRACT", 1., dl.outputs["AO"])
    df = n.no("ShaderNodeAmbientOcclusion", samples=16); df.inputs["Distance"].default_value = .05; fundo = n.m("SUBTRACT", 1., df.outputs["AO"])
    da = n.no("ShaderNodeAmbientOcclusion", samples=16); da.inputs["Distance"].default_value = .55; ao = da.outputs["AO"]
    grosso = n.ruido(2.2, 5, .6, sem=sem); medio = n.ruido(11, 6, .62, sem=sem + 3); fino = n.ruido(70, 4, .6, sem=sem + 5); graud = n.ruido(260, 2, .5, sem=sem + 7)
    risco = n.m("MAXIMUM", n.rampa(n.ruido(9, 3, .5, .15, (1, 26, 26), (.0, .12, .10), sem), .66, .74), n.m("MULTIPLY", n.rampa(n.ruido(8, 3, .5, .2, (22, 1.4, 22), (.3, .1, .55), sem + 9), .69, .76), .7))
    altura = 0.; c = cor; r = asp; me = float(metal)
    if nome in LENHO:
        # veio de verdade, da foto da tabua, correndo no comprido da peca (no cabo, de cima pra baixo)
        mp = n.no("ShaderNodeMapping"); n.t.links.new(n.obj, mp.inputs[0]); mp.inputs[1].default_value = (sem * .37, sem * .19, sem * .11); mp.inputs[2].default_value = (.12, .05, .06 if nome != "cabo" else math.radians(68)); mp.inputs[3].default_value = (.42,) * 3 if nome != "cabo" else (.8,) * 3
        im = n.no("ShaderNodeTexImage", image=imgs["lenho_b" if nome == "coronha" else "lenho_a"], projection="BOX", projection_blend=.25); n.t.links.new(mp.outputs[0], im.inputs[0]); q = im.outputs[0]
        e_ = (.8, 17, 17) if nome != "cabo" else (17, .8, 17); poro = n.rampa(n.ruido(13, 3, .6, .1, e_, (0, .03, .04), sem + 2), .58, .74)
        c = n.mix(n.rampa(q, .05, .95), tuple(v * .34 for v in cor), tuple(min(1, v * 1.65) for v in cor)); c = n.mix(n.m("MULTIPLY", poro, .55), c, tuple(v * .20 for v in cor)); c = n.mix(n.rampa(grosso, .35, .75, 0, .5), c, tuple(v * .45 for v in cor))
        r = n.m("ADD", n.m("ADD", asp, n.m("MULTIPLY", poro, .24)), n.m("MULTIPLY", n.m("SUBTRACT", medio, .5), .28)); altura = n.m("MULTIPLY", poro, -.0011)
        amassado = n.rampa(n.ruido(5.5, 2, .4, sem=sem + 12), .68, .80); altura = n.m("ADD", altura, n.m("MULTIPLY", amassado, -.0022)); c = n.mix(n.m("MULTIPLY", amassado, .35), c, tuple(v * .35 for v in cor))
        if nome == "cabo":   # xadrez entalhado no miolo do cabo, dos dois lados
            u = n.m("ADD", n.m("MULTIPLY", X, .866), n.m("MULTIPLY", Y, .5)); v = n.m("SUBTRACT", n.m("MULTIPLY", X, .866), n.m("MULTIPLY", Y, .5)); f = lambda a: n.m("PINGPONG", n.m("MULTIPLY", a, 62.), 1.); losango = n.m("MULTIPLY", f(u), f(v))
            ex = n.m("DIVIDE", n.m("SUBTRACT", X, n.m("SUBTRACT", n.m("MULTIPLY", Y, .46), .055)), .125); ey = n.m("DIVIDE", n.m("ADD", Y, .345), .27); dentro_ = n.m("MULTIPLY", n.rampa(n.m("ADD", n.m("POWER", n.m("ABSOLUTE", ex), 2.6), n.m("POWER", n.m("ABSOLUTE", ey), 2.6)), 1.0, .90), n.rampa(n.m("ABSOLUTE", NZ), .45, .6))
            altura = n.m("ADD", altura, n.m("MULTIPLY", dentro_, n.m("MULTIPLY", n.m("SUBTRACT", losango, 1.), .0062))); c = n.mix(n.m("MULTIPLY", dentro_, n.rampa(losango, .55, .05, 0, .8)), c, tuple(v * .12 for v in cor)); r = n.m("ADD", r, n.m("MULTIPLY", dentro_, .1))
    elif metal:
        c = n.mix(n.rampa(grosso, .30, .75, 0, .55), cor, tuple(a * b for a, b in zip(cor, (.62, .60, .58) if nome not in ("latao",) else (.6, .48, .4)))); c = n.mix(n.rampa(medio, .58, .74, 0, .28), c, (cor[0] * 1.25 + .03, cor[1] * .95 + .012, cor[2] * .7))
        r = n.m("ADD", n.m("ADD", asp, n.m("MULTIPLY", n.m("SUBTRACT", medio, .5), .42)), n.m("MULTIPLY", n.m("SUBTRACT", grosso, .5), .20)); altura = n.m("MULTIPLY", graud, .00028 if nome != "fosfato" else .0011)
        c = n.mix(n.m("MULTIPLY", risco, .30), c, cg); r = n.m("ADD", r, n.m("MULTIPLY", risco, .10)); altura = n.m("ADD", altura, n.m("MULTIPLY", risco, -.0005))
    else:
        c = n.mix(n.rampa(medio, .35, .75, 0, .5), cor, tuple(v * .66 for v in cor)); r = n.m("ADD", asp, n.m("MULTIPLY", n.m("SUBTRACT", medio, .5), .30))
        if nome in ("polimero", "areia", "oliva", "borracha"): altura = n.m("MULTIPLY", graud, .0026); c = n.mix(n.m("MULTIPLY", risco, .22), c, cg)
        if nome in ("areia", "oliva"): c = n.mix(n.rampa(grosso, .42, .72, 0, .55), c, (.085, .062, .040))
    if gasta:   # quina gasta: so onde a mao, o coldre e a parede alcancam
        g = n.m("MULTIPLY", n.rampa(n.m("ADD", quina, n.m("MULTIPLY", n.m("SUBTRACT", fino, .5), .55)), .30, .62), n.rampa(n.m("ADD", grosso, n.m("MULTIPLY", n.m("SUBTRACT", medio, .5), .7)), .30, .62)); g = n.m("MULTIPLY", n.m("MAXIMUM", g, n.m("MULTIPLY", n.rampa(n.m("ADD", quina2, n.m("MULTIPLY", n.m("SUBTRACT", medio, .5), .9)), .42, .80), .42)), gasta)
        c = n.mix(g, c, cg); r = n.fmix(g, r, ag)
    if tipo in CUNHO and nome in ("oxidado", "fosfato", "niquel", "areia", "aco"):
        k, x0, y1, w, h = CUNHO[tipo]; lado = n.rampa(NZ, -.01, .01); u = n.m("DIVIDE", n.m("SUBTRACT", X, x0), w); u = n.fmix(lado, n.m("SUBTRACT", 1., u), u); v = n.m("DIVIDE", n.m("SUBTRACT", y1, Y), h)
        den = n.m("MULTIPLY", n.m("MULTIPLY", n.m("MULTIPLY", n.m("GREATER_THAN", u, .002), n.m("LESS_THAN", u, .998)), n.m("MULTIPLY", n.m("GREATER_THAN", v, .002), n.m("LESS_THAN", v, .998))), n.m("GREATER_THAN", n.m("ABSOLUTE", NZ), .8))
        cb = n.no("ShaderNodeCombineXYZ"); n.liga(n.m("DIVIDE", n.m("ADD", u, float(k % 2)), 2.), cb.inputs[0]); n.liga(n.m("SUBTRACT", 1., n.m("DIVIDE", n.m("ADD", v, float(k // 2)), 6.)), cb.inputs[1]); im = n.no("ShaderNodeTexImage", image=imgs["cunhos"], extension="CLIP"); n.t.links.new(cb.outputs[0], im.inputs[0])
        s_ = n.m("MULTIPLY", im.outputs[1], den); altura = n.m("ADD", altura, n.m("MULTIPLY", s_, -.0045)); c = n.mix(n.m("MULTIPLY", s_, .62), c, tuple(v * .35 for v in cor) if nome not in ("areia",) else (.03, .025, .02)); r = n.m("ADD", r, n.m("MULTIPLY", s_, .2))
    # sujeira e oleo velho no canto
    s_ = n.m("MULTIPLY", n.rampa(n.m("ADD", fundo, n.m("MULTIPLY", n.m("SUBTRACT", medio, .5), .5)), .38, .85), .80); c = n.mix(s_, c, (.020, .016, .012)); r = n.fmix(s_, r, .82); me = n.fmix(n.m("MULTIPLY", s_, .75), me, 0.)
    r = n.m("MINIMUM", n.m("MAXIMUM", r, .08), 1.)
    chan = n.no("ShaderNodeBevel", samples=12); chan.inputs[0].default_value = .0075 if nome not in LENHO else .012
    if not isinstance(altura, float): b = n.no("ShaderNodeBump"); b.inputs["Strength"].default_value = 1.; b.inputs["Distance"].default_value = 1.; n.liga(altura, b.inputs["Height"]); n.t.links.new(chan.outputs[0], b.inputs["Normal"]); nor = b.outputs[0]
    else: nor = chan.outputs[0]
    orm = n.no("ShaderNodeCombineColor"); n.liga(n.m("POWER", ao, 1.15), orm.inputs[0]); n.liga(r, orm.inputs[1]); n.liga(me, orm.inputs[2])
    em = n.no("ShaderNodeEmission"); di = n.no("ShaderNodeBsdfDiffuse"); n.liga(nor, di.inputs["Normal"]); out = n.no("ShaderNodeOutputMaterial"); return mt, dict(n=n, cor=c, orm=orm.outputs[0], em=em, di=di, out=out)

def malha_da_arma(tipo):
    grupos = sorted({g for g, _ in baldes if g == "arma_" + tipo or g.startswith(f"arma_{tipo}_")}); V, F, MI, GI, mats = [], [], [], [], []; n = 0
    for gi, g in enumerate(grupos):
        for (g2, mat), b in baldes.items():
            if g2 != g: continue
            if mat not in mats: mats.append(mat)
            v = np.concatenate(b[0]); V.append(v); F += [[i + n for i in f] for f in b[1]]; MI += [mats.index(mat)] * len(b[1]); GI += [gi] * len(b[1]); n += len(v)
    return grupos, np.concatenate(V), F, np.array(MI), np.array(GI), mats

def tira_escondido(V, F, GI):
    """face enterrada dentro de outra peca do mesmo grupo so gasta textura"""
    import trimesh
    r_ = np.random.default_rng(3); D = r_.normal(size=(56, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; fica = np.zeros(len(F), bool)
    for g in set(GI.tolist()):
        ids = np.where(GI == g)[0]; T = np.array([(F[i][0], F[i][k], F[i][k + 1]) for i in ids for k in range(1, len(F[i]) - 1)]); tm = trimesh.Trimesh(V, T, process=False); O, dono = [], []; NN = []
        for i in ids:
            P = V[F[i]]; c = P.mean(0); nn = np.zeros(3)
            for k in range(1, len(P) - 1): nn += np.cross(P[k] - P[0], P[k + 1] - P[0])
            L = np.linalg.norm(nn)
            if L < 1e-12: continue
            nn /= L; pts = [c] + [c + (q - c) * .9 for q in P[:: max(1, len(P) // 8)]] + [c + (q - c) * .5 for q in P[:: max(1, len(P) // 4)]]; O += [p + nn * 6e-4 for p in pts]; dono += [i] * len(pts); NN += [nn] * len(pts)
        O, dono, NN = np.array(O), np.array(dono), np.array(NN)
        for d in D:
            s = np.sign(NN @ d); dd = s[:, None] * d; ok = (np.abs(NN @ d) > .05) & ~fica[dono]
            if ok.any(): h = tm.ray.intersects_any(O[ok], dd[ok]); fica[dono[ok][~h]] = True
    return fica

def forja(tipo):
    t0 = __import__("time").time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = AM; sc.cycles.use_denoising = False
    pr = bpy.context.preferences.addons["cycles"].preferences
    for d in ("OPTIX", "CUDA", "NONE"):
        try: pr.compute_device_type = d; pr.get_devices()
        except TypeError: continue
        if d != "NONE" and any(q.type == d for q in pr.devices): sc.cycles.device = "GPU"; [setattr(q, "use", q.type == d) for q in pr.devices]; break
    grupos, V, F, MI, GI, mats = malha_da_arma(tipo); fica = tira_escondido(V, F, GI); F = [f for f, k in zip(F, fica) if k]; MI, GI = MI[fica], GI[fica]
    me = bpy.data.meshes.new(tipo); me.from_pydata(V.tolist(), [], F); ob = bpy.data.objects.new(tipo, me); sc.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    imgs = {"cunhos": bpy.data.images.load(AQUI + "/../assets/texturas/cunhos.png"), **{k: bpy.data.images.load(f"{AQUI}/materia/{k}.jpg") for k in ("lenho_a", "lenho_b")}}; [setattr(imgs[k].colorspace_settings, "name", "Non-Color") for k in ("lenho_a", "lenho_b")]; sai = []
    for q in mats: mt, s = material(q, tipo, imgs); me.materials.append(mt); sai.append(s)
    at = me.attributes.new("grupo", "INT", "FACE"); at.data.foreach_set("value", GI); me.polygons.foreach_set("material_index", MI); me.validate(); me.update()
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.delete_loose(); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.quads_convert_to_tris(quad_method="BEAUTY", ngon_method="BEAUTY"); bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(48), island_margin=0., area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method="ADD", margin=3. / PX, shape_method="CONVEX"); bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); a3 = a2 = 0.
    for p in me.polygons:
        i, j, k = p.loop_indices; a3 += p.area; a2 += abs(np.cross(uv[j] - uv[i], uv[k] - uv[i])) / 2 if False else abs((uv[j] - uv[i])[0] * (uv[k] - uv[i])[1] - (uv[j] - uv[i])[1] * (uv[k] - uv[i])[0]) / 2
    print(tipo, "escondidas em", round(__import__("time").time() - t0, 1), "s | tri", len(me.polygons), "de", len(fica), "| UV cheia", round(a2, 2), "| texel por mm", round(math.sqrt(a2 / a3) * PX / 100, 2))
    sc.render.bake.margin = 6; sc.render.bake.margin_type = "EXTEND"; sc.render.bake.use_clear = True
    def assa(nome, modo, cs, prof=False):
        im = bpy.data.images.new(nome, PX, PX, alpha=False, float_buffer=prof); im.colorspace_settings.name = cs
        for s in sai:
            n = s["n"]; tx = n.no("ShaderNodeTexImage", image=im); n.t.nodes.active = tx; [q.select_set(False) if hasattr(q, "select_set") else setattr(q, "select", False) for q in n.t.nodes]; tx.select = True
            if modo == "NORMAL": n.t.links.new(s["di"].outputs[0], s["out"].inputs[0])
            else: n.liga(s[modo], s["em"].inputs[0]); n.t.links.new(s["em"].outputs[0], s["out"].inputs[0])
        bpy.ops.object.bake(type="NORMAL" if modo == "NORMAL" else "EMIT", normal_space="TANGENT") if modo == "NORMAL" else bpy.ops.object.bake(type="EMIT")
        a = np.empty(PX * PX * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(PX, PX, 4)[::-1, :, :3]
    from PIL import Image
    def salva(a, n): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{SAIDA}/tex/{tipo}{n}.jpg", quality=93, subsampling=0)
    c = assa("cor", "cor", "Non-Color", True); salva(np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055), ""); salva(assa("orm", "orm", "Non-Color"), "_r"); salva(assa("nor", "NORMAL", "Non-Color"), "_n")
    # uma malha por peca que anda, tudo no mesmo material
    me.materials.clear(); m1 = bpy.data.materials.new("arma"); me.materials.append(m1); me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), int)); gi = np.empty(len(me.polygons), int); me.attributes["grupo"].data.foreach_get("value", gi); obs = []
    for i, g in enumerate(grupos):
        m2 = me.copy(); o2 = bpy.data.objects.new(g.replace("arma_" + tipo, "") .strip("_") or "corpo", m2); sc.collection.objects.link(o2); bm = bmesh.new(); bm.from_mesh(m2); la = bm.faces.layers.int["grupo"]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[la] != i], context="FACES"); bm.to_mesh(m2); bm.free(); m2.attributes.remove(m2.attributes["grupo"]); obs.append(o2)
    bpy.data.objects.remove(ob); [o.select_set(True) for o in obs]
    bpy.ops.export_scene.gltf(filepath=f"{SAIDA}/{tipo}.glb", export_yup=False, export_materials="PLACEHOLDER", export_tangents=True, export_animations=False, use_selection=True); print(tipo, "pecas", [o.name for o in obs], round(__import__("time").time() - t0, 1), "s")
for t_ in TIPOS: forja(t_)
