"""python3 janelas.py [janelas|vitrines] [numero]: o que se ve de noite pelas janelas e pelas vitrines da cidade.
Cada quadro e um comodo de verdade, montado com os moveis do jogo e renderizado no Blender com a camera na calcada.
-> assets/cenario/tex/janelas.jpg (4 x 4, vao de 1,35 x 1,60 m; os 10 primeiros acesos, os 6 ultimos apagados)
-> assets/cenario/tex/vitrines.jpg (2 x 3, vao de 3,2 x 2,7 m)"""
import bpy, math, os, sys, random
from mathutils import Vector
R_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); SAI = os.path.join(R_, "build", "janelas"); os.makedirs(SAI, exist_ok=True)
QUAL = sys.argv[1] if len(sys.argv) > 1 else "tudo"; SO = [int(a) for a in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
pi = math.pi
def cor(h): v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(((a + .055) / 1.055) ** 2.4 if a > .04 else a / 12.92 for a in v) + (1.,)
def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = 110; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.view_settings.view_transform = "Standard"
    try:   # na placa de video, se tiver
        c = bpy.context.preferences.addons["cycles"].preferences; c.compute_device_type = "OPTIX"; c.get_devices(); [setattr(d, "use", True) for d in c.devices]; s.cycles.device = "GPU"
    except Exception: pass
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.010, .014, .024, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.
def mat(nome, c="808080", tex=None, m=1., asp=.8, emite=0., passa=0., alfa=1.):
    M = bpy.data.materials.new(nome); M.use_nodes = True; t = M.node_tree; p = t.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = asp; p.inputs["Base Color"].default_value = cor(c); saida = p
    if tex:
        g = t.nodes.new("ShaderNodeTexCoord"); e = t.nodes.new("ShaderNodeMapping"); e.inputs["Scale"].default_value = (1 / m,) * 3; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{R_}/assets/texturas/{tex}.jpg"); i.projection = "BOX"; i.projection_blend = .02
        x = t.nodes.new("ShaderNodeMixRGB"); x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; x.inputs[2].default_value = cor(c); t.links.new(g.outputs["Object"], e.inputs[0]); t.links.new(e.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], x.inputs[1]); t.links.new(x.outputs[0], p.inputs["Base Color"])
    if emite: p.inputs["Emission Color"].default_value = cor(c); p.inputs["Emission Strength"].default_value = emite
    if passa: tr = t.nodes.new("ShaderNodeBsdfTranslucent"); tr.inputs[0].default_value = cor(c); mx = t.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = passa; t.links.new(p.outputs[0], mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], t.nodes["Material Output"].inputs[0])
    return M
def malha(V, F, M, liso=False):
    me = bpy.data.meshes.new("m"); me.from_pydata([Vector(v) for v in V], [], F); me.materials.append(M); o = bpy.data.objects.new("o", me); bpy.context.collection.objects.link(o)
    if liso: me.polygons.foreach_set("use_smooth", [True] * len(F))
    return o
