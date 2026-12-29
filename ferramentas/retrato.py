"""python3.13 retrato.py [quem] [saida]: retrato oficial a oleo de um personagem inventado -> assets/cenario/tex/<saida>.jpg"""
import bpy, sys, math, os, numpy as np, cv2
from mathutils import Vector
A = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); quem = sys.argv[1] if len(sys.argv) > 1 else "secretario"; saida = sys.argv[2] if len(sys.argv) > 2 else "retrato"
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f"{A}/assets/gente/{quem}.glb"); sc = bpy.context.scene
for m in list(bpy.data.materials):
    N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); nome = "cabeca" if m.name.startswith("Cabeca") else "corpo"
    for suf, ent in (("", "Base Color"), ("_r", "Roughness"), ("_n", "Normal")):
        f = f"{A}/assets/gente/tex/{nome}_{quem}{suf}.jpg"
        if not os.path.exists(f): continue
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f)
        if suf: t.image.colorspace_settings.name = "Non-Color"
        if suf == "_n": nm = N.new("ShaderNodeNormalMap"); L.new(t.outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], b.inputs["Normal"])
        else: L.new(t.outputs[0], b.inputs[ent])
    b.inputs["Metallic"].default_value = 0
for o in bpy.data.objects:
    if o.name.startswith("Icosphere"): o.hide_render = True
cab = bpy.data.objects["Cabeca"]; P = np.array([cab.matrix_world @ v.co for v in cab.data.vertices]); c = (P.min(0) + P.max(0)) / 2; fr = -1   # olha pra -y no Blender
def luz(p, e, t, cor): l = bpy.data.lights.new("l", "AREA"); l.energy, l.size, l.color = e, t, cor; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(c) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
luz((c[0] - 1.1, c[1] - 1.3, c[2] + .8), 34, .6, (1, .86, .66)); luz((c[0] + 1.5, c[1] - .6, c[2] + .1), 5, 1.2, (.55, .68, 1)); luz((c[0] + .5, c[1] + .9, c[2] + .7), 16, .5, (1, .8, .55))
bpy.ops.mesh.primitive_plane_add(size=6, location=(c[0], c[1] + 1.4, c[2]), rotation=(math.pi / 2, 0, 0)); m = bpy.data.materials.new("fundo"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.035, .030, .018, 1); bpy.context.object.data.materials.append(m)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.04, .045, .05, 1)
cam = bpy.data.cameras.new("c"); cam.lens = 85; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); co.location = (c[0] - .24, c[1] - 1.72, c[2] + .02); co.rotation_euler = (Vector((c[0], c[1], c[2] - .085)) - co.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = co
sc.render.engine = "CYCLES"; sc.cycles.samples = 64; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 768, 1000; sc.view_settings.view_transform = "AgX"; sc.render.filepath = "/tmp/retrato.png"; bpy.ops.render.render(write_still=True)
i = cv2.imread("/tmp/retrato.png").astype(np.float32) / 255; r = np.random.default_rng(3); h, wd = i.shape[:2]
def kuwahara(im, k):   # pincelada: cada ponto pega a media do quadrante mais liso
    g = im.mean(-1); m1 = cv2.blur(im, (k, k)); v = cv2.blur(g * g, (k, k)) - cv2.blur(g, (k, k)) ** 2; o = k // 2; S, W = [], []
    for dy, dx in ((-o, -o), (-o, o), (o, -o), (o, o)): M = np.float32([[1, 0, dx], [0, 1, dy]]); S.append(cv2.warpAffine(m1, M, (wd, h), borderMode=cv2.BORDER_REFLECT)); W.append(cv2.warpAffine(v, M, (wd, h), borderMode=cv2.BORDER_REFLECT))
    q = np.argmin(np.stack(W), 0); return np.take_along_axis(np.stack(S), q[None, ..., None], 0)[0]
i = np.clip((i - .02) * 1.25, 0, 1); t = kuwahara(kuwahara(i, 7), 5); t = t * .72 + i * .28
n = cv2.GaussianBlur(r.random((h, wd)).astype(np.float32), (0, 0), 1.6); n2 = cv2.resize(r.random((h // 40, wd // 6)).astype(np.float32), (wd, h), interpolation=cv2.INTER_CUBIC); t *= (1 + (n - .5) * .55 + (n2 - .5) * .10)[..., None]
tela = .5 + .25 * np.sin(np.arange(wd) * 2.1)[None] + .25 * np.sin(np.arange(h) * 2.1)[:, None]; t *= (.965 + .05 * tela)[..., None]
sub = cv2.Subdiv2D((0, 0, wd, h)); [sub.insert((float(x), float(y))) for x, y in zip(r.uniform(1, wd - 1, 900), r.uniform(1, h - 1, 900))]; cr = np.zeros((h, wd), np.uint8)
for f in sub.getVoronoiFacetList([])[0]: cv2.polylines(cr, [f.astype(np.int32)], True, 255, 1, cv2.LINE_AA)
yy, xx = np.mgrid[0:h, 0:wd].astype(np.float32); vg = np.clip(1.15 - .75 * (((xx / wd - .5) / .62) ** 2 + ((yy / h - .46) / .66) ** 2), .25, 1); cr = cr.astype(np.float32) / 255 * np.clip(cv2.GaussianBlur(r.random((h // 60 + 1, wd // 60 + 1)).astype(np.float32), (0, 0), .8).repeat(60, 0).repeat(60, 1)[:h, :wd] * 1.6 - .5, 0, 1)
t = t * vg[..., None] * (1 - .28 * cv2.GaussianBlur(cr, (0, 0), .7))[..., None]; t = t * np.array([.74, .93, 1.0], np.float32); cv2.imwrite(f"{A}/assets/cenario/tex/{saida}.jpg", (np.clip(t, 0, 1) * 255).astype(np.uint8), [1, 92])
