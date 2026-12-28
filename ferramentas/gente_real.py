"""Le os bonecos da Microsoft Rocketbox (MIT) e prende no esqueleto do jogo.
Uso: python3.13 gente_real.py <vrm-avatar-maker> <Suit.glb> <pasta do Rocketbox> [nomes]   (os dois primeiros so por causa das animacoes)"""
import sys, os, json
import numpy as np, cv2
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
RB = sys.argv[3] + "/Assets/Avatars/"
import gerar_personagens as G
from gerar_personagens import *
import bpy

def abre(dir_):
    """malha do jogo (Y pra cima, olhando +Z) separada por material, com o peso ja nos ossos do jogo"""
    bpy.ops.wm.read_factory_settings(use_empty=True); nome = dir_.split("/")[-1]; bpy.ops.wm.fbx_import(filepath=f"{RB}{dir_}/Export/{nome}.fbx")
    ob = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices)); arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); me = ob.data; mw = np.array(ob.matrix_world)
    V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]; V = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)
    J = {b.name.replace("Bip01 ", ""): np.array(arm.matrix_world @ b.head_local)[[0, 2, 1]] * [1, 1, -1] for b in arm.data.bones}
    M = {"Pelvis": "Hips", "Spine": "Abdomen", "Spine1": "Torso", "Spine2": "Chest", "Neck": "Neck"}
    for l in "LR":
        M |= {f"{l} Clavicle": f"Shoulder.{l}", f"{l} UpperArm": f"UpperArm.{l}", f"{l} Forearm": f"LowerArm.{l}", f"{l} Hand": f"Wrist.{l}", f"{l} Thigh": f"UpperLeg.{l}", f"{l} Calf": f"LowerLeg.{l}", f"{l} Foot": f"Foot.{l}", f"{l} Toe0": f"Foot.{l}"}
        for f, d in (("0", "Thumb"), ("1", "Index"), ("2", "Middle"), ("3", "Ring"), ("4", "Pinky")):
            for k in range(3): M[f"{l} Finger{f}{'' if k == 0 else k}"] = f"{d}{k + (1 if d == 'Thumb' else 2)}.{l}"
    W = np.zeros((len(V), len(NOMES)), np.float32); gi = [IDX[M.get(g.name.replace("Bip01 ", ""), "Head")] for g in ob.vertex_groups]
    for v in me.vertices:
        for g in v.groups: W[v.index, gi[g.group]] += g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
    me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", T); L = np.empty(len(T), np.int32); me.loop_triangles.foreach_get("loops", L); mt = np.empty(len(T) // 3, np.int32); me.loop_triangles.foreach_get("material_index", mt)
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)[L].reshape(-1, 3, 2); uv[..., 1] = 1 - uv[..., 1]
    nm = [m.name for m in me.materials]; m = Malha(V, T.reshape(-1, 3), uv, W, 0); out = {}
    for i, n in enumerate(nm):
        k = {"body": "Corpo", "head": "Cabeca", "opacity": "Fio"}.get(n.split("_")[-1].lower(), n)
        if (mt == i).any(): out[k] = m.so(mt == i)
    return out, {M[k]: v for k, v in J.items() if k in M and "Toe" not in k} | {"Head": J["Head"]}, nm[0].split("_")[0], J

def juntas_reais(nova):
    """igual ao juntas() dos bonecos antigos, com os ossos medidos no modelo novo"""
    o = O_VELHO.copy(); nova = dict(nova)
    for L in "LR":
        for D in ("Index", "Middle", "Ring", "Pinky"): nova[f"{D}1.{L}"] = nova[f"Wrist.{L}"] * .7 + nova[f"{D}2.{L}"] * .3
    nova["Body"] = nova["Hips"].copy(); nova["Hips"] = nova["Hips"] + [0, .025, 0]
    for n, p in nova.items(): o[IDX[n]] = p
    r = R_VELHO.copy()
    for L in "LR":
        for D in ("Index4", "Middle4", "Ring4", "Pinky4"): a, b = IDX[f"{D[:-1]}3.{L}"], IDX[f"{D[:-1]}2.{L}"]; o[IDX[f"{D}.{L}"]] = o[a] + (o[a] - o[b]) * .8
    for i in ORD:
        n = NOMES[i]
        if n in FILHO: r[i] = arco(O_VELHO[IDX[FILHO[n]]] - O_VELHO[i], o[IDX[FILHO[n]]] - o[i]) @ R_VELHO[i]
        elif n.startswith("Thumb3") or n[:-2] in ("Index4", "Middle4", "Ring4", "Pinky4"): p = PAI[i]; r[i] = r[p] @ R_VELHO[p].T @ R_VELHO[i]
    for L in "LR": r[IDX[f"Shoulder.{L}"]] = PARADO[IDX[f"Shoulder.{L}"]]
    return o, r

def textura(dir_, m, parte, tipo, px):
    c = f"{RB}{dir_}/Textures/{m}_{parte}_{tipo}.tga"; i = Image.open(c); i = i.resize((px, px), Image.LANCZOS) if i.size[0] != px else i; return np.asarray(i.convert("RGBA" if parte == "opacity" else "RGB")).astype(np.float32) / 255