def cubo(c, t, M, rz=0., ch=.006):
    x, y, z = (a / 2 for a in t); o = malha([(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], M); o.location = c; o.rotation_euler[2] = math.radians(rz)
    if ch: b = o.modifiers.new("b", "BEVEL"); b.width = ch; b.segments = 2
    return o
_FICHA = __import__("json").load(open(f"{R_}/assets/objetos/objetos.json"))
def veste(o, pasta, nomes):
    """as texturas ficam fora do glb: liga cor, normal e aspereza de cada parte"""
    for i, sl in enumerate(o.material_slots):
        n = nomes(i, sl.material.name if sl.material else "")
        if not n or not os.path.exists(f"{pasta}/{n}.jpg"): continue
        M = bpy.data.materials.new(n); M.use_nodes = True; t = M.node_tree; p = t.nodes["Principled BSDF"]
        for suf, ent in (("", "Base Color"), ("_r", "Roughness"), ("_n", "Normal")):
            if not os.path.exists(f"{pasta}/{n}{suf}.jpg"): continue
            im = t.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(f"{pasta}/{n}{suf}.jpg", check_existing=True)
            if suf: im.image.colorspace_settings.name = "Non-Color"
            if suf == "_n": nm = t.nodes.new("ShaderNodeNormalMap"); t.links.new(im.outputs[0], nm.inputs["Color"]); t.links.new(nm.outputs[0], p.inputs[ent])
            else: t.links.new(im.outputs[0], p.inputs[ent])
        sl.material = M
def movel(nome, x, y, z=0., g=0., k=1.):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{R_}/assets/objetos/{nome}.glb"); novos = [o for o in bpy.data.objects if o not in antes]; e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e); ms = _FICHA[nome]["mat"]
    for o in novos:
        if o.type == "MESH": veste(o, f"{R_}/assets/objetos/tex", lambda i, _: ms[min(i, len(ms) - 1)])
        if o.parent is None: o.parent = e
    e.location = (x, y, z); e.rotation_euler[2] = math.radians(g); e.scale = (k,) * 3; return e
def gente(nome, x, y, g=0., anim="Idle_Neutral", quadro=12, z=0.):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{R_}/assets/gente/{nome}.glb"); novos = [o for o in bpy.data.objects if o not in antes]; e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e)
    for o in novos:
        if o.parent is None: o.parent = e
        if o.type == "MESH": veste(o, f"{R_}/assets/gente/tex", lambda i, m: {"Corpo": "corpo_", "Cabeca": "cabeca_"}.get(m.split(".")[0], "_") + nome)
        if o.type == "ARMATURE":
            a = next((a for a in bpy.data.actions if a.name.split("|")[-1].startswith(anim)), None)
            if o.animation_data:
                for t in o.animation_data.nla_tracks: t.mute = True
                if a:
                    o.animation_data.action = a
                    if hasattr(o.animation_data, "action_slot") and a.slots: o.animation_data.action_slot = a.slots[0]
    bpy.context.scene.frame_set(quadro); e.location = (x, y, z); e.rotation_euler[2] = math.radians(g); return e
def luz(p, forca, c, raio=.05, alvo=None, area=None):
    d = bpy.data.lights.new("l", "AREA" if area else "POINT"); d.energy = forca; d.color = cor(c)[:3]
    if area: d.shape = "RECTANGLE"; d.size, d.size_y = area
    else: d.shadow_soft_size = raio
    o = bpy.data.objects.new("l", d); o.location = p; bpy.context.collection.objects.link(o)
    if alvo: o.rotation_euler = (Vector(alvo) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    return o
def bulbo(x, y, z, forca, c="ffbd70", teto=2.7, cupula=None):
    """lampada pendurada no fio, com cupula de esmalte se pedir"""
    cubo((x, y, (z + teto) / 2 + .05), (.012, .012, teto - z - .1), mat("fio", "18140f"), ch=0); n = 14; V, F = [], []
    for i in range(9): a = i / 8 * pi; V += [(x + .035 * math.sin(a) * math.cos(j * 2 * pi / n), y + .035 * math.sin(a) * math.sin(j * 2 * pi / n), z - .045 * math.cos(a)) for j in range(n)]
    for i in range(8): F += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    o = malha(V, F, mat("bulbo", c, emite=9.), True); o.visible_shadow = False
    if cupula: V = [(x + r * math.cos(j * 2 * pi / 28), y + r * math.sin(j * 2 * pi / 28), z + h) for r, h in ((.03, .12), (.06, .11), (.19, .01), (.20, -.005)) for j in range(28)]; malha(V, [(i * 28 + j, i * 28 + (j + 1) % 28, (i + 1) * 28 + (j + 1) % 28, (i + 1) * 28 + j) for i in range(3) for j in range(28)], mat("cup", cupula, asp=.35), True)
    luz((x, y, z), forca, c, .035)
    if cupula: luz((x, y, z + .3), forca * .22, c, .12)
def tubo(x, y, z, forca, c="dcf0e6", g=0.):
    cubo((x, y, z + .05), (1.24, .09, .05), mat("reator", "b9bcb4"), g); cubo((x, y, z), (1.18, .03, .03), mat("tubo", c, emite=7.), g); luz((x, y, z - .03), forca, c, area=(1.1, .05)).rotation_euler[2] = math.radians(g)
def comodo(W, D, H, parede, piso, teto="b9b2a0", barra=None):
    cubo((0, D + .05, H / 2), (W, .1, H), parede, ch=0); [cubo((l * (W / 2 + .05), D / 2, H / 2), (.1, D + .2, H), parede, ch=0) for l in (-1, 1)]; cubo((0, D / 2, -.05), (W + .2, D + .2, .1), piso, ch=0); cubo((0, D / 2, H + .05), (W + .2, D + .2, .1), mat("teto", teto, "massa", 2.2), ch=0)
    r = mat("rod", barra or "4a3626", asp=.5); cubo((0, D - .012, .05), (W, .024, .1), r); [cubo((l * (W / 2 - .012), D / 2, .05), (.024, D, .1), r) for l in (-1, 1)]
def cortina(x0, x1, z0, z1, M, ondas=9., prof=.035, y=.14, franzido=0., seed=0):
    r = random.Random(seed); n, m = 160, 14; V = []; f = r.random() * 6
    for i in range(n + 1):
        u = i / n
        for j in range(m + 1): v = j / m; k = 1 + .35 * v; V.append((x0 + (x1 - x0) * u + franzido * (v - .5) * (u - .5), y + prof * k * (math.sin(u * ondas * 2 * pi + f + .5 * math.sin(v * 3)) + .35 * math.sin(u * ondas * 4.6 * pi + f * 2)), z1 + (z0 - z1) * v))
    malha(V, [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)], M, True); cubo(((x0 + x1) / 2, y, z1 + .02), (abs(x1 - x0) + .1, .02, .02), mat("vara", "6a4a2c", asp=.4))
def persiana(x0, x1, z0, z1, M, incl=38, falha=()):
    n = int((z1 - z0) / .042)
    for i in range(n):
        if i in falha: continue
        o = cubo(((x0 + x1) / 2, .10, z1 - (i + .5) * .042), (x1 - x0, .045, .0025), M, ch=0); o.rotation_euler[0] = math.radians(incl + random.Random(i).uniform(-4, 4))
    [cubo((x, .10, (z0 + z1) / 2), (.004, .004, z1 - z0), M, ch=0) for x in (x0 + .15, x1 - .15)]
def vaso(x, y, z, M_folha="355a2a", seed=3, k=1.):
    r = random.Random(seed); cubo((x, y, z + .07 * k), (.16 * k, .16 * k, .14 * k), mat("vaso", "8a4a30"), ch=.02); M = mat("folha", M_folha, asp=.5, passa=.25)
    for i in range(16):
        a, el, L = r.random() * 6.3, r.uniform(.5, 1.4), r.uniform(.18, .34) * k; P = []
        for t in range(6): u = t / 5; rr = L * u * math.cos(el * (1 - .5 * u)); P.append((x + rr * math.cos(a), y + rr * math.sin(a), z + .14 * k + L * u * math.sin(el) - .3 * L * u * u, .028 * k * math.sin(pi * min(1, u * .9 + .1))))
        V = [q for p in P for q in ((p[0] - p[3] * math.sin(a), p[1] + p[3] * math.cos(a), p[2]), (p[0] + p[3] * math.sin(a), p[1] - p[3] * math.cos(a), p[2]))]; malha(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(5)], M, True)
