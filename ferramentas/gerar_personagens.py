"""Monta os personagens realistas do jogo.

Corpo, pele, roupa e cabelo: MakeHuman (CC0), lidos dos dados do vrm-avatar-maker.
Esqueleto e animacoes: Ultimate Modular Men, do Quaternius (CC0).
O corpo novo e preso no esqueleto velho, entao toda animacao que ja existia continua valendo.

Uso: python gerar_personagens.py <pasta do vrm-avatar-maker> <Suit.glb do Quaternius>
"""
import sys, os, json, gzip, struct
import numpy as np, cv2

FONTE = sys.argv[1] + "/web/assets/"
VELHO = sys.argv[2]
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "gente")
T = {"f": np.float32, "I": np.uint32, "H": np.uint16, "h": np.int16, "B": np.uint8}

def bloco(caminho):
    dados = gzip.open(FONTE + caminho + ".gz").read()
    return lambda e: np.frombuffer(dados, T[e[2]], e[1], e[0]).copy()
def ficha(caminho): return json.load(open(FONTE + caminho))

# ---------------------------------------------------------------- corpo
BASE = ficha("base.json"); _b = bloco("base.bin")
B_POS, B_SRC = _b(BASE["layout"]["positions"]).reshape(-1, 3), _b(BASE["layout"]["source"])
B_UV, B_IDX = _b(BASE["layout"]["uv"]).reshape(-1, 2), _b(BASE["layout"]["indices"]).reshape(-1, 3)
MAC = ficha("macros.json"); _m1, _m2 = bloco("macros.bin"), bloco(MAC["more"]["file"])
RIG = ficha("rig.json"); _s = bloco("skin.bin")
PJ, PW = _s(RIG["layout"]["joints"]).reshape(-1, 4), _s(RIG["layout"]["weights"]).reshape(-1, 4)

def alvo(nome):
    lay, le = (MAC["layout"], _m1) if nome + ":g" in MAC["layout"] else (MAC["more"]["layout"], _m2)
    g, d = lay[nome + ":g"], lay[nome + ":d"]
    out = np.zeros_like(B_POS)
    if g[1] == 0: return out
    n = g[1]; gb = le([g[0], n * 2, "B"]); idx = np.cumsum(gb[:n].astype(np.int64) | gb[n:].astype(np.int64) << 8) - 1
    c = d[1]; db = le([d[0], c * 2, "B"])                # bytes baixos e altos separados, todos os x, depois y, depois z
    v = (db[:c].astype(np.uint16) | db[c:].astype(np.uint16) << 8).view(np.int16).reshape(3, -1).T
    out[idx] = v * MAC["quant"]
    return out

def corpo(racas, idade, musculo, peso):
    """idade 0 jovem..1 velho; musculo e peso de -1 a 1"""
    p = B_POS.copy()
    eras = [("young", 1 - idade), ("old", idade)]
    ms = [("averagemuscle", 1 - abs(musculo)), ("maxmuscle" if musculo > 0 else "minmuscle", abs(musculo))]
    ps = [("averageweight", 1 - abs(peso)), ("maxweight" if peso > 0 else "minweight", abs(peso))]
    for era, we in eras:
        if we <= 0: continue
        for r, wr in racas.items(): p += alvo(f"{r}-male-{era}") * we * wr
        for m, wm in ms:
            for q, wq in ps:
                if wm * wq > 0: p += alvo(f"universal-male-{era}-{m}-{q}") * we * wm * wq
    return p