def pinta_mascara(m, qual, px):
    """desenha na folha de textura os triangulos escolhidos"""
    M_ = np.zeros((px, px), np.uint8)
    for t in m.uv[qual]: cv2.fillConvexPoly(M_, np.round(t * px * 16).astype(np.int32), 255, cv2.LINE_8, 4)
    return cv2.dilate(M_, np.ones((5, 5), np.uint8)).astype(np.float32) / 255
if "olha" in sys.argv:
    d = sys.argv[4]; ms, no, cod, _ = abre(d); print(cod, {k: len(m.tri) for k, m in ms.items()})
    for k, m in ms.items():
        # solda por posicao antes de separar em ilhas
        u, inv = np.unique(np.round(m.pos, 4), axis=0, return_inverse=True); q = Malha(u, inv.reshape(-1)[m.tri], m.uv, np.zeros((len(u), 1)), 0); il = q.ilhas()
        for i in np.unique(il): p = m.pos[m.tri[il == i]].reshape(-1, 3); w = m.uv[il == i].reshape(-1, 2); print(k, i, (il == i).sum(), "de", p.min(0).round(2), "ate", p.max(0).round(2), "uv", w.min(0).round(2), w.max(0).round(2))
    sys.exit()

# ---------------------------------------------------------------- casaco comprido: ossos proprios, em leque, que o jogo balanca
COL, LIN = 13, 4; ALT_L = [.99, .83, .65, .46]
class Aba:
    """leque de ossos em volta do quadril. A abertura do casaco fica na frente (a coluna 0 e a ultima sao as duas beiradas)"""
    def __init__(s, m, casaco, J):
        p = m.pos[casaco]; s.cz = float(J["Hips"][2]); s.nomes = [f"Aba{c}_{l}" for c in range(COL) for l in range(LIN)]; s.pai = [("Hips" if l == 0 else f"Aba{c}_{l - 1}") for c in range(COL) for l in range(LIN)]; s.ang = np.linspace(-np.pi + .16, np.pi - .16, COL); s.o = []
        a = np.arctan2(p[:, 0], -(p[:, 2] - s.cz)); r = np.hypot(p[:, 0], p[:, 2] - s.cz)
        for q in s.ang:
            for y in ALT_L:
                k = (np.abs(p[:, 1] - y) < .09) & (np.abs(np.arctan2(np.sin(a - q), np.cos(a - q))) < .34); raio = np.median(r[k]) if k.sum() > 2 else .17; s.o.append([np.sin(q) * raio, y, s.cz - np.cos(q) * raio])
        s.o = np.array(s.o)
    def pesos(s, P):
        a = np.arctan2(P[:, 0], -(P[:, 2] - s.cz)); c = np.interp(a, s.ang, np.arange(COL)); l = np.interp(-P[:, 1], [-y for y in ALT_L], np.arange(LIN)); W = np.zeros((len(P), COL * LIN), np.float32); i = np.arange(len(P))
        c0, l0 = np.minimum(c.astype(int), COL - 2), np.minimum(l.astype(int), LIN - 2); fc, fl = c - c0, l - l0
        for dc, wc in ((0, 1 - fc), (1, fc)):
            for dl, wl in ((0, 1 - fl), (1, fl)): W[i, (c0 + dc) * LIN + l0 + dl] += wc * wl
        return W

def normais_soldadas(m):
    u, inv = np.unique(np.round(m.pos, 5), axis=0, return_inverse=True); inv = inv.reshape(-1); q = Malha(u, inv[m.tri], m.uv, np.zeros((len(u), 1)), 0); return q.normais()[inv]