def chiado(c, f):
    M = bpy.data.materials.new("ch"); M.use_nodes = True; t = M.node_tree; p = t.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (.02, .02, .02, 1); p.inputs["Roughness"].default_value = .15; g = t.nodes.new("ShaderNodeTexCoord"); n = t.nodes.new("ShaderNodeTexWhiteNoise"); e = t.nodes.new("ShaderNodeMapping"); e.inputs["Scale"].default_value = (170,) * 3
    a = t.nodes.new("ShaderNodeVectorMath"); a.operation = "FLOOR"; x = t.nodes.new("ShaderNodeMath"); x.operation = "MULTIPLY_ADD"; x.inputs[1].default_value = .9; x.inputs[2].default_value = .25; b = t.nodes.new("ShaderNodeMath"); b.operation = "MULTIPLY"; b.inputs[1].default_value = f; t.links.new(g.outputs["Object"], e.inputs[0]); t.links.new(e.outputs[0], a.inputs[0]); t.links.new(a.outputs[0], n.inputs[0]); t.links.new(n.outputs[0], x.inputs[0]); t.links.new(x.outputs[0], b.inputs[0]); t.links.new(b.outputs[0], p.inputs["Emission Strength"]); p.inputs["Emission Color"].default_value = cor(c); return M
def tela(x, y, z, g, M, w=.36, h=.28): o = cubo((x, y, z), (w, .012, h), M, g, 0); b = o.modifiers.new("b", "BEVEL"); b.width = .045; b.segments = 4; b.limit_method = "NONE"; b.affect = "EDGES"; o.modifiers.new("s", "NODES") if False else None; return o
PA = lambda c, t="massa", m=2.6: mat("par", c, t, m)
TACO = lambda: mat("taco", "a8825c", "taco", 1.6, .45)
# ---------------------------------------------------------------- janelas de apartamento. peitoril em .9, camera na calcada, olhando de baixo
def j0():   # sala de jantar, lampada com cupula verde em cima da mesa
    comodo(3.2, 3.6, 2.7, PA("b98c58"), TACO()); bulbo(.15, 1.7, 1.95, 62, cupula="2e5a44"); movel("mesa_madeira", .15, 1.7); movel("cristaleira", -.35, 3.2); movel("quadro_foto", 1.0, 3.55, 1.55); movel("cadeira_branca", .55, 2.3, g=180); cortina(-.72, -.36, .8, 2.62, mat("pano", "c9b48c", passa=.45), 5, seed=1); cortina(.42, .72, .8, 2.62, mat("pano2", "c9b48c", passa=.45), 4, seed=2)
def j1():   # cozinha de azulejo, fluorescente
    comodo(3., 3., 2.7, mat("az", "cfd3c4", "azulejo", 1.2, .25), mat("p", "8a8a80", "granilite", 1.2, .4)); tubo(0, 1.5, 2.6, 26); movel("armario_branco", -.6, 2.7, 1.45); movel("armario_branco", .62, 2.7, 1.45); movel("fogao", .5, 2.6); movel("relogio_parede", 0, 2.97, 1.95); movel("panela", .5, 2.6, .87); vaso(-.38, .02, .92, k=.8); cubo((.36, .06, 1.02), (.10, .07, .22), mat("deterg", "c9b32c", asp=.3)); cortina(-.7, .7, 2.02, 2.56, mat("bando", "d6cfc0", passa=.5), 12, .02, seed=3)
