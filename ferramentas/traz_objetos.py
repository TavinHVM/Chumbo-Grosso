"""Objetos prontos CC0 do Poly Haven pro jogo: simplifica a malha, junta as pecas, faz a colisao em caixas e grava em assets/objetos.
Uso: python3.13 traz_objetos.py <pasta com os polyhaven-models-*> [so=nome,nome]"""
import sys, os, glob, json, math
import numpy as np, bpy
from pronto import *
DE = sys.argv[1]; AQUI = os.path.dirname(os.path.abspath(__file__)); P = AQUI + "/../assets/objetos/"; os.makedirs(P + "tex", exist_ok=True)
SO = next((a[3:].split(",") for a in sys.argv if a.startswith("so=")), None)
# nome no jogo: (modelo, pecas (comeco do nome) ou None, triangulos, textura, quilos (0 = preso), som, escala)
O = {
 "saco_lixo": ("trashbag", None, 2600, 1024, 5, "pano", 1), "lata_lixo": ("metal_trash_can", ["~_rust"], 3600, 1024, 9, "lata", 1), "lata_lixo_b": ("metal_trash_can", ["~", "~_handle_left", "~_handle_right", "~_lid"], 3600, 1024, 9, "lata", 1),
 "caixa_papelao": ("cardboard_box_01", None, 1600, 1024, 1.5, "papel", 1), "engradado": ("plastic_crate_02", None, 3000, 1024, 3, "plastico", 1), "engradado_v": ("plastic_crate_03", None, 4200, 1024, 3, "plastico", 1), "caixote": ("wooden_crate_01", None, 2600, 1024, 14, "madeira", 1),
 "tambor_v": ("Barrel_01", None, 1700, 1024, 24, "lata", 1), "bombona": ("Barrel_02", None, 1700, 1024, 10, "plastico", 1), "tambor_a": ("barrel_03", None, 1400, 1024, 24, "lata", 1), "tambor_fogo": ("barrel_stove", None, 3200, 1024, 26, "lata", 1),
 "pneu": ("old_tyre", None, 1800, 1024, 9, "borracha", 1), "roda": ("rusted_wheel_rim_01", None, 3200, 1024, 11, "lata", 1), "barreira": ("concrete_road_barrier", None, 1600, 1024, 0, "pedra", 1),
 "ar_condicionado": ("exterior_aircon_unit", ["~_rusted"], 3600, 1024, 0, "lata", 1), "ar_condicionado_b": ("exterior_aircon_unit", ["~"], 3600, 1024, 0, "lata", 1), "armario_rua": ("utility_box_01", None, 2600, 1024, 0, "lata", 1), "quadro_luz": ("power_box_01", None, 3600, 1024, 0, "lata", 1),
 "carro_capa": ("covered_car", None, 9000, 2048, 0, "pano", 1), "escada_mao": ("wooden_ladder", None, 2600, 1024, 8, "madeira", 1), "vassourao": ("plastic_broom", None, 2600, 512, 1.4, "madeira", 1), "vassoura": ("wooden_broom", None, 3000, 512, 1.4, "madeira", 1),
 "galao": ("metal_jerrycan", None, 2200, 1024, 6, "lata", 1), "botijao": ("small_lpg_tank", None, 2400, 1024, 13, "lata", 1.0), "carrinho_carga": ("hand_truck", None, 3000, 1024, 11, "lata", 1),
 "cadeira_plastico": ("plastic_monobloc_chair_01", None, 2600, 1024, 2.6, "plastico", 1), "banco_alto": ("metal_stool_01", None, 2800, 1024, 5, "madeira", 1), "banco_alto_b": ("metal_stool_02", None, 2600, 1024, 5, "madeira", 1), "banco_ferro": ("metal_stool_03", None, 2600, 1024, 5, "lata", 1), "banco_roda": ("bar_chair_round_01", None, 2800, 1024, 7, "madeira", 1),
 "mesa_madeira": ("wooden_table_02", None, 400, 1024, 16, "madeira", 1), "mesa_comprida": ("WoodenTable_01", None, 952, 1024, 18, "madeira", 1), "mesa_azul": ("painted_wooden_table", None, 600, 1024, 14, "madeira", 1), "cadeira_branca": ("painted_wooden_chair_01", None, 724, 1024, 5, "madeira", 1), "cadeira_azul": ("painted_wooden_chair_02", None, 1246, 1024, 5, "madeira", 1),
 "armario_branco": ("painted_wooden_cabinet", None, 2227, 1024, 40, "madeira", 1), "estante_v": ("painted_wooden_shelves", None, 524, 1024, 18, "madeira", 1), "criado": ("painted_wooden_nightstand", None, 470, 1024, 9, "madeira", 1), "banco_v": ("painted_wooden_bench", None, 630, 1024, 16, "madeira", 1), "cama_ferro": ("old_bed_frame", None, 5200, 1024, 30, "lata", 1),
 "mesa_aco": ("metal_office_desk", None, 4200, 1024, 45, "lata", 1), "sofa_couro": ("sofa_02", None, 2728, 2048, 55, "pano", 1), "poltrona": ("ArmChair_01", None, 3600, 1024, 24, "pano", 1), "cristaleira": ("vintage_cabinet_01", None, 9000, 2048, 0, "madeira", 1), "estante_pobre": ("wooden_bookshelf_worn", None, 2600, 1024, 30, "madeira", 1),
 "cadeira_escola": ("SchoolChair_01", None, 2400, 1024, 4, "plastico", 1), "prateleira_aco": ("worn_metal_rack", None, 2600, 1024, 28, "lata", 1), "carrinho_oficina": ("tool_cart", None, 4200, 1024, 22, "lata", 1), "carrinho_arm": ("industrial_storage_cart", None, 4200, 1024, 30, "lata", 1),
 "registradora": ("CashRegister_01", None, 4600, 1024, 14, "lata", 1), "tv_velha": ("Television_01", None, 1918, 1024, 12, "vidro", 1), "tv_preta": ("television_02", None, 2310, 1024, 12, "vidro", 1), "som": ("boombox", None, 4200, 1024, 5, "plastico", 1), "fogao": ("electric_stove", None, 6000, 1024, 40, "lata", 1),
 "relogio_parede": ("wall_clock", None, 1700, 512, 0, "vidro", 1), "chaleira": ("vintage_electric_kettle", None, 2600, 512, 1.4, "lata", 1), "camera_foto": ("Camera_01", ["~"], 3000, 512, .9, "lata", 1), "radio": ("vintage_radio_transceiver", None, 7000, 1024, 0, "lata", 1), "despertador": ("alarm_clock_01", None, 2200, 512, .5, "lata", 1),
 "vinho_a": ("wine_bottles_01", ["~_bordeaux"], 1400, 512, 1.1, "vidro", 1), "vinho_b": ("wine_bottles_01", ["~_alsace"], 1400, 512, 1.1, "vidro", 1), "vinho_c": ("wine_bottles_01", ["~_burgundy"], 1400, 512, 1.1, "vidro", 1), "champanhe": ("wine_bottles_01", ["~_champagne"], 1500, 512, 1.3, "vidro", 1),
 "jarra": ("jug_01", None, 1500, 512, .9, "vidro", 1), "panela": ("pot_enamel_01", None, 2200, 512, 1.8, "lata", 1), "lata_ferrugem": ("can_rusted", None, 900, 512, .4, "lata", 1), "spray": ("spray_paint_bottles_02", ["~"], 1000, 512, .35, "lata", 1), "spray_b": ("spray_paint_bottles_02", ["~_dented"], 1000, 512, .35, "lata", 1),
 "galao_plastico": ("plastic_bottle_gallon", None, 1500, 512, 1.5, "plastico", 1), "balde": ("wooden_bucket_01", None, 1800, 1024, 3, "madeira", 1), "livro_a": ("book_encyclopedia_set_01", ["~_book03"], 420, 512, 1.1, "papel", 1), "livros": ("book_encyclopedia_set_01", [f"~_book{i:02d}" for i in range(1, 9)], 2600, 512, 8, "papel", 1), "prancheta": ("clipboard", None, 900, 512, .4, "papel", 1),
 "mala": ("vintage_suitcase", ["~_01"], 2600, 1024, 6, "pano", 1), "mala_b": ("vintage_suitcase", ["~_02"], 2600, 1024, 6, "pano", 1), "caixa_medica": ("medical_box", None, 2000, 1024, 2.5, "lata", 1), "cadeira_rodas": ("wheelchair_01", None, 6500, 1024, 15, "lata", 1), "muleta": ("vintage_crutches_01", ["~_crutch01"], 1100, 512, 1.2, "madeira", 1),
 "bola": ("dirty_football", None, 1300, 512, .43, "bola", 1), "alvo_dardo": ("dartboard", None, 1700, 512, 0, "madeira", 1), "caixa_ferramenta": ("metal_toolbox", None, 3600, 1024, 7, "lata", 1), "bau_ferramenta": ("metal_tool_chest", None, 3600, 1024, 16, "lata", 1), "torno": ("bench_vice_01", None, 2400, 512, 0, "lata", 1),
 "marreta": ("sledgehammer_01", None, 1100, 512, 4.5, "lata", 1), "pe_de_cabra": ("crowbar_01", None, 900, 512, 2, "lata", 1), "solda": ("portable_welding_cart", None, 6500, 1024, 0, "lata", 1), "compressor": ("old_military_compressor", None, 9000, 1024, 0, "lata", 1), "camera_vigia": ("security_camera_01", None, 2600, 512, 0, "lata", 1),
 "cabeca_boi": ("bull_head", None, 4200, 1024, 0, "madeira", 1), "furadeira": ("drill_press_01", None, 8000, 1024, 0, "lata", 1), "limao": ("food_lime_01", None, 300, 256, .1, "borracha", 1), "quadro_foto": ("hanging_picture_frame_02", None, 700, 512, 0, "vidro", 1), "espelho": ("ornate_mirror_01", None, 2600, 1024, 0, "vidro", 1),
 "lampada_gaiola": ("caged_hanging_light", None, 3600, 512, 0, "lata", 1), "lampada_fabrica": ("hanging_industrial_lamp", None, 2600, 512, 0, "lata", 1), "lampada_mesa": ("desk_lamp_arm_01", None, 3600, 512, 2, "lata", 1), "lampada_muro": ("industrial_wall_lamp", None, 2200, 512, 0, "lata", 1),
 "porta_enrolar": ("rollershutter_door", ["~"], 552, 1024, 0, "lata", 1), "porta_enrolar_p": ("rollershutter_door", ["~_graffiti"], 552, 2048, 0, "lata", 1), "janela_enrolar": ("rollershutter_window_01", ["~"], 552, 1024, 0, "lata", 1), "janela_enrolar_p": ("rollershutter_window_01", ["~_graffiti"], 552, 2048, 0, "lata", 1), "janela_enrolar_q": ("rollershutter_window_03", ["~_graffiti"], 560, 2048, 0, "lata", 1),
 "almofada": ("throw_pillows_01", ["~_pillow01"], 900, 512, .6, "pano", 1), "sardinha": ("long_life_food", ["~_sardines"], 400, 512, .2, "lata", 1),
}
def caixas(V, F, alvo=11):
    """a forma em poucas caixas: marca os cubinhos por onde a malha passa, enche o miolo e junta"""
    a, b = V.min(0), V.max(0); t = b - a; passo = max(t.max() / 14, .012); n = np.maximum(1, np.ceil(t / passo - 1e-6)).astype(int); c = t / n; G = np.zeros(n, bool); r = np.random.default_rng(1)
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = np.linalg.norm(np.cross(B - A, C - A), axis=1); q = r.choice(len(F), 60000, p=ar / ar.sum()); u, v = r.random((2, 60000)); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]
    X = A[q] + (B - A)[q] * u[:, None] + (C - A)[q] * v[:, None]; I = np.clip(((X - a) / np.maximum(c, 1e-9)).astype(int), 0, n - 1); G[tuple(I.T)] = True
    from scipy.ndimage import binary_fill_holes; G = binary_fill_holes(G); falta = G.copy(); out = []; total = G.sum()
    while falta.any() and len(out) < alvo and (~falta & G).sum() < .97 * total:
        melhor = (0, None); S = np.pad(G.astype(int), ((1, 0),) * 3).cumsum(0).cumsum(1).cumsum(2); T = np.pad(falta.astype(int), ((1, 0),) * 3).cumsum(0).cumsum(1).cumsum(2)
        so = lambda K, i, j: K[j[0], j[1], j[2]] - K[i[0], j[1], j[2]] - K[j[0], i[1], j[2]] - K[j[0], j[1], i[2]] + K[i[0], i[1], j[2]] + K[i[0], j[1], i[2]] + K[j[0], i[1], i[2]] - K[i[0], i[1], i[2]]
        sem = np.argwhere(falta); sem = sem[r.permutation(len(sem))[:90]]
        for s0 in sem:
            i, j = s0.copy(), s0 + 1; mudou = True
            while mudou:
                mudou = False
                for e in r.permutation(3):
                    for d in (0, 1):
                        i2, j2 = i.copy(), j.copy()
                        if d: j2[e] += 1
                        else: i2[e] -= 1
                        if i2[e] < 0 or j2[e] > n[e]: continue
                        if so(S, i2, j2) >= .86 * np.prod(j2 - i2): i, j = i2, j2; mudou = True
            g = so(T, i, j)
            if g > melhor[0]: melhor = (g, (i.copy(), j.copy()))
        if melhor[1] is None or melhor[0] < max(1, .012 * total): break
        i, j = melhor[1]; falta[i[0]:j[0], i[1]:j[1], i[2]:j[2]] = False; p, q_ = a + i * c, a + j * c; out.append([round(float(x), 3) for x in (*(p + q_) / 2, *np.maximum(q_ - p, .012))])
    return out
