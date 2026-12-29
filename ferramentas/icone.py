"""Icone do executavel: cartucho doze de chumbo grosso, com os bagos no pe. Uso: python icone.py <saida.png> [amostras]   (Blender como modulo)"""
import bpy, math, sys, random
from mathutils import Vector
SAI = sys.argv[1]; AM = int(sys.argv[2]) if len(sys.argv) > 2 else 512
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = AM; sc.cycles.use_denoising = True
p = bpy.context.preferences.addons["cycles"].preferences
for d in ("OPTIX", "CUDA"):
    try: p.compute_device_type = d; p.get_devices()
    except TypeError: continue
    if any(q.type == d for q in p.devices): sc.cycles.device = "GPU"; [setattr(q, "use", q.type == d) for q in p.devices]; break
def mat(n, **k):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    for a, v in k.items(): b.inputs[a.replace("_", " ")].default_value = v
    return m, b, m.node_tree
def torno(nome, perfil, n=128, m=None, onda=None):
    V, F = [], []
    for r, z in perfil:
        for i in range(n):
            a = 2 * math.pi * i / n; q = r + (onda(a, z, r) if onda else 0); V.append((q * math.cos(a), q * math.sin(a), z))
    for j in range(len(perfil) - 1):
        for i in range(n): F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    me = bpy.data.meshes.new(nome); me.from_pydata(V, [], F); me.polygons.foreach_set("use_smooth", [True] * len(F)); o = bpy.data.objects.new(nome, me); sc.collection.objects.link(o); o.data.materials.append(m); return o
latao, b, t = mat("latao", Base_Color=(.86, .52, .16, 1), Metallic=1., Roughness=.24)
n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 9; n.inputs["Detail"].default_value = 8; r = t.nodes.new("ShaderNodeMapRange"); r.inputs[3].default_value = .16; r.inputs[4].default_value = .42; t.links.new(n.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs["Roughness"])
plast, b, t = mat("plastico", Base_Color=(.62, .012, .010, 1), Roughness=.30, Coat_Weight=.6, Coat_Roughness=.12, Subsurface_Weight=.12)
b.inputs["Subsurface Radius"].default_value = (.5, .05, .03)
chumbo, b, t = mat("chumbo", Base_Color=(.20, .21, .235, 1), Metallic=1., Roughness=.38)
n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 5; n.inputs["Detail"].default_value = 6; u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .25; t.links.new(n.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"])
grupo = bpy.data.objects.new("cartucho", None); sc.collection.objects.link(grupo)
base = torno("base", [(0, .02), (.60, .02), (.66, 0), (1.10, 0), (1.17, .05), (1.17, .15), (1.10, .20), (1.00, .24), (1.00, 1.18), (1.02, 1.22), (1.02, 1.30), (.985, 1.33), (.985, 1.36)], m=latao)
corpo = torno("corpo", [(.975, 1.30), (.985, 1.36)] + [(.985, 1.36 + i * .06) for i in range(1, 38)] + [(.975, 3.66), (.93, 3.74), (.86, 3.77)], m=plast, n=256, onda=lambda a, z, r: .018 * math.cos(a * 34) if z < 3.6 else 0)
# boca fechada em estrela de seis dobras
V = lambda a, z, r: 0
topo = torno("topo", [(.86, 3.77), (.80, 3.755), (.55, 3.70), (.28, 3.655), (.06, 3.635), (0, 3.635)], m=plast, n=192)
for v in topo.data.vertices:
    q = math.hypot(v.co.x, v.co.y); a = math.atan2(v.co.y, v.co.x); d = abs(((a * 6 / (2 * math.pi)) % 1) - .5) * 2; v.co.z -= .11 * max(0, 1 - d * 3.4) * min(1, q / .3) * min(1, (.86 - q) / .16 + .15)
for o in (base, corpo, topo): o.parent = grupo
grupo.rotation_euler = (math.radians(27), math.radians(17), math.radians(15)); grupo.location = (-.12, 0, 0)
random.seed(4)
for x, y, z, q in ((1.36, -.50, .36, .36), (.72, -1.18, .36, .36), (1.96, -1.02, .36, .36)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=q, location=(x, y, z)); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(chumbo)
def luz(pos, alvo, cor, w, tam):
    l = bpy.data.lights.new("l", "AREA"); l.energy = w; l.color = cor; l.size = tam; o = bpy.data.objects.new("l", l); o.location = pos; o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
luz((-5, -5, 5.5), (0, 0, 2), (1, .86, .68), 720, 2.2); luz((5.5, -1.2, 3.4), (0, 0, 2), (.35, .52, 1), 620, 1.6); luz((1.5, 5, 5), (0, 0, 2.2), (1, .75, .5), 900, 1.8); luz((-.5, -7, .8), (.4, 0, 1.2), (1, .9, .8), 120, 5)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .055, .07, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .9
c = bpy.data.cameras.new("c"); c.lens = 86; o = bpy.data.objects.new("c", c); o.location = (.42, -11.4, 3.3); o.rotation_euler = (Vector((.50, 0, 1.62)) - o.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); sc.camera = o
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 1024; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = .5; sc.render.image_settings.color_mode = "RGBA"; sc.render.filepath = SAI; bpy.ops.render.render(write_still=True)