def j2():   # quarto, abajur ambar, guarda-roupa com mala em cima
    comodo(3., 3.4, 2.7, PA("8d6f63", "papel_coqueiro", 1.1), TACO()); luz((.95, 2.7, 1.25), 26, "ff9c48", .08); movel("criado", .95, 2.9); movel("lampada_mesa", .95, 2.85, .62, 200); movel("cama_ferro", .2, 2.1, g=0); movel("estante_pobre", -.85, 3.05); movel("mala", -.85, 3.05, 2.06); movel("quadro_foto", .5, 3.36, 1.65); cortina(-.72, .02, .8, 2.62, mat("pano", "7d3b30", passa=.4), 8, seed=5)
def j3():   # cortina fechada com alguem parado atras
    comodo(3.2, 3.4, 2.7, PA("c9a874"), TACO()); bulbo(-.3, 2.3, 2.15, 95); gente("capanga8", .12, 1.05, 14); cortina(-.75, .75, .8, 2.62, mat("pano", "d9b987", passa=.78), 15, .028, seed=8)
def j4():   # so a televisao ligada
    comodo(3.4, 3.2, 2.7, PA("7f8a86"), TACO()); movel("armario_rua", .55, 2.2); movel("tv_velha", .55, 2.15, 1.12, 24); T = chiado("9fc0f0", .9); tela(.595, 1.905, 1.37, 24, T, .33, .27); luz((.3, 1.5, 1.5), 14, "7fa8f0", .16); movel("poltrona", -.55, 1.5, 0, 150); movel("quadro_foto", -.5, 3.16, 1.6); movel("vinho_b", -.2, .02, .92); cortina(-.74, -.48, .8, 2.62, mat("pano", "8e8f96", passa=.4), 4, seed=9)
def j5():   # obra parada: lampada nua, escada, parede no tijolo
    comodo(3.2, 3.4, 2.7, mat("tij", "c8a890", "tijolo", 1.5), mat("c", "8a857a", "concreto", 2)); bulbo(.35, 1.9, 2.1, 80, "ffcf90"); movel("escada_mao", -.35, 2.2, .75, 20, 1.15); cubo((-.35, 2.2, .37), (1.2, .9, .74), mat("cav", "7a5a3a", "madeira_crua", 1)); movel("galao", .62, 2.6, .9); cubo((.6, 2.7, .45), (.7, .5, .9), mat("cx", "8a7050", "papelao", 1)); movel("lata_ferrugem", -.45, .03, .92); [cubo((-.5 + i * .02, 3.1, 1.3), (.05, .03, 2.6), mat(f"rp{i}", "9a7a52", "madeira_crua", 1), 0) for i in range(0, 9, 4)]
def j6():   # planta e gaiola na contraluz de cortina branca
    comodo(3., 3., 2.7, PA("d2c7a6"), TACO()); bulbo(.2, 1.9, 2.2, 85, "ffd79a"); cortina(-.75, .75, .8, 2.62, mat("pano", "e2dccb", passa=.72), 13, .025, .30, seed=12); vaso(-.36, .06, .92, k=1.15, seed=5); vaso(.02, .05, .92, k=.8, seed=9); vaso(.42, .06, .92, "46602e", 6, 1.0)
def j7():   # natal: pisca-pisca no vao e arvorezinha
    comodo(3.2, 3.2, 2.7, PA("a58a5c"), TACO()); bulbo(-.6, 2.2, 2.2, 34); C = [mat(f"pp{i}", c, emite=14.) for i, c in enumerate(("ff3020", "ffb040", "38c060", "4a78ff"))]; r = random.Random(4)
    for i in range(46):
        u = i / 45; per = u * 4.3; p = (-.62, .92 + per) if per < 1.45 else (-.62 + (per - 1.45), 2.38 + .05 * math.sin(per * 9)) if per < 2.7 else (.63, 2.38 - (per - 2.7)); q = cubo((p[0] + r.uniform(-.02, .02), .05, p[1]), (.018, .018, .03), C[i % 4], ch=0)
        if i % 9 == 0: luz((p[0], .03, p[1]), .25, ("ff3020", "ffb040", "38c060", "4a78ff")[i % 4], .02)
    F_ = mat("pinho", "1f3a22", asp=.7)
    for i in range(420): h = r.random() ** 1.3; a = r.random() * 6.3; L = .34 * (1 - h) + .03; b = Vector((.25, .9, 1.0 + h * .95)); p = b + Vector((math.cos(a) * L, math.sin(a) * L, -.10 * L)); s = Vector((-math.sin(a), math.cos(a), 0)) * .022; malha([b - s, b + s, p + s * .4, p - s * .4], [(0, 1, 2, 3)], F_)
    for i in range(16): h = r.random(); a = r.random() * 6.3; L = .32 * (1 - h) + .04; o = cubo((.25 + math.cos(a) * L, .9 + math.sin(a) * L, .97 + h * .9), (.035,) * 3, C[i % 2] if i % 3 else mat("bola", "b01c16", asp=.15), ch=.015)
    movel("mesa_madeira", .25, .95, .2); cortina(-.75, -.56, .8, 2.62, mat("pano", "b8a98a", passa=.4), 3, seed=2)
