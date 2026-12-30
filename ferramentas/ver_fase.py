# ---------------------------------------------------------------- foto de conferencia da malha, sem assar: textura, lampada da fase e olho na altura de quem joga. Nao e a luz do jogo, e so pra olhar composicao, buraco e escala
# VISTAS="nome:x,y,z:olha x,y,z:lente;..."  python3.13 ferramentas/gerar_fase.py hotel ferramentas/fontes rapido olha      sai em $SAIDA/<fase>_<nome>.png
import time
from mathutils import Vector as Ve
MAT["folhagem"] = ["alfa", 1, "folhagem", .7, 0, 0, 0]; MAT["vidro"] = ["vidro", 1, "9fb0b0", .05, 0, 0, 0]; MAT["carimbo"] = ["", 1, "6a5a40", .8, 0, 0, 0]; MAT["garrafa"] = ["", 1, "3a4a30", .1, 0, 1, 0]; MAT["rotulo"] = ["", 1, "c9bd98", .7, 0, 0, 0]
LUZ["tela_predio"] = ("6a7078", .5, 0); t0 = time.time(); TX = AQUI + "/../assets/cenario/tex/"; sc = bpy.context.scene; bl = lambda p: (p[0], -p[2], p[1])
re_ = __import__("re"); gd_ = open(f"{AQUI}/../scripts/{'boteco' if FASE == 'bar' else FASE}.gd").read()
for q in re_.findall(r"^\s*piso\((-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+)", gd_, re_.M): x0, x1, z0, z1 = map(float, q); _por_0("granilite", (np.array([(x0, 0, z1), (x1, 0, z1), (x1, 0, z0), (x0, 0, z0)], float), [[0, 1, 2, 3]], None))
obs = [o for o in objetos(lambda n: (.12, .1, .08) if n.startswith("pixo_") or n in MAT and MAT[n][0] in ("alfa", "vidro", "pixo") else cores(n), 14.)]
[bpy.data.objects.remove(o) for o in obs if not o.name.startswith('fixo')]
def imagem(n):
    for p_ in (TX, AQUI + "/../assets/texturas/"):
        for e in (".jpg", ".png"):
            if os.path.exists(p_ + n + e):
                novo = n not in bpy.data.images; i_ = bpy.data.images.get(n) or bpy.data.images.load(p_ + n + e); i_.name = n
                if novo and max(i_.size) > 768: k_ = 768 / max(i_.size); i_.scale(int(i_.size[0] * k_), int(i_.size[1] * k_))      # so pra conferir: textura menor, cabe na memoria
                return i_
for mt in bpy.data.materials:
    d = MAT.get(mt.name)
    if not mt.use_nodes or mt.name in LUZ or d is None: continue
    nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = d[3] if isinstance(d[3], float) else .6
    fig_ = d[0] in ("fig", "alfa", "pixo"); im = imagem(d[2] if fig_ else d[0]) if d[0] not in ("", "vidro") else None
    if d[0] == "vidro": bs.inputs["Alpha"].default_value = .15; continue
    if im is None: continue
    it = nt.nodes.new("ShaderNodeTexImage"); it.image = im; uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UV"; mp = nt.nodes.new("ShaderNodeMapping"); k = 1. if fig_ else 1 / d[1]; mp.inputs["Scale"].default_value = (k, k, 1); nt.links.new(uv.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], it.inputs[0])
    if fig_: nt.links.new(it.outputs[0], bs.inputs["Base Color"]); nt.links.new(it.outputs[1], bs.inputs["Alpha"]) if d[0] != "fig" else None; continue
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; nt.links.new(it.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*[min(1., c * 1.25) for c in linear(d[2])], 1); nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
for d in LAMP:
    l = bpy.data.lights.new("l", "SPOT" if "alvo" in d else "POINT"); l.energy = d.get("w", d["forca"] * 20) * 1.3; l.color = linear(d["cor"]); l.shadow_soft_size = .08; o = bpy.data.objects.new("l", l); o.location = bl(d["p"]); sc.collection.objects.link(o)
    if "alvo" in d: l.spot_size = math.radians(min(d["angulo"] * 2, 178)); l.spot_blend = .5; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Ve(bl(d["alvo"])) - Ve(bl(d["p"]))).to_track_quat("-Z", "Y")
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.03, .045, .08, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .8
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(os.environ.get("SPP", 10)); sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.use_adaptive_sampling = True; sc.cycles.sample_clamp_indirect = 3; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.render.use_persistent_data = False; sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = float(os.environ.get("EXPO", 1.6))
sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in os.environ.get("TAM", "768x432").split("x"))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.rotation_mode = "QUATERNION"; cam.data.clip_start = .05
for v in os.environ["VISTAS"].split(";"):
    n, a, b, *f = v.split(":"); a, b = ([float(q) for q in s.split(",")] for s in (a, b)); [setattr(o, "hide_render", (o.location - Ve(bl(a))).length > 26 or abs(o.location.z - a[1]) > 6) for o in sc.objects if o.type == "LIGHT"]; cam.location = bl(a); cam.rotation_quaternion = (Ve(bl(b)) - Ve(bl(a))).to_track_quat("-Z", "Y"); cam.data.sensor_fit = "VERTICAL"; cam.data.angle_y = math.radians(float(f[0]) if f else 60); sc.render.filepath = f"{SAI}/{FASE}_{n}.png"; bpy.ops.render.render(write_still=True)
    print("foto", n, round(time.time() - t0), "s", flush=True)
