"""Fotografa no Blender (Cycles) uma peca do modelador sem gerar a fase. Uso: python ver_peca.py saida.png "codigo" [olho x,y,z] [alvo x,y,z] [largura] [luz=dia|noite]"""
import sys, os, math; AQUI = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, AQUI); _arg = sys.argv[:]
fonte = open(AQUI + "/gerar_fase.py").read(); corte = fonte.index("for q_ in PARTES[FASE]"); sys.argv = ["x", "objetos", AQUI + "/fontes"]; __file__ = AQUI + "/gerar_fase.py"; exec(compile(fonte[:corte], "gf", "exec")); MAT["vidro"] = ["vidro", 1, "9fb0b0", .05, 0, 0, 0]; MAT["folhagem"] = ["alfa", 1, "folhagem", .7, 0, 0, 0]
exec(open(AQUI + "/comum_rua.py").read()); exec(_arg[2]); saida, olho, alvo, larg = _arg[1], [float(v) for v in (_arg[3] if len(_arg) > 3 else "4,1.8,4").split(",")], [float(v) for v in (_arg[4] if len(_arg) > 4 else "0,.6,0").split(",")], int(_arg[5]) if len(_arg) > 5 else 960
def _c(n): return (.03, .05, .02) if n == "folhagem" else (.02, .025, .03) if n == "vidro" else cores(n)
obs = objetos(_c); print("tri", sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)); TX = AQUI + "/../assets/texturas/"
for mt in bpy.data.materials:
    if not mt.use_nodes or mt.name not in MAT: continue
    t = MAT[mt.name]; b = mt.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = max(.06, t[3]) if len(t) > 3 else .8; b.inputs["Metallic"].default_value = t[4] if len(t) > 4 else 0; b.inputs["Specular IOR Level"].default_value = .5; b.inputs["Coat Weight"].default_value = t[5] if len(t) > 5 else 0
    if mt.name == "vidro": b.inputs["Transmission Weight"].default_value = 1; b.inputs["Base Color"].default_value = (.7, .8, .8, 1); b.inputs["IOR"].default_value = 1.02
    elif t[0] and os.path.exists(TX + t[0] + ".jpg"):
        N = mt.node_tree.nodes; L = mt.node_tree.links; im = N.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(TX + t[0] + ".jpg", check_existing=True); uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UV"; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / t[1], 1 / t[1], 1); mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*[min(1, 1.9 * v) for v in linear(t[2])], 1); L.new(uv.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], im.inputs[0]); L.new(im.outputs[0], mx.inputs[6]); L.new(mx.outputs[2], b.inputs["Base Color"])
    elif mt.name == "folhagem":
        N = mt.node_tree.nodes; L = mt.node_tree.links; im = N.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(AQUI + "/../assets/cenario/tex/folhagem.png"); uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UV"; L.new(uv.outputs[0], im.inputs[0]); L.new(im.outputs[0], b.inputs["Base Color"]); L.new(im.outputs[1], b.inputs["Alpha"])
from mathutils import Vector as Ve
sc = bpy.context.scene; W_ = bpy.data.worlds.new("w"); sc.world = W_; W_.use_nodes = True; W_.node_tree.nodes["Background"].inputs[0].default_value = (.42, .47, .55, 1); W_.node_tree.nodes["Background"].inputs[1].default_value = .55
bpy.ops.mesh.primitive_plane_add(size=80); ch = bpy.context.object; m_ = bpy.data.materials.new("ch"); m_.use_nodes = True; m_.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.09, .09, .09, 1); m_.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .55; ch.data.materials.append(m_)
def ar(p, e, t, alvo_): l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = t; o = bpy.data.objects.new("a", l); o.location = p; sc.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Ve(alvo_) - Ve(p)).to_track_quat('-Z', 'Y')
b_ = lambda p: (p[0], -p[2], p[1]); A_ = b_(alvo); k_ = max(3., math.dist(olho, alvo)); ar((A_[0] + k_, A_[1] - k_ * .8, k_ * 1.3), 38 * k_ * k_, k_ * .7, A_); ar((A_[0] - k_, A_[1] + k_ * .6, k_), 14 * k_ * k_, k_ * .4, A_)
c = bpy.data.cameras.new("c"); c.lens = 42; co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); co.location = b_(olho); co.rotation_mode = 'QUATERNION'; co.rotation_quaternion = (Ve(A_) - Ve(b_(olho))).to_track_quat('-Z', 'Y'); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get("AMOSTRAS", 48)); sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x = larg; sc.render.resolution_y = larg * 9 // 16; sc.render.filepath = os.path.abspath(saida)
try: pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(d, "use", True) for d in pr.devices]; sc.cycles.device = 'GPU' if any(d.type == 'OPTIX' for d in pr.devices) else 'CPU'
except Exception as e: pass
bpy.ops.render.render(write_still=True)