def j8():   # quarto alugado de luz vermelha
    comodo(3., 3., 2.7, PA("a88a80"), TACO()); bulbo(0, 1.8, 2.15, 62, "ff2c1c"); movel("espelho", .55, 2.97, 1.5); movel("estante_v", -.6, 2.75, .9); movel("criado", -.6, 2.75, .3); gente("trava2", .35, 2.1, 200); cortina(.28, .75, .8, 2.62, mat("pano", "9a2a22", passa=.5), 6, seed=4); cortina(-.75, -.5, .8, 2.62, mat("pano3", "9a2a22", passa=.5), 3, seed=6)
def j9():   # persiana quase fechada, luz fria de escritorio
    comodo(3.4, 3.4, 2.7, PA("a9aca2"), mat("p", "77756c", "granilite", 1.2, .4)); tubo(0, 1.8, 2.62, 60); movel("prateleira_aco", .4, 3.0, .3); movel("livros", .2, 3.0, 1.62); gente("professor", -.25, 1.2, -30); persiana(-.70, .70, .9, 2.52, mat("lam", "b9b6a8", asp=.4), 30, (9, 21, 22))
# apagadas: ainda se ve alguma coisa, com o poste da rua entrando
def _rua(f=9., c="ffb468"): luz((-3.2, -4.2, .2), f * 34, c, .12); luz((2.6, -5.0, 3.0), f * 9, "8fa8d8", .3)
def a0(): comodo(3., 3., 2.7, PA("8a7a60"), TACO()); _rua(); cortina(-.75, -.02, .8, 2.62, mat("pano", "a8987a", passa=.2), 8, seed=3); cortina(.08, .75, .8, 2.62, mat("pano", "a8987a", passa=.2), 7, seed=4)
def a1(): comodo(3., 3., 2.7, PA("6f7a78"), TACO()); _rua(6); persiana(-.70, .70, .9, 2.52, mat("lam", "8f8d84", asp=.45), 62, (30,))
def a2(): comodo(3., 3.6, 2.7, PA("7a6a58"), TACO()); _rua(8); movel("cadeira_branca", .2, 1.1, .35, 160); movel("estante_pobre", -.4, 3.2); luz((1.2, 3.3, 1.9), 3.2, "ffb060", .05); cortina(-.75, -.45, .8, 2.62, mat("pano", "6a4a40", passa=.2), 4, seed=5)
def a3(): comodo(3., 3., 2.7, mat("tij", "a08870", "tijolo", 1.5), mat("c", "706c64", "concreto", 2)); _rua(5); M = mat("tap", "8a7458", "madeira_crua", 1.1); [setattr(cubo((random.Random(i).uniform(-.03, .03), .05, 1.0 + i * .27), (1.42, .03, .19), M), "rotation_euler", (0, math.radians(random.Random(i + 40).uniform(-5, 5)), 0)) for i in range(6)]
def a4(): comodo(3., 3., 2.7, PA("7c705c"), TACO()); _rua(8); vaso(-.35, .05, .92, k=1.0, seed=8); vaso(.38, .06, .92, "5a5030", 12, .9); cortina(-.75, .75, .8, 2.62, mat("pano", "8f8a80", passa=.15), 13, .02, .3, seed=11); movel("vinho_c", .1, .04, .92)
def a5(): comodo(3., 3., 2.7, PA("7c705c"), TACO()); _rua(7); J = mat("jor", "a89a7c", "papelao", .9); [setattr(cubo((x, .04 + k * .004, z), (.5, .003, .62), J, 0, 0), "rotation_euler", (0, math.radians(g), 0)) for k, (x, z, g) in enumerate(((-.42, 1.2, 2), (.05, 1.22, -3), (.48, 1.18, 4), (-.4, 1.8, -2), (.08, 1.82, 1), (.5, 1.76, -4), (-.38, 2.35, 3), (.12, 2.38, -2)))]
# ---------------------------------------------------------------- vitrines. vao de 3,2 x 2,7 do chao, camera na altura do olho
def grade_loja(M=None):
    M = M or mat("gr", "3a3c3e", asp=.5); V = 9
    for i in range(-V, V + 1):
        for s in (-1, 1):
            x0 = i * .36; o = cubo((x0, .03 + .006 * s, 1.35), (.016, .006, 3.4), M, ch=0); o.rotation_euler[1] = math.radians(s * 32)
    [cubo((0, .03, z), (3.4, .02, .03), M) for z in (.05, 2.62)]
