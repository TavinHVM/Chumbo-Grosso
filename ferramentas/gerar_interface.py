"""Fotografa em 3D (Cycles) as pecas da interface: copo de cerveja em 17 niveis, cigarro, xicara e cartucho.
Uso: python3.13 gerar_interface.py <pasta com copo.glb cigarro.glb xicara.glb cartucho.glb e texturas>"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
E_ = sys.argv[1]; S = os.path.dirname(os.path.abspath(__file__)) + "/../assets/interface/"; TMP = "/tmp/iface_"
def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 220; sc.cycles.use_denoising = False; sc.render.film_transparent = True; sc.cycles.film_transparent_glass = True; sc.cycles.film_transparent_roughness = .3; sc.cycles.max_bounces = 9; sc.cycles.transparent_max_bounces = 16; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.16, .17, .2, 1); sc.render.image_settings.color_mode = 'RGBA'; return sc
def mat(nome, cor=(1, 1, 1), asp=.5, metal=0, vidro=0, ior=1.45, emite=0, tex=None, sss=0):
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*cor, 1); b.inputs["Roughness"].default_value = asp; b.inputs["Metallic"].default_value = metal; b.inputs["Transmission Weight"].default_value = vidro; b.inputs["IOR"].default_value = ior; b.inputs["Subsurface Weight"].default_value = sss
    if emite: b.inputs["Emission Color"].default_value = (*cor, 1); b.inputs["Emission Strength"].default_value = emite
    if tex:
        nt = m.node_tree; i = nt.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{E_}/{tex}_cor.png"); nt.links.new(i.outputs[0], b.inputs["Base Color"]); o = nt.nodes.new("ShaderNodeTexImage"); o.image = bpy.data.images.load(f"{E_}/{tex}_orm.png"); o.image.colorspace_settings.name = 'Non-Color'; s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(o.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs["Roughness"]); nt.links.new(s.outputs[2], b.inputs["Metallic"])
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(f"{E_}/{tex}_nor.png"); n.image.colorspace_settings.name = 'Non-Color'; k = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(n.outputs[0], k.inputs[1]); nt.links.new(k.outputs[0], b.inputs["Normal"])
    return m
def luz(p, alvo, e, tam, cor=(1, 1, 1)):
    l = bpy.data.lights.new("l", 'AREA'); l.energy = e; l.size = tam; l.color = cor; o = bpy.data.objects.new("l", l); o.location = p; o.rotation_euler = (Vector(alvo) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); o.visible_transmission = False; o.visible_camera = False
def camera(p, alvo, orto, w, h):
    sc = bpy.context.scene; c = bpy.data.cameras.new("c"); c.type = 'ORTHO'; c.ortho_scale = orto; o = bpy.data.objects.new("c", c); o.location = p; o.rotation_euler = (Vector(alvo) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o; sc.render.resolution_x = w; sc.render.resolution_y = h
def traz(arq): bpy.ops.import_scene.gltf(filepath=f"{E_}/{arq}.glb"); return {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
def foto(n): bpy.context.scene.render.filepath = S + n + ".png"; bpy.ops.render.render(write_still=True)
def pinta(o, m): o.data.materials.clear(); o.data.materials.append(m); [setattr(p, "use_smooth", True) for p in o.data.polygons]

# copo
sc = limpa(); P = traz("copo"); vf, vd = P["vidro_fora"], P["vidro_dentro"]
bpy.context.view_layer.update(); W = np.array([vd.matrix_world @ v.co for v in vd.data.vertices]); z0, z1 = W[:, 2].min(), W[:, 2].max()
_r = lambda q: np.hypot(*W[np.abs(W[:, 2] - (z0 + (z1 - z0) * q)) < (z1 - z0) * .06, :2].T).max()
r0, r1 = _r(.06), _r(.97); raio = lambda z: r0 + (r1 - r0) * np.clip((z - z0) / (z1 - z0), 0, 1); print("raios", r0, r1, z0, z1)
g = mat("vidro", (.96, .98, .97), .02, vidro=1, ior=1.3); pinta(vf, g); pinta(vd, g); P["cerveja"].hide_render = P["espuma"].hide_render = True
beer = mat("beer", (.62, .30, .035), .05, vidro=.82, ior=1.2); sangue = mat("sg", (.33, .012, .008), .08, vidro=.6, ior=1.2); esp = mat("esp", (.86, .80, .66), .9, sss=.3)
def tigela(a, b, folga, m, n=48):
    zs = np.linspace(a, b, 12); V = []; 
    for z in zs: r = max(raio(z) - folga, .05); V += [(r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(11) for j in range(n)] + [list(range(n))[::-1], [11 * n + j for j in range(n)]]; me = bpy.data.meshes.new("t"); me.from_pydata(V, [], F); o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o); pinta(o, m); o.data.polygons[-1].use_smooth = o.data.polygons[-2].use_smooth = False; return o
h = z1 - z0; meio = (z0 + z1) / 2
luz((-14, -10, 14), (0, 0, meio), 2600, 7, (1, .93, .82)); luz((13, 3, 9), (0, 0, meio), 2200, 5, (.8, .88, 1)); luz((0, 14, 5), (0, 0, meio), 1500, 9)
camera((0, -30, meio + 7.5), (0, 0, meio - .3), 11.4, 180, 240)
for i in (range(17) if len(sys.argv) < 3 else (0, 3, 14)):
    ob = []; k = i / 16
    if k > 0: top = z0 + .15 + (h * .84) * k; e = min(h * .1, h * .84 * k * .5); ob += [tigela(z0 + .12, top - e, .06, sangue if k < .3 else beer), tigela(top - e + .01, top, .05, esp)]
    foto(f"copo_{i:02d}"); [bpy.data.objects.remove(o) for o in ob]
# xicara
sc = limpa(); P = traz("xicara"); pinta(P["xicara"], mat("x", tex="xicara")); pinta(P["cafe"], mat("c", (.02, .008, .003), .05)); luz((-9, -8, 12), (0, 0, 1), 1500, 5, (1, .93, .82)); luz((9, 2, 6), (0, 0, 1), 1200, 4, (.8, .88, 1)); camera((2, -16, 9), (.35, 0, 1.3), 5.6, 200, 160); foto("xicara")
# cartucho
sc = limpa(); P = traz("cartucho"); pinta(P["cartucho"], mat("c", tex="cartucho")); o = P["cartucho"]; bpy.context.view_layer.update(); c = sum((Vector(q) for q in o.bound_box), Vector()) / 8; c = o.matrix_world @ c
luz((-5, -6, 6), c, 700, 2.5, (1, .93, .82)); luz((5, 0, 3), c, 600, 2, (.8, .88, 1)); camera((c.x, c.y - 12, c.z + 1), c, 3.3, 72, 180); foto("cartucho")
# cigarro deitado: filtro, papel e ponta em fotos separadas
sc = limpa(); P = traz("cigarro"); papel = mat("p", (.80, .77, .70), .85); fil = mat("f", (.52, .27, .10), .8); 
bpy.context.view_layer.update(); print({n: ([tuple(round(q, 2) for q in (o.matrix_world @ Vector(b))) for b in (o.bound_box[0], o.bound_box[6])]) for n, o in P.items()})
pinta(P["filtro"], fil); pinta(P["papel"], papel); cz = mat("cz", (.16, .155, .15), .95); br = mat("br", (1, .22, .03), .9, emite=1.6)
import json; o = P["papel"]; b0 = P["filtro"].matrix_world @ Vector(P["filtro"].bound_box[0]); b1 = P["filtro"].matrix_world @ Vector(P["filtro"].bound_box[6])
luz((-6, -8, 9), (4, 0, 0), 1500, 5, (1, .93, .82)); luz((16, -2, 6), (6, 0, 0), 900, 4, (.8, .88, 1))
zc = (b0.z + b1.z) / 2; yc = (b0.y + b1.y) / 2; xf0, xf1 = min(b0.x, b1.x), max(b0.x, b1.x)
p0 = o.matrix_world @ Vector(o.bound_box[0]); p1 = o.matrix_world @ Vector(o.bound_box[6]); px0, px1 = min(p0.x, p1.x), max(p0.x, p1.x); o.location.x += xf1 - px0 * 9 ; o.scale.x = 9
P["cinza"].hide_render = True; bpy.context.view_layer.update(); q = [(o.matrix_world @ Vector(b)).x for b in o.bound_box]; o.location.x += xf1 - min(q) - .02
camera((xf0 + 5.5, yc - 20, zc + 5), (xf0 + 5.5, yc, zc), 11.0, 880, 100); foto("cigarro")
for n in ("filtro", "papel"): P[n].hide_render = True
c = P["cinza"]; c.hide_render = False; q = [(c.matrix_world @ Vector(b)).x for b in c.bound_box]; mx = (min(q) + max(q)) / 2
pinta(c, cz); camera((mx, yc - 20, zc + 5), (mx, yc, zc), 1.6, 128, 100); foto("cinza")
pinta(c, br); foto("brasa")