def exporta(nome, malhas, o, r, aba=None):
    loc, anims = animar(o, r); gl = Glb(); nb = len(JN); nomes = list(NOMES) + (aba.nomes if aba else []); pai = list(PAI) + ([nomes.index(q) for q in aba.pai] if aba else [])
    for i, n in enumerate(nomes):
        p = pai[i]
        if i < nb: m = r[i] if p < 0 else r[p].T @ r[i]; no = {"name": n, "rotation": matq(m).tolist(), "translation": loc[i].tolist()}
        else: g = aba.o[i - nb]; no = {"name": n, "rotation": matq(r[p].T).tolist() if p < nb else [0, 0, 0, 1], "translation": (r[p].T @ (g - o[p])).tolist() if p < nb else (g - aba.o[p - nb]).tolist()}
        f = [k for k in range(len(nomes)) if pai[k] == i]
        if f: no["children"] = f
        gl.j["nodes"].append(no)
    n = len(nomes); ibm = np.zeros((n, 4, 4), np.float32); ibm[:, 3, 3] = 1
    for i in range(n): R_, O_ = (r[i], o[i]) if i < nb else (np.eye(3), aba.o[i - nb]); ibm[i, :3, :3] = R_.T; ibm[i, :3, 3] = -R_.T @ O_
    gl.j["skins"].append({"name": "Esqueleto", "joints": list(range(n)), "inverseBindMatrices": gl.add(ibm.transpose(0, 2, 1).reshape(-1, 16).astype(np.float32), "MAT4")}); filhos = [IDX["Root"]]
    for mat, m in malhas.items():
        nn = m.nor; ch = np.concatenate([m.tri.reshape(-1, 1), np.round(m.uv.reshape(-1, 2) * 65536)], 1).astype(np.int64); u, pri, inv = np.unique(ch, axis=0, return_index=True, return_inverse=True); v = u[:, 0]
        ji = np.argsort(-m.peso[v], 1)[:, :4]; jw = np.take_along_axis(m.peso[v], ji, 1); jw = jw / np.maximum(jw.sum(1, keepdims=True), 1e-9)
        gl.j["materials"].append({"name": mat}); gl.j["meshes"].append({"name": mat, "primitives": [{"attributes": {"POSITION": gl.add(m.pos[v].astype(np.float32), "VEC3", True), "NORMAL": gl.add(nn[v].astype(np.float32), "VEC3"), "TEXCOORD_0": gl.add(m.uv.reshape(-1, 2)[pri].astype(np.float32), "VEC2"), "JOINTS_0": gl.add(ji.astype(np.uint16), "VEC4"), "WEIGHTS_0": gl.add(jw.astype(np.float32), "VEC4")}, "indices": gl.add(inv.reshape(-1).astype(np.uint32), "SCALAR"), "material": len(gl.j["materials"]) - 1}]})
        gl.j["nodes"].append({"name": mat, "mesh": len(gl.j["meshes"]) - 1, "skin": 0}); filhos.append(len(gl.j["nodes"]) - 1)
    gl.j["nodes"].append({"name": "CharacterArmature", "children": filhos}); gl.j["scenes"] = [{"nodes": [len(gl.j["nodes"]) - 1]}]; gl.j["scene"] = 0
    for an, q, rot, body, pes in anims:
        a = {"name": an, "samplers": [], "channels": []}; t = gl.add(q.astype(np.float32), "SCALAR", True)
        def canal(i, cam, v, tipo): a["samplers"].append({"input": t, "output": gl.add(v.astype(np.float32), tipo), "interpolation": "LINEAR"}); a["channels"].append({"sampler": len(a["samplers"]) - 1, "target": {"node": i, "path": cam}})
        for i, nn_ in enumerate(NOMES):
            if not nn_.startswith("PT"): canal(i, "rotation", rot[:, i], "VEC4")
        canal(IDX["Body"], "translation", body, "VEC3"); canal(IDX["Foot.L"], "translation", pes[:, 0], "VEC3"); canal(IDX["Foot.R"], "translation", pes[:, 1], "VEC3"); gl.j["animations"].append(a)
    gl.salvar(f"{SAIDA}/{nome}.glb")

def nuvem2(px, f, o=5, s=0):
    r = np.random.default_rng(s); a = np.zeros((px, px), np.float32); g = 1.
    for _ in range(o): a += g * cv2.resize(r.random((f, f)).astype(np.float32), (px, px), interpolation=cv2.INTER_CUBIC); g *= .55; f *= 2
    return (a - a.min()) / (a.max() - a.min())
def relevo_de(h, f):
    dx, dy = cv2.Sobel(h, cv2.CV_32F, 1, 0, scale=f), cv2.Sobel(h, cv2.CV_32F, 0, 1, scale=f); return dx, dy
def corpo_padrao(c, k, s):
    """tira a cara de foto de catalogo: menos cor, mais escuro, sujo de rua e molhado"""
    px = len(c); L = c @ np.array([.3, .59, .11], np.float32)
    if k.get("farda"):      # troca o azul de catalogo pela cor da firma, guardando dobra e costura
        m_ = cv2.GaussianBlur(np.clip((c[..., 2] - c[..., 0] - .05) * 9, 0, 1), (0, 0), 1.2); c = c * (1 - m_[..., None]) + np.clip(cor(k["farda"]) * (L / max(float(np.median(L[m_ > .5])), .03))[..., None] ** .9, 0, 1) * m_[..., None]; L = c @ np.array([.3, .59, .11], np.float32)
    pele = np.clip(((c[..., 0] - c[..., 2]) - .10) * 9, 0, 1) * np.clip((L - .18) * 8, 0, 1) * np.clip((.62 - np.abs(c[..., 1] / np.maximum(c[..., 0], .02) - .68) * 6), 0, 1)
    pele = cv2.GaussianBlur(pele, (0, 0), 3); v = np.arange(px)[:, None] / px; pele = pele * (v > .80)
    t = cor(k.get("tinta", "ffffff")); q = k.get("quanto", 0.); p = L[..., None] / max(float(np.median(L[L > .03])), .05); c2 = c * (1 - q) + np.clip(t * p, 0, 1) * q; c2 = L[..., None] * (1 - k.get("cor", .7)) + c2 * k.get("cor", .7) if q < .5 else c2; c2 = c2 * k.get("claro", .62)
    n1, n2 = nuvem2(px, 5, 6, s), nuvem2(px, 24, 5, s + 1); suj = np.clip((n1 * .6 + n2 * .5 - .52) * 5, 0, 1) * k.get("sujo", .4); c2 = c2 * (1 - .55 * suj[..., None]) + cor("3a3026") * .30 * suj[..., None]
    if PELE[0] is not None and pele.max() > .5: c = np.clip(PELE[0] * (L / max(float(np.median(L[pele > .5])), .05))[..., None], 0, 1)
    return c2 * (1 - pele[..., None]) + c * .80 * pele[..., None], suj