def v0():   # conserto de televisao: todas ligadas no chiado
    comodo(3.8, 3.2, 2.9, PA("7a8076"), mat("p", "77756c", "granilite", 1.2, .4)); r = random.Random(9); movel("mesa_comprida", 0, 1.1, 0, 0, 1.); [movel("prateleira_aco", x, 2.8, g=0) for x in (-1.2, -.25, .7)]
    for i, (x, y, z, g) in enumerate(((-.62, 1.1, .55, 8), (.08, 1.12, .55, -6), (.70, 1.08, .55, 12), (-1.25, 2.75, .62, 0), (-.25, 2.75, .62, 0), (.7, 2.75, .62, 0), (-1.2, 2.75, 1.22, 0), (-.25, 2.75, 1.22, 0), (.72, 2.75, 1.22, 0), (-1.2, 2.75, 1.92, 0), (.7, 2.75, 1.92, 0), (1.35, 1.6, 0, -30))):
        movel("tv_velha" if i % 3 else "tv_preta", x, y, z, g)
        if i in (3, 7, 10): continue
        c = ("9fc0ee", "b8cbe6", "8fb0e0", "d6dcd8")[i % 4]; a = math.radians(g); w, h, d, sx = (.33, .27, .245, -.06) if i % 3 else (.25, .2, .185, -.04); tela(x + sx * math.cos(a) + d * math.sin(a), y - d * math.cos(a) + sx * math.sin(a), z + (.25 if i % 3 else .24), g, chiado(c, r.uniform(.45, 1.0)), w, h); luz((x + (d + .15) * math.sin(a), y - (d + .15) * math.cos(a), z + .25), 3.2, c, .12)
    grade_loja()
def v1():   # barbearia, so a lampada do espelho
    comodo(3.8, 3.2, 2.9, mat("az", "b9c4b4", "azulejo", 1.2, .25), mat("p", "9a9488", "ladrilho", 1.2, .4)); [movel("poltrona", x, 1.75, .22, 180 + g) for x, g in ((-.8, 8), (.6, -14))]; [cubo((x, 1.75, .11), (.12, .12, .22), mat("pe", "b8b8b8", asp=.25)) for x in (-.8, .6)]; [cubo((x, 3.12, 1.55), (.9, .02, 1.1), mat("esp", "c0c8c8", asp=.03)) for x in (-.8, .6)]; [setattr(cubo((x, 3.1, 1.55), t, mat("mol", "5a3a24", asp=.4)), "location", p) for x in (-.8, .6) for t, p in (((1.0, .05, .05), (x, 3.1, 2.12)), ((1.0, .05, .05), (x, 3.1, .98)), ((.05, .05, 1.2), (x - .48, 3.1, 1.55)), ((.05, .05, 1.2), (x + .48, 3.1, 1.55)))]
    cubo((-.1, 2.95, .92), (2.6, .34, .05), mat("marm", "b8b4a8", asp=.2)); [movel(n, x, 2.92, .95) for n, x in (("spray", -.95), ("vinho_a", -.7), ("spray_b", -.6), ("jarra", .4), ("vinho_c", .75), ("spray", .9))]; tubo(-.1, 2.95, 2.36, 44, "ffe6b8"); movel("relogio_parede", 1.45, 3.17, 1.9); movel("radio", 1.4, 2.8, .9); cubo((1.4, 2.8, .45), (.5, .4, .9), mat("cr", "5a4030", "movel", 1)); movel("quadro_foto", -1.55, 3.17, 1.6); grade_loja()
def v2():   # moveis usados, um abajur esquecido aceso
    comodo(3.8, 3.4, 2.9, PA("8f7a58"), mat("p", "6e6456", "madeira_crua", 1.6)); luz((-1.0, .2, 2.4), 10, "ffc27a", .2); movel("sofa_couro", -.6, 1.3, 0, 8); movel("cristaleira", -.7, 3.0); movel("poltrona", 1.0, 1.4, 0, -24); movel("mesa_madeira", .55, 2.5); movel("lampada_mesa", .6, 2.45, .80, 190); luz((.6, 2.2, 1.5), 34, "ffac58", .07); movel("radio", .25, 2.5, .8); movel("espelho", 1.45, 3.3, 1.1); movel("cadeira_branca", -1.45, 2.2, 0, 60); movel("cadeira_branca", .75, 2.95, .8, 170); movel("mala_b", -1.4, .8, 0, 10); movel("tv_preta", 1.35, 2.9, .62); movel("criado", 1.35, 2.9); movel("quadro_foto", .2, 3.36, 1.7); movel("bola", .1, .7); grade_loja()