def peca(nome, pos):
    """Ajusta uma roupa no corpo: cada vertice segue tres vertices da pele"""
    f = ficha(f"items/{nome}.json"); le = bloco(f"items/{nome}.bin"); L = f["layout"]
    refs = le(L["refs"]).reshape(-1, 3).astype(np.int64); w = le(L["weights"]).reshape(-1, 3); off = le(L["offsets"]).reshape(-1, 3)
    esc = np.array([abs(pos[f["scale"][e][0], i] - pos[f["scale"][e][1], i]) / f["scale"][e][2] for i, e in enumerate("xyz")])
    pv = (pos[refs] * w[..., None]).sum(1) + off * esc
    # pesos dos ossos vem das mesmas tres referencias
    dens = np.zeros((len(refs), len(RIG["bones"])), np.float32)
    for k in range(3):
        for c in range(4): np.add.at(dens, (np.arange(len(refs)), PJ[refs[:, k], c]), PW[refs[:, k], c] * np.maximum(w[:, k], 0))
    src = le(L["source"])
    return pv, src, le(L["uv"]).reshape(-1, 2), le(L["indices"]).reshape(-1, 3), dens, le(L["delete"]), f

# ---------------------------------------------------------------- esqueleto velho
def abrir_glb(c):
    b = open(c, "rb").read(); n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]
GJ, GB = abrir_glb(VELHO)
def acc(i):
    a = GJ["accessors"][i]; v = GJ["bufferViews"][a["bufferView"]]
    n = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
    return np.frombuffer(GB, np.float32, a["count"] * n, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, n)
PELE = GJ["skins"][0]; JN = PELE["joints"]; NOMES = [GJ["nodes"][i]["name"] for i in JN]
IDX = {n: i for i, n in enumerate(NOMES)}; NO = {no: i for i, no in enumerate(JN)}
PAI = [-1] * len(JN)
for no in JN:
    for f in GJ["nodes"][no].get("children", []):
        if f in NO: PAI[NO[f]] = NO[no]
def ordem():
    feito, saida = set(), []
    def vai(i):
        if i in feito: return
        if PAI[i] >= 0: vai(PAI[i])
        feito.add(i); saida.append(i)
    for i in range(len(JN)): vai(i)
    return saida