# assento: caixa do chao ate a altura do assento e outra no encosto, pra nao tombar sozinha. bloco: uma caixa so
ASSENTO = {"cadeira_plastico": .43, "cadeira_branca": .46, "cadeira_azul": .44, "cadeira_escola": .43, "banco_ferro": .44, "cadeira_rodas": .5, "poltrona": .42, "sofa_couro": .40, "escada_mao": .12, "banco_v": .45}
BLOCO = {"caixa_papelao", "caixote", "engradado", "engradado_v", "mala", "mala_b", "criado", "livro_a", "livros", "prancheta", "saco_lixo", "caixa_ferramenta", "bau_ferramenta", "caixa_medica", "armario_branco"}
def assento(V, h):
    pe = V[V[:, 1] < max(.06, h * .25)]; a, b = pe.min(0), pe.max(0); c = [[(a[0] + b[0]) / 2, h / 2, (a[2] + b[2]) / 2, b[0] - a[0], h, b[2] - a[2]]]; al = V[V[:, 1] > h + .06]
    if len(al): a, b = np.percentile(al, 2, 0), np.percentile(al, 98, 0); c.append([(a[0] + b[0]) / 2, (h + b[1]) / 2, (a[2] + b[2]) / 2, b[0] - a[0], b[1] - h, b[2] - a[2]])
    return [[round(float(max(x, .02) if i > 2 else x), 3) for i, x in enumerate(q)] for q in c]