def _garrafa(x, y, z, R, h, M):
    P = [(0, 0), (R, 0), (R, h * .62), (R * .8, h * .72), (R * .38, h * .8), (R * .38, h * .9), (R * .5, h * .9), (R * .5, h), (0, h)]; n = 12; V = [(x + a * math.cos(j * 2 * pi / n), y + a * math.sin(j * 2 * pi / n), z + b) for a, b in P for j in range(n)]; malha(V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)], M, True)
def v3():   # farmacia de plantao: tubo frio, prateleira cheia, ninguem no balcao
    comodo(3.8, 3.4, 2.9, PA("c9ccc0"), mat("p", "a8a598", "granilite", 1.1, .3)); [tubo(x, 1.7, 2.8, 40, "e0f2ea") for x in (-.9, .9)]; r = random.Random(2); B = mat("prat", "d2d2c8", asp=.35); [cubo((0, 3.25, .5 + k * .42), (3.6, .28, .025), B) for k in range(5)]; [cubo((x, 3.25, 1.35), (.025, .28, 1.8), B) for x in (-1.8, -.9, 0, .9, 1.8)]
    Cs = [mat(f"c{i}", c, asp=.45) for i, c in enumerate(("8a3a32", "cfcabb", "40566f", "a8904e", "56705e", "8a8a84", "a87a58", "d2cebf"))]
    for k in range(5):
        x = -1.76
        while x < 1.72: w = r.uniform(.045, .13); h = r.uniform(.10, .30); z_ = .515 + k * .42; vd = r.random(); C_ = Cs[r.randrange(8)]; vd < .55 and [cubo((x + w / 2, 3.18, z_ + h / 2), (w * .94, .10, h), Cs[1 if vd < .3 else 7], ch=.003), cubo((x + w / 2, 3.1285, z_ + h * r.uniform(.3, .7)), (w * .945, .004, h * r.uniform(.12, .4)), C_, ch=0)]; .55 <= vd < .92 and [_garrafa(x + w / 2 + q * .062, 3.17, z_, .027, h * .8, Cs[r.randrange(8)] if q else C_) for q in range(max(1, int(w / .062)))]; x += w + (.006 if r.random() < .8 else .05)
    cubo((0, 1.9, .5), (2.7, .5, 1.0), mat("balc", "9fa8a0", asp=.4)); cubo((0, 1.9, 1.02), (2.8, .58, .04), mat("tmp", "d8d4c8", asp=.2)); movel("registradora", .8, 1.9, 1.04); movel("caixa_medica", -.6, 1.85, 1.04, 12); movel("cadeira_escola", -1.4, 1.1, 0, 120); movel("relogio_parede", 0, 3.37, 2.5); C = mat("cruz", "d02018", emite=.5); [cubo((1.35, 3.0, 2.52), t, C) for t in ((.34, .04, .11), (.11, .04, .34))]
def cartaz(arq, x, y, z, w, h):
    M = bpy.data.materials.new("cz"); M.use_nodes = True; t = M.node_tree; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{R_}/assets/cenario/tex/{arq}.jpg"); t.links.new(i.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"]); o = malha([(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], [(0, 1, 2, 3)], M); u = o.data.uv_layers.new(name="u"); u.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); cubo((x, y + .02, z), (w + .06, .02, h + .06), mat("mz", "8a6a30", asp=.35))
def v4():   # saguao do cinema: bombonniere acesa, tapete, cartaz
    comodo(3.8, 5.2, 2.9, PA("8a3a2e"), mat("tap", "6a1c18", "carpete", 1.5)); cubo((-.2, 3.6, .5), (2.4, .5, 1.0), mat("bl", "4a2c1a", "movel", 1., .4)); cubo((-.2, 3.6, 1.03), (2.5, .58, .05), mat("tp", "c9b48c", asp=.2)); lt = mat("lt", "b0a890", asp=.3)
    [cubo((-.8 + sx * .28, 3.6 + sy * .2, 1.4), (.03, .03, .7), lt) for sx in (-1, 1) for sy in (-1, 1)]; cubo((-.8, 3.6, 1.78), (.66, .5, .12), mat("vm", "a01c16", asp=.35)); r = random.Random(3); P = mat("pp", "e8d49a", asp=.9); [cubo((-.8 + r.uniform(-.24, .24), 3.6 + r.uniform(-.16, .16), 1.08 + r.random() * .16), (.035,) * 3, P, r.random() * 90, .012) for _ in range(150)]; luz((-.8, 3.55, 1.66), 14, "ffdf9a", .05)
    movel("registradora", .5, 3.6, 1.05); [cartaz(n, x, 5.17, 1.7, .72, 1.05) for n, x in (("cartaz_circo", -1.35), ("cartaz_baile", -.3), ("cartaz_ouro", .75))]; [luz((x, 4.95, 2.6), 13, "ffc070", .06) for x in (-1.35, -.3, .75)]; movel("poltrona", 1.45, 2.0, 0, -60); movel("lata_lixo_b", -1.6, 1.4); bulbo(1.0, 2.6, 2.45, 34, "ffc47a", 2.9, "7a5a28"); L = mat("lat", "b08a3a", asp=.25)
    [cubo((x, .04, 1.35), (.07, .06, 2.7), L) for x in (-1.57, 0, 1.57)]; [cubo((x, .04, z), (1.5, .05, t), L) for x in (-.8, .8) for z, t in ((.12, .24), (2.62, .14), (1.05, .05))]; [cubo((x, -.03, 1.25), (.03, .05, .5), L) for x in (-.14, .14)]