def salva_real(nome, parte, c, n, asp, ao, px, orm_px):
    gravar(f"{parte}_{nome}.jpg", c); gravar(f"{parte}_{nome}_n.jpg", n, 92); z = lambda a: cv2.resize(a.astype(np.float32), (orm_px, orm_px), interpolation=cv2.INTER_AREA); gravar(f"{parte}_{nome}_r.jpg", np.dstack([z(ao), z(asp), np.zeros((orm_px, orm_px), np.float32)]), 90)

PELE = [None]       # tom de pele tirado da foto, pra mao combinar com o rosto
def limpa_oculos(f):
    """tira a armacao sem aro e o reflexo azul da lente (foto do Guto)"""
    M_ = np.zeros(f.shape[:2], np.uint8); li = lambda p, e: cv2.polylines(M_, [np.int32(p)], False, 255, e)
    li([(60, 637), (104, 634)], 15); li([(225, 628), (262, 619), (300, 616), (330, 620)], 13); li([(236, 630), (246, 662)], 12); li([(318, 622), (330, 652)], 12); li([(448, 606), (496, 608)], 14); li([(78, 612), (88, 712), (100, 722), (226, 722), (240, 700), (250, 640)], 7); li([(80, 610), (240, 606)], 6); li([(322, 628), (344, 706), (360, 711), (468, 700), (478, 690), (482, 612)], 7); li([(318, 602), (468, 594)], 6)
    g = cv2.inpaint((f * 255).astype(np.uint8), M_, 7, cv2.INPAINT_TELEA).astype(np.float32) / 255; L = g @ np.array([.3, .59, .11], np.float32); az = np.clip((g[..., 2] - g[..., 0] * .80) * 9, 0, 1); z = np.zeros_like(L); z[560:740, 60:500] = 1; az = cv2.GaussianBlur((az * z).astype(np.float32), (0, 0), 3)[..., None]
    return g * (1 - az) + (L[..., None] * .92 * np.array([1.24, .95, .76], np.float32)) * az
def espelha_olho(lado):
    """copia o lado bom da regiao dos olhos em cima do lado com reflexo; lado = -1 conserta o da esquerda da imagem"""
    def f(im, P):
        n = im.shape[1]; cx_ = (P[33, 0] + P[263, 0]) / 2; a, b = P[[33, 133, 159, 145], :2], P[[263, 362, 386, 374], :2]; alvo_ = a if lado < 0 else b; c_ = alvo_.mean(0); xx, yy = np.meshgrid(np.arange(n, dtype=np.float32), np.arange(im.shape[0], dtype=np.float32)); esp = cv2.remap(im.astype(np.float32), (2 * cx_ - xx).astype(np.float32), yy, cv2.INTER_LINEAR); w = np.clip(1.55 - np.hypot((xx - c_[0]) / 118, (yy - c_[1] + 6) / 78), 0, 1)[..., None]; w = w * w * (3 - 2 * w)
        g = lambda q: cv2.GaussianBlur(q, (0, 0), 60); return np.clip(im * (1 - w) + esp * (g(im.astype(np.float32)) / np.maximum(g(esp), .05)) ** .6 * w, 0, 1)
    return f
CACHO = "Adults/Male_Adult_04"; OLHOS_M = ((554, 602), (841, 602))
ROSTOS = {"guto": dict(de=CACHO, foto="guto", oculos=1, olhos_modelo=OLHOS_M, claro=.47, limpa=limpa_oculos, arruma=espelha_olho(-1), cabelo=(.036, .030, .027), testa=1, tom=(1.12, 1.0, .86), penteado=dict(alto=.050, lado=.034, nuca=.034, frente=.030, n=460)),
    "cido": dict(de=CACHO, foto="cido", olhos_modelo=OLHOS_M, claro=.41, forma=(.6, .6, .25), cabelo=(.032, .027, .025), penteado=dict(alto=.034, lado=.020, nuca=.034, frente=.0, n=420)),
    "quintela": dict(de=CACHO, foto="quintela", olhos_modelo=OLHOS_M, claro=.45, cabelo=(.052, .040, .031), testa=1, penteado=dict(alto=.052, lado=.036, nuca=.030, frente=.012, n=440)),
    "celine": dict(de="Adults/Female_Adult_08", foto="celine", olhos_modelo=((563, 635), (835, 635)), claro=.50, cabelo=(.034, .031, .034), olho=(.20, .12, .07), luz_modelo=1.3, penteado=dict(liso=1))}