ORD = ordem()
IBM = acc(PELE["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
OB = np.linalg.inv(IBM)
def orto(m):
    u, _, v = np.linalg.svd(m); return u @ v
R_VELHO = np.stack([orto(m[:3, :3]) for m in OB]); O_VELHO = OB[:, :3, 3]

def arco(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); c = a @ b; v = np.cross(a, b)
    if c > .99999: return np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)
def qmat(q):
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def matq(m):
    t = np.trace(m)
    if t > 0: s = np.sqrt(t + 1) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3
        s = np.sqrt(max(1e-9, 1 + m[i, i] - m[j, j] - m[k, k])) * 2; q = [0, 0, 0, (m[k, j] - m[j, k]) / s]
        q[i], q[j], q[k] = s / 4, (m[j, i] + m[i, j]) / s, (m[k, i] + m[i, k]) / s
    q = np.array(q); return q / np.linalg.norm(q)

MAPA = {"pelvis": "Hips", "spine_01": "Abdomen", "spine_02": "Torso", "spine_03": "Chest", "neck_01": "Neck", "head": "Head", "Root": "Hips"}
for l, L in (("l", "L"), ("r", "R")):
    MAPA |= {f"eye_{l}": "Head", f"clavicle_{l}": f"Shoulder.{L}", f"upperarm_{l}": f"UpperArm.{L}", f"lowerarm_{l}": f"LowerArm.{L}", f"hand_{l}": f"Wrist.{L}",
             f"thigh_{l}": f"UpperLeg.{L}", f"calf_{l}": f"LowerLeg.{L}", f"foot_{l}": f"Foot.{L}", f"ball_{l}": f"Foot.{L}"}
    for d, D in (("index", "Index"), ("middle", "Middle"), ("ring", "Ring"), ("pinky", "Pinky")):
        for k in (1, 2, 3): MAPA[f"{d}_0{k}_{l}"] = f"{D}{k+1}.{L}"
    for k in (1, 2, 3): MAPA[f"thumb_0{k}_{l}"] = f"Thumb{k}.{L}"
BI = {b["name"]: i for i, b in enumerate(RIG["bones"])}
M_OSSO = np.array([IDX[MAPA.get(b["name"], "Head")] for b in RIG["bones"]])
FILHO = {"Abdomen": "Torso", "Torso": "Chest", "Chest": "Neck", "Neck": "Head"}
for L in "LR":
    FILHO |= {f"Shoulder.{L}": f"UpperArm.{L}", f"UpperArm.{L}": f"LowerArm.{L}", f"LowerArm.{L}": f"Wrist.{L}", f"Wrist.{L}": f"Middle2.{L}", f"UpperLeg.{L}": f"LowerLeg.{L}", f"LowerLeg.{L}": f"Foot.{L}"}
    for D in ("Index", "Middle", "Ring", "Pinky"):
        for k in (1, 2, 3): FILHO[f"{D}{k}.{L}"] = f"{D}{k+1}.{L}"
    for k in (1, 2): FILHO[f"Thumb{k}.{L}"] = f"Thumb{k+1}.{L}"

def juntas(pos):
    """Posicao de cada osso velho dentro do corpo novo"""
    def ponto(r): return pos[RIG["cubes"][r["cube"]]].mean(0) if "cube" in r else pos[r["mean"]].mean(0)
    o = O_VELHO.copy(); nova = {}
    for b in RIG["bones"]:
        n = MAPA.get(b["name"])
        if n and not b["name"].startswith(("ball", "eye", "Root")): nova[n] = ponto(b["head"])
    for L in "LR":
        for D in ("Index", "Middle", "Ring", "Pinky"): nova[f"{D}1.{L}"] = nova[f"Wrist.{L}"] * .7 + nova[f"{D}2.{L}"] * .3
    nova["Body"] = nova["Hips"].copy(); nova["Hips"] = nova["Hips"] + [0, .025, 0]
    for n, p in nova.items(): o[IDX[n]] = p
    r = R_VELHO.copy()
    for i in ORD:
        n = NOMES[i]
        if n in FILHO: r[i] = arco(O_VELHO[IDX[FILHO[n]]] - O_VELHO[i], o[IDX[FILHO[n]]] - o[i]) @ R_VELHO[i]
        elif n[:-3] in ("Index", "Middle", "Ring", "Pinky") or n.startswith("Thumb3") or n[:-2] in ("Index4", "Middle4", "Ring4", "Pinky4"):
            p = PAI[i]; r[i] = r[p] @ R_VELHO[p].T @ R_VELHO[i]
    # no esqueleto velho a clavicula aponta quase pra cima. No corpo novo ela fica natural na pose parada
    for L in "LR": r[IDX[f"Shoulder.{L}"]] = PARADO[IDX[f"Shoulder.{L}"]]
    return o, r

# ---------------------------------------------------------------- animacao
def local_velho(anim, quadros):
    """rotacao e posicao local de cada osso em cada instante"""
    n = len(JN); rot = np.zeros((len(quadros), n, 4)); tra = np.zeros((len(quadros), n, 3))
    for i, no in enumerate(JN):
        rot[:, i] = GJ["nodes"][no].get("rotation", [0, 0, 0, 1]); tra[:, i] = GJ["nodes"][no].get("translation", [0, 0, 0])
    for c in anim["channels"]:
        i = NO.get(c["target"]["node"]); cam = c["target"]["path"]
        if i is None or cam == "scale": continue
        s = anim["samplers"][c["sampler"]]; t, v = acc(s["input"])[:, 0], acc(s["output"])
        if cam == "rotation":
            v = v.copy()
            for k in range(1, len(v)):
                if v[k] @ v[k - 1] < 0: v[k] *= -1
        out = np.stack([np.interp(quadros, t, v[:, k]) for k in range(v.shape[1])], 1)
        if cam == "rotation": rot[:, i] = out / np.linalg.norm(out, axis=1, keepdims=True)
        else: tra[:, i] = out
    return rot, tra

def _parado():
    rot, _ = local_velho(next(a for a in GJ["animations"] if a["name"] == "Idle_Gun"), np.array([0.0])); G = np.zeros((len(JN), 3, 3))
    for i in ORD: m = qmat(rot[0, i]); G[i] = m if PAI[i] < 0 else G[PAI[i]] @ m
    return G
PARADO = _parado()

def animar(o, r):
    saidas = []; loc = np.zeros_like(o)
    for i in ORD:
        p = PAI[i]; loc[i] = o[i] if p < 0 else r[p].T @ (o[i] - o[p])
    ie = [IDX["Foot.L"], IDX["Foot.R"]]; ic = [IDX["LowerLeg.L"], IDX["LowerLeg.R"]]; ib, ir = IDX["Body"], IDX["Root"]
    def rodar(an, quadros, desce):
        rot, tra = local_velho(an, quadros); F = len(quadros)
        G = np.zeros((F, len(JN), 3, 3)); P = np.zeros((F, len(JN), 3)); pes = np.zeros((F, 2, 3)); body = np.zeros((F, 3))
        alt = o[ib][1] / O_VELHO[ib][1]
        for f in range(F):
            for i in ORD:
                m = qmat(rot[f, i]); p = PAI[i]
                l = loc[i] if i != ib else tra[f, i] * np.array([1, alt, 1]) + [0, desce, 0]
                if i == ir: l = tra[f, i]
                G[f, i], P[f, i] = (m, l) if p < 0 else (G[f, p] @ m, P[f, p] + G[f, p] @ l)
            body[f] = tra[f, ib] * np.array([1, alt, 1]) + [0, desce, 0]
            for k in (0, 1):
                fim = P[f, ic[k]] + G[f, ic[k]] @ (r[ic[k]].T @ (o[ie[k]] - o[ic[k]]))
                pes[f, k] = G[f, ir].T @ (fim - P[f, ir])
        return rot, body, pes
    # acerta a altura do quadril pra sola encostar no chao quando parado
    parado = next(a for a in GJ["animations"] if a["name"] == "Idle_Gun")
    _, _, p0 = rodar(parado, np.array([0.0]), 0.0)
    desce = o[ie[0]][1] - p0[0, :, 1].min()
    for a in GJ["animations"]:
        if a["name"] in ("Sword_Slash", "Idle_Sword", "Punch_Left", "Punch_Right", "Wave"): continue
        fim = max(acc(s["input"]).max() for s in a["samplers"]); q = np.linspace(0, fim, max(2, int(round(fim * 30)) + 1))
        saidas.append((a["name"], q, *rodar(a, q, desce)))
    return loc, saidas

# ---------------------------------------------------------------- glb
class Glb:
    def __init__(s): s.j = {"asset": {"version": "2.0", "generator": "chumbo grosso"}, "bufferViews": [], "accessors": [], "nodes": [], "meshes": [], "materials": [], "skins": [], "animations": []}; s.b = bytearray()
    def add(s, a, tipo, minmax=False):
        a = np.ascontiguousarray(a); c = {np.dtype(np.float32): 5126, np.dtype(np.uint32): 5125, np.dtype(np.uint16): 5123}[a.dtype]
        while len(s.b) % 4: s.b.append(0)
        s.j["bufferViews"].append({"buffer": 0, "byteOffset": len(s.b), "byteLength": a.nbytes}); s.b += a.tobytes()
        e = {"bufferView": len(s.j["bufferViews"]) - 1, "componentType": c, "count": len(a), "type": tipo}
        if minmax: e["min"], e["max"] = np.atleast_1d(a.min(0)).tolist(), np.atleast_1d(a.max(0)).tolist()
        s.j["accessors"].append(e); return len(s.j["accessors"]) - 1
    def salvar(s, c):
        while len(s.b) % 4: s.b.append(0)
        s.j["buffers"] = [{"byteLength": len(s.b)}]; t = json.dumps(s.j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
        open(c, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(s.b)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(s.b), b"BIN\0") + bytes(s.b))

def normais(pos, tri, src):
    """normal suave calculada no vertice original, pra costura de UV nao aparecer"""
    n = np.zeros((src.max() + 1, 3)); f = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    for k in range(3): np.add.at(n, src[tri[:, k]], f)
    n = n[src]; return (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)).astype(np.float32)