def v5():   # discos e fitas: prateleira de capa, toca-discos ligado com luz vermelha
    comodo(3.8, 3.2, 2.9, PA("4a4a58"), mat("p", "6a6058", "taco", 1.6, .5)); r = random.Random(21); B = mat("mb", "5a4030", "movel", 1., .5); Cs = [mat(f"k{i}", c, asp=.4) for i, c in enumerate(("7a2a22", "c8b890", "2e4a5e", "a8843a", "2c2c30", "5a6a4a", "b8b4a8", "6a3a52"))]
    for lin in range(3):
        cubo((0, 3.05 - .03, .78 + lin * .62), (3.5, .2, .025), B)
        for i in range(9):
            if r.random() < .12: continue
            x = -1.55 + i * .388; o = cubo((x, 2.98, .97 + lin * .62), (.31, .006, .31), Cs[r.randrange(8)], ch=0); o.rotation_euler[0] = -.12; k = r.randrange(3); q = cubo((x + (.0, .05, -.04)[k], 2.968, .97 + lin * .62 + (.03, -.05, .06)[k]), ((.16, .22, .12)[k], .004, (.16, .06, .2)[k]), Cs[r.randrange(8)], ch=0); q.rotation_euler[0] = -.12
    for b in (-1, .55): cubo((b, 1.7, .42), (1.35, .8, .84), B); [cubo((b - .62 + j * .031, 1.7 + r.uniform(-.02, .02), .98), (.004, .31, .31), Cs[r.randrange(8)], r.uniform(-3, 3), 0) for j in range(40)]
    movel("som", 1.5, 2.6, .9); cubo((1.5, 2.6, .45), (.8, .4, .9), B); [cubo((1.35 + i * .04, 2.49, 1.2), (.02, .01, .02), mat("led", "ff3018", emite=12.), ch=0) for i in range(5)]; luz((1.45, 2.2, 1.3), 5, "ff3a20", .06); luz((-.6, 1.4, 2.6), 26, "ff9a58", .12); cartaz("cartaz_baile", -1.6, 3.16, 1.7, .01, .01) if False else None; grade_loja()
def foto(f, arq, W, H, zc, cam, px):
    limpa(); f(); s = bpy.context.scene; s.view_settings.exposure = .7; c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o); s.camera = o; o.location = cam; o.rotation_euler = (pi / 2, 0, 0); c.sensor_fit = "HORIZONTAL"; c.sensor_width = 36; c.lens = 36 * -cam[1] / W; c.shift_x = (0 - cam[0]) / W; c.shift_y = (zc - cam[2]) / W; c.clip_start = .05
    s.render.resolution_x, s.render.resolution_y = px; s.render.filepath = arq; s.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); print("feito", arq, flush=True)
def folha(nomes, nx, saida, px):
    from PIL import Image
    ny = math.ceil(len(nomes) / nx); o = Image.new("RGB", (nx * px[0], ny * px[1]))
    for i, n in enumerate(nomes):
        if os.path.exists(f"{SAI}/{n}.png"): o.paste(Image.open(f"{SAI}/{n}.png").convert("RGB"), (i % nx * px[0], i // nx * px[1]))
    o.save(f"{R_}/assets/cenario/tex/{saida}.jpg", quality=90)
JAN, VIT = [f"j{i}" for i in range(10)] + [f"a{i}" for i in range(6)], [f"v{i}" for i in range(6)]
if QUAL in ("tudo", "janelas"):
    for i, n in enumerate(JAN):
        if SO is None or i in SO: foto(globals()[n], f"{SAI}/{n}.png", 1.35, 1.6, 1.7, ((-.5, .4, .0, .7)[i % 4], -7., .1), (512, 608))
    folha(JAN, 4, "janelas", (512, 608))
if QUAL in ("tudo", "vitrines"):
    for i, n in enumerate(VIT):
        if SO is None or i in SO: foto(globals()[n], f"{SAI}/{n}.png", 3.2, 2.7, 1.35, ((.6, -.5, .3, -.3, .4, -.4)[i], -5.5, 1.6), (1024, 864))
    folha(VIT, 2, "vitrines", (1024, 864))