FIO = [None]; KM = [None]
def penteia(ms, J):
    """troca as mechas do modelo por placas de fios"""
    import cabelo as K; e, pt, cor_ = FIO[0]; cab = J["Head"]; m = ms["Cabeca"]; liso = pt.pop("liso", 0)
    def pesos(V):
        W = np.zeros((len(V), len(NOMES)), np.float32); y = V[:, 1] - cab[1]; k = np.clip((-y - .02) / .14, 0, 1); W[:, IDX["Head"]] = 1 - k; W[:, IDX["Neck"]] = k * (1 - k); W[:, IDX["Chest"]] = k * k; return W / W.sum(1, keepdims=True)
    if liso: c = ms["Corpo"]; N_ = normais_soldadas(c); q = (m.pos[:, 1] < cab[1] - .03) & ~e; L = K.comprido(m, e, cab, (np.vstack([c.pos, m.pos[q]]), np.vstack([N_, normais_soldadas(m)[q]])), **pt)
    else: L = K.cacheado(m, e, cab, **pt)
    V, T, U, W, N_ = K.junta(L, pesos); f = Malha(V, T, U, W, 0); f.nor = N_; ms["Fio"] = f; return K.folha("liso" if liso else "cacho", cor_)
def troca_cabeca(ms, J, cfg, px):
    """traz cabeca e cabelo de outro modelo, encaixa no pescoco e poe o rosto da foto"""
    import rosto_real as rr
    mb, _, cod, Jb = abre(cfg["de"]); ms.pop("Cabeca", None); ms.pop("Fio", None); d = J["Head"] - Jb["Head"]
    for k in ("Cabeca", "Fio"):
        if k in mb: mb[k].pos = mb[k].pos + d; ms[k] = mb[k]
    h, hn, hs = (textura(cfg["de"], cod, "head", k, px) for k in ("color", "normal", "specular")); cfg = dict(cfg, centro=J["Head"] + np.array([0, .075, 0])); h, PELE[0] = rr.rosto(cfg["foto"], ms["Cabeca"], ms.get("Fio"), h, cfg)
    if "penteado" in cfg:
        import cabelo as K; pt = dict(cfg["penteado"]); m = ms["Cabeca"]; lg = "liso" in pt; e = K.encolhe(m, textura(cfg["de"], cod, "head", "color", px), J["Head"], .27 if lg else .17, lg); h = K.escurece(m, h, e, cfg["cabelo"]); FIO[0] = (e, pt, cfg["cabelo"])
    return h, hn, hs, cod