REDONDO = {"banco_alto", "banco_alto_b", "banco_roda", "tambor_v", "bombona", "tambor_a", "tambor_fogo", "lata_ferrugem", "spray", "spray_b", "vinho_a", "vinho_b", "vinho_c", "champanhe", "lata_lixo", "lata_lixo_b", "botijao", "balde", "jarra"}
ficha = json.load(open(P + "objetos.json")) if os.path.exists(P + "objetos.json") else {}
for nome, (mod, pecas, tri, px, kg, som, esc) in O.items():
    if SO and nome not in SO: continue
    arq = glob.glob(f"{DE}/polyhaven-models-*/{mod}/2k/*.gltf")[0]; base = json.load(open(arq)); mats = {m["name"]: m for m in base["materials"]}; A = pega(arq); sup = {}
    for n, L in A.items():
        curto = n.replace(mod, "~")
        if pecas and curto not in pecas and not any(curto.startswith(q + "_") and q not in ("~",) for q in pecas): continue
        for V, N, U, F, mt in L: sup.setdefault(mt, []).append((V, N, U, F))
    sup = {k: junta(*v) for k, v in sup.items()}; tudo = np.concatenate([v[0] for v in sup.values()]); a, b = tudo.min(0), tudo.max(0); D = np.array([-(a[0] + b[0]) / 2, -a[1], -(a[2] + b[2]) / 2])
    tot = sum(len(v[3]) for v in sup.values()); L, M = [], []
    for mt, (V, N, U, F) in sup.items():
        if len(F) and tot > tri * 1.08:   # so corta o que passa da conta, respeitando a emenda da textura
            bpy.ops.wm.read_factory_settings(use_empty=True); K, inv = np.unique(np.round(V, 6), axis=0, return_inverse=True); inv = inv.ravel(); G = inv[F]; ok = (G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2]); F, G = F[ok], G[ok]
            me = bpy.data.meshes.new("x"); me.from_pydata(K.tolist(), [], G.tolist()); uv = me.uv_layers.new(); at = {tuple(sorted(g)): f for g, f in zip(G.tolist(), F.tolist())}
            for p in me.polygons:
                f = at[tuple(sorted(p.vertices))]; m_ = {inv[i]: i for i in f}
                for li in p.loop_indices: uv.data[li].uv = U[m_[me.loops[li].vertex_index]]
            nl = np.empty((len(me.loops), 3))
            for p in me.polygons:
                f = at[tuple(sorted(p.vertices))]; m_ = {inv[i]: i for i in f}
                for li in p.loop_indices: nl[li] = N[m_[me.loops[li].vertex_index]]
            me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.normals_split_custom_set(nl.tolist()); ob = bpy.data.objects.new("x", me); bpy.context.scene.collection.objects.link(ob); d = ob.modifiers.new("d", "DECIMATE"); d.ratio = max(.02, tri / tot); d.delimit = {"UV"}; d.use_collapse_triangulate = True
            ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); ev.calc_loop_triangles(); lt = ev.loop_triangles; co = np.empty(len(ev.vertices) * 3); ev.vertices.foreach_get("co", co); co = co.reshape(-1, 3); li = np.empty(len(lt) * 3, int); lt.foreach_get("loops", li); vi = np.empty(len(ev.loops), int); ev.loops.foreach_get("vertex_index", vi); uu = np.empty(len(ev.loops) * 2); ev.uv_layers.active.data.foreach_get("uv", uu); uu = uu.reshape(-1, 2); cn = np.empty(len(ev.corner_normals) * 3); ev.corner_normals.foreach_get("vector", cn); cn = cn.reshape(-1, 3)
            linha = np.round(np.concatenate([co[vi[li]], uu[li], cn[li]], 1), 4); Q, iv = np.unique(linha, axis=0, return_inverse=True); V, U, N, F = Q[:, :3], Q[:, 3:5], Q[:, 5:8], iv.ravel().reshape(-1, 3); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        L.append(leva((V, N, U, F), D * esc, esc)); pb = mats[mt].get("pbrMetallicRoughness", {}); im = lambda t: os.path.join(os.path.dirname(arq), base["images"][base["textures"][t["index"]]["source"]]["uri"]) if t else None
        cor, orm, nn = im(pb.get("baseColorTexture")), im(pb.get("metallicRoughnessTexture")), im(mats[mt].get("normalTexture")); vidro = "glass" in mt.lower() or not cor
        if vidro: M.append("vidro_verde" if "green" in mt else "vidro_ambar" if "orange" in mt or "yellow" in mt else "vinho" if "wine" in mt else "agua" if "clearwater" in mt else "vidro"); continue
        t = "".join(c if c.isalnum() else "_" for c in mt).lower(); M.append(t)
        alfa = mats[mt].get("alphaMode") in ("MASK", "BLEND")
        for f, s, x in ((cor, "", px), (nn, "_n", px), (orm, "_r", max(256, px // 2))):
            dest = f"{P}tex/{t}{s}" + (".png" if alfa and not s else ".jpg")
            if f and (not os.path.exists(dest) or Image.open(dest).width < x):
                if alfa and not s: i_ = Image.open(f).convert("RGBA"); i_.resize((x, x * i_.height // i_.width), Image.LANCZOS).save(dest)
                else: textura(f, dest, x, 86 if s != "_n" else 90)
        if alfa: M[-1] += "|recorte"
    grava(f"{P}{nome}.glb", {"m": L}); V = np.concatenate([q[0] for q in L]); n = 0; Fs = []
    for q in L: Fs.append(q[3] + n); n += len(q[0])
    a, b = V.min(0), V.max(0); t = b - a
    if nome == "bola": col = [["bola", round(float(t[1] / 2), 3)]]
    elif nome in REDONDO: col = [["cilindro", round(float(min(t[0], t[2]) / 2 * .97), 3), round(float(t[1]), 3)]]
    elif nome in ASSENTO: col = assento(V, ASSENTO[nome])
    elif nome in BLOCO: col = [[0, round(float(t[1] / 2), 3), 0, *[round(float(x), 3) for x in t]]]
    else: col = caixas(V, np.concatenate(Fs))
    ficha[nome] = dict(tam=[round(float(x), 3) for x in t], kg=kg, som=som, mat=M, col=col); print(nome, "tri", sum(len(q[3]) for q in L), "de", tot, "tam", ficha[nome]["tam"], "caixas", len(col), M, flush=True)
json.dump(ficha, open(P + "objetos.json", "w"), separators=(",", ":"))