def montar(nome, corpo_cfg, pecas):
    pos = corpo(*corpo_cfg)
    pos_m = pos / BASE["unitsPerMeter"]
    chao = pos_m[B_SRC].min(0)[1]; pos_m[:, 1] -= chao
    esc = 1.80 / (pos_m[B_SRC].max(0)[1])                 # todo mundo perto de 1,80 m
    pos_m *= esc
    o, r = juntas(pos_m); loc, anims = animar(o, r)
    partes = []; apagar = np.zeros(len(pos), bool); fino = {}
    for p, mat in pecas:
        pv, src, uv, tri, dens, dele, f = peca(p, pos); pv = pv / BASE["unitsPerMeter"]; pv[:, 1] -= chao; pv *= esc
        apagar[dele.astype(np.int64)] = True
        ps = pv if len(pv) == len(src) else pv[src]; dn = dens if len(pv) == len(src) else dens[src]
        partes.append((mat, ps, uv, tri, dn, src))
    tri = B_IDX[~apagar[B_SRC[B_IDX]].any(1)]
    dens = np.zeros((len(B_SRC), len(RIG["bones"])), np.float32)
    for c in range(4): np.add.at(dens, (np.arange(len(B_SRC)), PJ[B_SRC, c]), PW[B_SRC, c])
    partes.insert(0, ("Pele", pos_m[B_SRC], B_UV, tri, dens, B_SRC))

    g = Glb(); n0 = 0
    for i, n in enumerate(NOMES):
        p = PAI[i]; m = r[i] if p < 0 else r[p].T @ r[i]
        no = {"name": n, "rotation": matq(m).tolist(), "translation": loc[i].tolist()}
        f = [k for k in range(len(JN)) if PAI[k] == i]
        if f: no["children"] = f
        g.j["nodes"].append(no)
    ibm = np.zeros((len(JN), 4, 4), np.float32); ibm[:, 3, 3] = 1
    for i in range(len(JN)): ibm[i, :3, :3] = r[i].T; ibm[i, :3, 3] = -r[i].T @ o[i]
    g.j["skins"].append({"name": "Esqueleto", "joints": list(range(len(JN))), "inverseBindMatrices": g.add(ibm.transpose(0, 2, 1).reshape(-1, 16).astype(np.float32), "MAT4")})
    filhos = [IDX["Root"]]; total = 0
    for mat, ps, uv, tri, dens, src in partes:
        dv = np.zeros((len(ps), len(JN)), np.float32)
        for k in range(len(RIG["bones"])): dv[:, M_OSSO[k]] += dens[:, k]
        ji = np.argsort(-dv, 1)[:, :4]; jw = np.take_along_axis(dv, ji, 1); jw /= np.maximum(jw.sum(1, keepdims=True), 1e-9)
        usado = np.unique(tri); novo = np.full(len(ps), -1, np.int64); novo[usado] = np.arange(len(usado))
        nn = normais(ps, tri, src)
        prim = {"attributes": {"POSITION": g.add(ps[usado].astype(np.float32), "VEC3", True), "NORMAL": g.add(nn[usado], "VEC3"), "TEXCOORD_0": g.add((uv[usado] * [1, -1] + [0, 1]).astype(np.float32), "VEC2"),
                               "JOINTS_0": g.add(ji[usado].astype(np.uint16), "VEC4"), "WEIGHTS_0": g.add(jw[usado].astype(np.float32), "VEC4")},
                "indices": g.add(novo[tri].reshape(-1).astype(np.uint32), "SCALAR"), "material": len(g.j["materials"])}
        g.j["materials"].append({"name": mat}); g.j["meshes"].append({"name": mat, "primitives": [prim]})
        g.j["nodes"].append({"name": mat, "mesh": len(g.j["meshes"]) - 1, "skin": 0}); filhos.append(len(g.j["nodes"]) - 1); total += len(tri)
    g.j["nodes"].append({"name": "CharacterArmature", "children": filhos}); g.j["scenes"] = [{"nodes": [len(g.j["nodes"]) - 1]}]; g.j["scene"] = 0
    for an, q, rot, body, pes in anims:
        a = {"name": an, "samplers": [], "channels": []}; t = g.add(q.astype(np.float32), "SCALAR", True)
        def canal(i, cam, v, tipo): a["samplers"].append({"input": t, "output": g.add(v.astype(np.float32), tipo), "interpolation": "LINEAR"}); a["channels"].append({"sampler": len(a["samplers"]) - 1, "target": {"node": i, "path": cam}})
        for i, n in enumerate(NOMES):
            if not n.startswith("PT"): canal(i, "rotation", rot[:, i], "VEC4")
        canal(IDX["Body"], "translation", body, "VEC3"); canal(IDX["Foot.L"], "translation", pes[:, 0], "VEC3"); canal(IDX["Foot.R"], "translation", pes[:, 1], "VEC3")
        g.j["animations"].append(a)
    g.salvar(f"{SAIDA}/{nome}.glb"); print(nome, "triangulos", total, "altura", round(float((partes[0][1]).max(0)[1]), 2), "KB", len(g.b) // 1024)

# ---------------------------------------------------------------- texturas
def tex(entrada, saida, n=1024, mexer=None, normal=0.0):
    i = cv2.imread(FONTE + "textures/" + entrada, cv2.IMREAD_UNCHANGED); i = cv2.resize(i, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    if mexer: i[..., :3] = mexer(i[..., :3])
    ext = "png" if i.shape[2] == 4 else "jpg"
    cv2.imwrite(f"{SAIDA}/tex/{saida}.{ext}", (np.clip(i, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90] if ext == "jpg" else [])
    if normal:
        # relevo tirado da propria foto: dobras e costuras escuras viram fundo
        l = cv2.cvtColor((np.clip(i[..., :3], 0, 1) * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        l = l / (cv2.GaussianBlur(l, (0, 0), 24) + .12); h = cv2.GaussianBlur(l, (0, 0), 1.0) + .8 * cv2.GaussianBlur(l, (0, 0), 3.5)
        dx, dy = cv2.Sobel(h, cv2.CV_32F, 1, 0) * normal, cv2.Sobel(h, cv2.CV_32F, 0, 1) * normal
        nn = np.dstack([np.ones_like(dx), dy, -dx]); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
        cv2.imwrite(f"{SAIDA}/tex/{saida}_n.jpg", ((nn * .5 + .5) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])

rng = np.random.default_rng(5)
def nuvem(n, f):
    a = np.zeros((n, n), np.float32); s = 1.0
    for _ in range(5): a += s * cv2.resize(rng.random((f, f)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC); s *= .55; f *= 2
    return (a - a.min()) / (a.max() - a.min())
def cor(h): return np.array([int(h[i:i + 2], 16) for i in (4, 2, 0)], np.float32) / 255
def pano(tinta="ffffff", satura=1.0, escuro=1.0, sujeira=.35, contraste=1.0):
    def f(i):
        g = i.mean(2, keepdims=True); i = g + (i - g) * satura; i = (i - .5) * contraste + .5
        s = nuvem(i.shape[0], 5)[..., None]; m = np.clip((nuvem(i.shape[0], 9)[..., None] - .55) * 4, 0, 1)
        return np.clip(i, 0, 1) * cor(tinta) * escuro * (1 - sujeira * s) * (1 - .35 * sujeira * m)
    return f
MASCARA = cv2.imread(FONTE + "masks/mask_beard.png", cv2.IMREAD_UNCHANGED)
def pele(tinta="ffffff", barba=0.0, escuro=1.0, satura=.72):
    def f(i):
        n = i.shape[0]; g = i.mean(2, keepdims=True); i = (g + (i - g) * satura) * cor(tinta) * escuro
        poro = cv2.GaussianBlur(rng.standard_normal((n, n)).astype(np.float32), (0, 0), .9)[..., None]
        i = i * (1 + .07 * poro) * (.84 + .24 * nuvem(n, 24)[..., None])
        if barba:       # barba por fazer: pontinhos escuros onde a mascara manda
            m = MASCARA[..., 3] if MASCARA.ndim == 3 and MASCARA.shape[2] == 4 else (MASCARA if MASCARA.ndim == 2 else MASCARA[..., 0])
            m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
            i = i * (1 - m * barba * (.55 + .3 * np.clip(poro * 2, -1, 1))) + m * barba * np.array([.035, .03, .025])
        return i
    return f

if __name__ == "__main__":
    os.makedirs(SAIDA + "/tex", exist_ok=True)
    rosto = lambda sob, cab: [("low-poly", "Olho"), (sob, "Sobrancelha"), ("eyelashes01", "Cilio")] + ([(cab, "Cabelo")] if cab else [])
    montar("heroi", ({"caucasian": .72, "african": .28}, .45, .45, .05), [("male_elegantsuit01", "Roupa"), ("shoes02", "Sapato")] + rosto("eyebrow001", "short02"))
    montar("capanga1", ({"caucasian": .5, "african": .5}, .18, .5, .1), [("male_casualsuit05", "Roupa"), ("shoes04", "Sapato")] + rosto("eyebrow006", "short04"))
    montar("capanga2", ({"african": .8, "caucasian": .2}, .25, .75, .35), [("male_casualsuit06", "Roupa"), ("shoes02", "Sapato")] + rosto("eyebrow009", None))
    montar("capanga3", ({"caucasian": .85, "asian": .15}, .55, .1, .65), [("male_casualsuit03", "Roupa"), ("shoes06", "Sapato")] + rosto("eyebrow003", "short01"))
    montar("capanga4", ({"caucasian": .6, "african": .4}, .7, .2, .15), [("male_worksuit01", "Roupa"), ("shoes01", "Sapato")] + rosto("eyebrow011", None))
    tex("male_elegantsuit01.jpg", "roupa_heroi", 1024, pano(escuro=1.25, sujeira=.35), 2.2)
    tex("male_casualsuit05.jpg", "roupa_capanga1", 1024, pano(satura=.55, escuro=.72, sujeira=.5), 2.2)
    tex("male_casualsuit06.jpg", "roupa_capanga2", 1024, pano(satura=.5, escuro=.62, sujeira=.6), 2.6)
    tex("male_casualsuit03.jpg", "roupa_capanga3", 1024, pano(satura=.6, escuro=.75, sujeira=.45), 2.0)
    tex("male_worksuit01.jpg", "roupa_capanga4", 1024, pano(satura=.45, escuro=.55, sujeira=.6), 2.2)
    for a, b in (("shoes02", "sapato_heroi"), ("shoes04", "sapato_capanga1"), ("shoes02", "sapato_capanga2"), ("shoes06", "sapato_capanga3"), ("shoes01", "sapato_capanga4")): tex(a + ".jpg", b, 512, pano(satura=.7, escuro=.7))
    tex("skin_middleage_caucasian_male.jpg", "pele_heroi", 1024, pele("f2ded0", 0.75, 0.8), .9)
    tex("skin_young_caucasian_male.jpg", "pele_capanga1", 1024, pele("d8b296", 0.45, 0.78), .9)
    tex("skin_young_african_male.jpg", "pele_capanga2", 1024, pele("ffffff", 0.5, 1.2), .9)
    tex("skin_middleage_caucasian_male.jpg", "pele_capanga3", 1024, pele("ecd0ba", 0.95, 0.8), .9)
    tex("skin_old_caucasian_male.jpg", "pele_capanga4", 1024, pele("c9a286", 0.6, 0.82), .9)
    for c in ("short01", "short02", "short04"): tex(c + ".webp", "cabelo_" + c, 512, lambda i: i * .5)
    for s in ("eyebrow001", "eyebrow003", "eyebrow006", "eyebrow009", "eyebrow011"): tex(s + ".webp", s, 256, lambda i: i * .6)
    tex("eyelashes01.webp", "cilio", 256); tex("eye_brown.jpg", "olho", 256)