def pessoa_real(nome, dir_, px=1024, cabeca=1024, corpo_k={}, rosto_k={}, casaco=None, rosto=None):
    ms, nova, cod, J = abre(dir_); o, r = juntas_reais(nova); s = sum(map(ord, nome)); PELE[0] = None; cab_ = troca_cabeca(ms, J, ROSTOS[rosto], cabeca) if rosto else None; pelo_ = penteia(ms, J) if rosto and FIO[0] else None; c, nm, sp = (textura(dir_, cod, "body", k, px) for k in ("color", "normal", "specular")); aba = None; esp = sp.mean(2)
    if casaco: c, nm, esp, aba = casaco(ms, c, nm, esp, J | nova, px); suj = np.zeros((px, px), np.float32)
    else: c, suj = corpo_padrao(c, corpo_k, s)
    for k, m in ms.items():
        if k == "Fio" and pelo_ is not None: continue
        m.nor = normais_soldadas(m)
        if k == "Fio": q = m.pos - (J["Head"] + [0, .09, .02]); m.nor = q / np.linalg.norm(q, axis=1, keepdims=True)     # mecha solta pega a luz da cabeca, senao vira remendo
    if aba:
        for k, m in ms.items(): m.peso = np.hstack([m.peso, np.zeros((len(m.pos), len(aba.nomes)), np.float32)])
        m = ms["Corpo"]; i = aba.quais; W = aba.pesos(m.pos[i]); q = np.clip((.985 - m.pos[i, 1]) / .10, 0, 1)[:, None]; m.peso[i, :len(JN)] *= 1 - q; m.peso[i, len(JN):] = W * q
    ao = sombra({k: m for k, m in ms.items() if k != "Fio"}, {k: m.uv for k, m in ms.items()}, ["Corpo", "Cabeca"], 1024)
    aoc, aoh = (cv2.GaussianBlur(cv2.resize(ao[k].reshape(1024, 1024, -1)[..., 0] if ao[k].ndim > 1 else ao[k].reshape(1024, 1024), (p, p)), (0, 0), 1.2).astype(np.float32) for k, p in (("Corpo", px), ("Cabeca", cabeca)))
    if PELE[0] is not None:
        m = ms["Corpo"]; q = m.pos[m.tri].mean(1); perto = ((q[:, 1] > J["Neck"][1] - .16) & (np.abs(q[:, 0]) < .15)) | (np.abs(q[:, 0]) > .56); km = pinta_mascara(m, perto, px); cb = textura(dir_, cod, "body", "color", px); Lb = cb @ np.array([.3, .59, .11], np.float32); cr = (cb[..., 0] - cb[..., 2]) / np.maximum(Lb, .05); km = cv2.GaussianBlur((km * np.clip((cr - .22) * 9, 0, 1) * np.clip((Lb - .18) * 8, 0, 1)).astype(np.float32), (0, 0), px / 700)[..., None]
        if (km > .5).any(): pl = np.clip(PELE[0] * (Lb / float(np.median(Lb[km[..., 0] > .5])))[..., None], 0, 1); pl = pl.mean(2, keepdims=True) + (pl - pl.mean(2, keepdims=True)) * rosto_k.get("cor", .78); c = c * (1 - km) + pl * cor(rosto_k.get("tinta", "f0e2d8")) * rosto_k.get("claro", .84) * km
    if PELE[0] is not None and (km > .5).any(): KM[0] = (km, c.copy())
    if rosto and ROSTOS[rosto].get("oculos"):
        import cabelo as K
        for k, (V, T) in zip(("Armacao", "Lente"), K.oculos(ms["Cabeca"].marcos)):
            W = np.zeros((len(V), ms["Cabeca"].peso.shape[1]), np.float32); W[:, IDX["Head"]] = 1; q = Malha(V.astype(np.float32), T, np.zeros((len(T), 3, 2), np.float32), W, 0); q.nor = q.normais(); ms[k] = q
    h, hn, hs = cab_[:3] if cab_ else (textura(dir_, cod, "head", k, cabeca) for k in ("color", "normal", "specular")); L = h.mean(2, keepdims=True); h = L + (h - L) * rosto_k.get("cor", .78); h = h * cor(rosto_k.get("tinta", "f0e2d8")) * rosto_k.get("claro", .84)
    n2 = nuvem2(cabeca, 40, 4, s + 5); h = h * (.90 + .18 * n2[..., None]); 
    if rosto_k.get("grisalho"): cab = np.clip((.30 - L) * 7, 0, 1); cab[int(cabeca * .62):] = 0; h = h * (1 - cab * rosto_k["grisalho"]) + (L * 2.4 + .10) * cab * rosto_k["grisalho"]
    if rosto_k.get("sujo"): d = np.clip((nuvem2(cabeca, 7, 6, s + 9) - .5) * 5, 0, 1)[..., None] * rosto_k["sujo"]; h = h * (1 - .55 * d) + cor("2e251d") * .3 * d
    asp = np.clip(.66 - .9 * hs.mean(2) + .10 * (n2 - .5), .3, .8); e = cabeca; asp[int(.87 * e):, int(.2 * e):int(.34 * e)] = .08; salva_real(nome, "cabeca", h * (.55 + .45 * aoh[..., None]), hn, asp, aoh, cabeca, cabeca // 2)
    for i, k in enumerate([k for k in ms if k not in ("Corpo", "Cabeca", "Fio", "Armacao", "Lente")]):      # capacete, cinto de ferramenta, coldre
        m = ms.pop(k); x = textura(dir_, cod, {"equpiment": "equipment"}.get(k.split("_", 1)[1], k.split("_", 1)[1]), "color", 512); L_ = x.mean(2, keepdims=True); gravar(f"peca{i + 1}_{nome}.jpg", np.clip((L_ + (x - L_) * .7) * .62, 0, 1)); ms[f"Peca{i + 1}"] = m
    if KM[0] is not None:
        # emenda do pescoco: a pele do corpo ganha o tom que a cabeca tem na beirada de baixo, no mesmo lugar
        km, _ = KM[0]; KM[0] = None; mc_, mb = ms["Cabeca"], ms["Corpo"]; hf = np.clip(h * (.55 + .45 * aoh[..., None]), 0, 1); cf = c * (.5 + .5 * aoc[..., None])
        def nos_vertices(m, im): u = np.zeros((len(m.pos), 2)); u[m.tri.ravel()] = m.uv.reshape(-1, 2); q = cv2.GaussianBlur(im.astype(np.float32), (0, 0), len(im) / 400); u = np.clip((u * len(im)).astype(int), 0, len(im) - 1); return q[u[:, 1], u[:, 0]]
        from scipy.spatial import cKDTree; vb = nos_vertices(mb, np.dstack([cf, km[..., 0]])); vc = nos_vertices(mc_, hf); dd, k = cKDTree(mc_.pos).query(mb.pos); q = (dd < .02) & (vb[:, 3] > .6) & (mb.pos[:, 1] > J["Neck"][1] - .2)
        if q.sum() > 3: g = np.clip(np.median(vc[k[q]], 0) / np.maximum(np.median(vb[q, :3], 0), .02), .4, 2.); print("emenda do pescoco", q.sum(), g.round(2)); c = c * (1 - km) + np.clip(c * g, 0, 1) * km
    salva_real(nome, "corpo", c * (.50 + .50 * aoc[..., None]), nm[..., ::-1][..., ::-1], np.clip(.86 - 1.5 * esp + .08 * suj, .22, .95), aoc, px, px // 2)
    if "Fio" in ms:
        f = textura(ROSTOS[rosto]["de"], cab_[3], "opacity", "color", 1024) if cab_ else textura(dir_, cod, "opacity", "color", 1024); f[..., :3] = np.clip(f[..., :3] * .8, 0, 1)
        if cab_: lf = f[..., :3].mean(2, keepdims=True); f[..., :3] = np.clip(lf / max(float(np.median(lf[f[..., 3] > .5])), .02) * np.array(ROSTOS[rosto]["cabelo"], np.float32) * .84, 0, 1)
        gravar(f"fio_{nome}.png", f if pelo_ is None else pelo_)
    exporta(nome, ms, o, r, aba); print(nome, {k: len(m.tri) for k, m in ms.items()}, "ossos", len(NOMES) + (len(aba.nomes) if aba else 0), flush=True)

def sobretudo(ms, c, nm, esp, J, px):
    """jaleco vira sobretudo de couro: barra mais comprida, gola levantada de leve, couro gasto na quina"""
    m = ms["Corpo"]; w = m.uv.mean(1); fora = (w[:, 0] > .415) & (w[:, 0] < .60) & (w[:, 1] > .875) & (w[:, 1] < .955); m = ms["Corpo"] = m.so(~fora); w = m.uv.mean(1); x, y = w[:, 0], w[:, 1]; xs = np.minimum(x, 1 - x)
    pc = m.pos[m.tri].mean(1); calca = (xs < .287) & (y < .45) | (xs > .17) & (xs < .285) & (y < .09); mao = (np.abs(pc[:, 0]) > .5) & (y > .80); bota_ = (pc[:, 1] < .13) & ~calca; outro = calca | mao | bota_; pano_ = ~outro
    vc = np.zeros(len(m.pos), bool); vc[m.tri[pano_].ravel()] = True; vo = np.zeros(len(m.pos), bool); vo[m.tri[outro].ravel()] = True; cas = vc & ~vo & (m.pos[:, 1] < 1.06) & (np.abs(m.pos[:, 0]) < .34)
    # estica a barra e abre um pouco pra fora: pano pesado nao cola na perna
    P = m.pos; N_ = normais_soldadas(m); gr = np.where(np.abs(P[:, 0]) > .22, .011, .017) * (vc & ~vo) * np.clip((1.47 - P[:, 1]) / .07, 0, 1); P += N_ * gr[:, None]     # couro grosso: a peca inteira afasta do corpo
    q = np.clip((.98 - P[:, 1]) / .45, 0, 1) * cas; cz = J["Hips"][2]; P[:, 1] -= q * .25; d = np.stack([P[:, 0], np.zeros(len(P)), P[:, 2] - cz], 1); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); P += d * (q * .068)[:, None]
    tronco = vc & ~vo & ~cas; 
    aba = Aba(m, cas, J); aba.quais = np.nonzero(cas)[0]; b_ = P[cas]; print("barra por lado", [round(float(b_[(np.abs(np.arctan2(b_[:, 0], -(b_[:, 2] - cz)) - q_) < .3), 1].min()), 2) if (np.abs(np.arctan2(b_[:, 0], -(b_[:, 2] - cz)) - q_) < .3).any() else None for q_ in np.linspace(-3, 3, 13)]); print("casaco: vertices soltos", cas.sum(), "barra", P[cas, 1].min().round(2))
    K = {n: pinta_mascara(m, t, px) for n, t in (("calca", calca), ("mao", mao), ("bota", bota_), ("couro", pano_))}; v_ = np.zeros((px, px), np.uint8); cv2.fillPoly(v_, [np.int32(np.array([(.462, .497), (.538, .497), (.553, .53), (.548, .60), (.527, .645), (.525, .80), (.475, .80), (.473, .645), (.452, .60), (.447, .53)]) * px)], 255); K["mao"] = K["mao"] * np.clip((c[..., 0] - c[..., 2] - .07) * 14, 0, 1); K["camisa"] = cv2.GaussianBlur(v_, (0, 0), 1.5).astype(np.float32) / 255
    L = c.mean(2); fundo_ = cv2.GaussianBlur(L, (0, 0), px / 40); det = np.clip(L / np.maximum(fundo_, .05), .5, 1.5); n1, n2, n3 = nuvem2(px, 6, 6, 1), nuvem2(px, 34, 5, 2), nuvem2(px, 200, 3, 3)
    dx, dy = nm[..., 0] - .5, nm[..., 1] - .5; quina = cv2.GaussianBlur(np.hypot(dx, dy), (0, 0), 2.2); poro = nuvem2(px, 340, 2, 7); vinco = np.abs(nuvem2(px, 120, 4, 8) - .5) < .004
    gasto = np.clip((quina * 2.6 + n2 * .55 - .74) * 3.2, 0, 1) * .75; couro_ = cor("1c1815") * (.75 + .6 * n1[..., None]) * det[..., None] ** 1.6; couro_ = couro_ * (1 - gasto[..., None]) + cor("6a5442") * (.6 + .5 * n3[..., None]) * gasto[..., None] * .75; couro_ = couro_ * (1 + .35 * vinco[..., None] * n2[..., None])
    out = c * .5; base_ = {"calca": cor("24252a") * (.8 + .3 * n2[..., None]) * det[..., None] ** 1.5, "bota": cor("1a1410") * (.7 + .8 * n2[..., None]) * det[..., None], "camisa": cor("7f7c74") * det[..., None] * (.75 + .25 * n1[..., None]), "mao": (c if PELE[0] is None else np.clip(PELE[0] * (L / max(float(np.median(L[K["mao"] > .5])), .05))[..., None], 0, 1)) * .82, "couro": couro_}
    for n in ("couro", "camisa", "calca", "bota", "mao"): out = out * (1 - K[n][..., None]) + base_[n] * K[n][..., None]
    e = np.full((px, px), .04, np.float32); e = np.where(K["couro"] > 0, .27 - .16 * gasto + .05 * (n3 - .5), e); e = np.where(K["bota"] > 0, .30, e); e = np.where(K["mao"] > 0, .16, e)
    gx, gy = relevo_de((poro * .6 + (~vinco) * .12).astype(np.float32), .10); n = nm.copy(); n[..., 0] -= gx * K["couro"] * .5; n[..., 1] += gy * K["couro"] * .5; return out, np.clip(n, 0, 1), e, aba

if __name__ == "__main__":
    so = sys.argv[4:]; quer = lambda n: not so or n in so; A, P_ = "Adults/Male_Adult_", "Professions/"
    L_ = [("heroi", P_ + "Medical_Male_01", dict(px=2048, cabeca=2048, casaco=sobretudo, rosto="guto", rosto_k=dict(claro=.92, cor=.82, tinta="fff8f2"))),
        ("capanga1", A + "12", dict(corpo_k=dict(claro=.55, cor=.6, sujo=.5))), ("capanga2", P_ + "Wood_Male_01", dict(corpo_k=dict(claro=.6, cor=.55, sujo=.6))), ("capanga3", A + "11", dict(corpo_k=dict(claro=.7, cor=.7, sujo=.4))),
        ("capanga4", P_ + "Delivery_Male_01", dict(corpo_k=dict(claro=.62, cor=.7, sujo=.6))), ("capanga5", P_ + "Business_Male_05", dict(corpo_k=dict(claro=.85, cor=.75, sujo=.15))), ("capanga6", A + "04", dict(corpo_k=dict(claro=.7, cor=.5, sujo=.4))),
        ("capanga7", P_ + "Business_Male_04", dict(corpo_k=dict(claro=.75, cor=.7, sujo=.2))), ("capanga8", A + "05", dict(corpo_k=dict(claro=.55, cor=.6, sujo=.55))), ("capanga9", A + "07", dict(corpo_k=dict(claro=.65, cor=.65, sujo=.35))),
        ("tonho", A + "14", dict(corpo_k=dict(claro=.72, cor=.6, sujo=.45))), ("professor", A + "03", dict(corpo_k=dict(claro=.55, cor=.5, sujo=1.), rosto_k=dict(claro=.62, sujo=.8))),
        ("trava1", A + "18", dict(corpo_k=dict(claro=.55, cor=.5, sujo=1.), rosto_k=dict(sujo=.7))), ("trava2", A + "20", dict(corpo_k=dict(claro=.6, cor=.4, sujo=1.), rosto_k=dict(sujo=.8))),
        ("celine", "Adults/Female_Adult_07", dict(px=2048, cabeca=2048, corpo_k=dict(claro=.42, cor=.35, sujo=.25), rosto="celine", rosto_k=dict(claro=.92, cor=.86, tinta="fff8f2"))),
        ("trava3", "Adults/Female_Adult_14", dict(corpo_k=dict(claro=.5, cor=.4, sujo=1.), rosto_k=dict(claro=.7, cor=.5, sujo=.7))), ("trava4", "Adults/Female_Adult_13", dict(corpo_k=dict(claro=.5, cor=.4, sujo=1.), rosto_k=dict(claro=.7, cor=.5, sujo=.7))),
        ("tamandua1", P_ + "Construction_Male_02", dict(corpo_k=dict(farda="b8871c", claro=.62, cor=.85, sujo=.6))), ("tamandua2", P_ + "Construction_Male_03", dict(corpo_k=dict(farda="b8871c", claro=.58, cor=.85, sujo=.6))),
        ("tamandua3", P_ + "Construction_Male_05", dict(corpo_k=dict(farda="b8871c", claro=.66, cor=.85, sujo=.45))), ("tamandua4", P_ + "Construction_Male_06", dict(corpo_k=dict(farda="b8871c", claro=.55, cor=.85, sujo=.8))),
        ("bruto", P_ + "Fire_Male_02", dict(corpo_k=dict(claro=.62, cor=.85, sujo=.8))), ("guarda", P_ + "Security_Male_01", dict(corpo_k=dict(claro=.6, cor=.4, sujo=.2))), ("guarda2", P_ + "Police_Male_03", dict(corpo_k=dict(claro=.7, cor=.4, sujo=.2))),
        ("olimpio", P_ + "Gardener_Male_01", dict(corpo_k=dict(claro=.7, cor=.5, sujo=.4))), ("cido", A + "02", dict(cabeca=2048, corpo_k=dict(claro=.5, cor=.5, sujo=.7), rosto="cido", rosto_k=dict(claro=.92, cor=.82, tinta="fff8f2"))),
        ("quintela", P_ + "Business_Male_03", dict(cabeca=2048, corpo_k=dict(claro=.7, cor=.6, sujo=.0), rosto="quintela", rosto_k=dict(claro=.92, cor=.82, tinta="fff8f2"))),
        ("carimbo", A + "13", dict(corpo_k=dict(claro=.6, cor=.4, sujo=.15))), ("secretario", P_ + "Business_Male_07", dict(corpo_k=dict(claro=.75, cor=.6, sujo=.05)))]
    for n, d, k in L_:
        if quer(n): pessoa_real(n, d, **k)
