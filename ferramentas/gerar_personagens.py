"""Monta os personagens realistas do jogo.

Corpo, pele, roupa e cabelo: MakeHuman (CC0), lidos dos dados do vrm-avatar-maker.
Esqueleto e animacoes: Ultimate Modular Men, do Quaternius (CC0).
O corpo novo e preso no esqueleto velho, entao toda animacao que ja existia continua valendo.

Costura, dobra, desgaste, casaco, cinto, corrente, bone, relogio e cabelo em fios: feitos aqui (gente_malha.py e gente_pintura.py).

Uso: python gerar_personagens.py <pasta do vrm-avatar-maker> <Suit.glb do Quaternius> [nomes...]
"""
import sys, os, json, gzip, struct
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gente_malha import *
from gente_pintura import *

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

MOD = ficha("modifiers.json"); _mm = bloco("modifiers.bin"); CARA = ficha("faces.json"); _mf = bloco("faces.bin")
def alvo_cara(nome):
    J, le = (MOD, _mm) if nome + ":g" in MOD["layout"] else (CARA, _mf)
    g, d = J["layout"][nome + ":g"], J["layout"][nome + ":d"]; n = g[1]; gb = le([g[0], n * 2, "B"])
    idx = np.cumsum(gb[:n].astype(np.int64) | gb[n:].astype(np.int64) << 8) - 1; c = d[1]; db = le([d[0], c * 2, "B"])
    v = (db[:c].astype(np.uint16) | db[c:].astype(np.uint16) << 8).view(np.int16).reshape(3, -1).T
    out = np.zeros_like(B_POS); out[idx] = v * J["quant"]; return out

def corpo(racas, idade, musculo, peso, cara=None):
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
    for k, v in (cara or {}).items():
        for nome in ([k.replace("*", "l"), k.replace("*", "r")] if "*" in k else [k + "Left", k + "Right"] if k + "Left" in CARA["targets"] else [k]): p += alvo_cara(nome) * v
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


# ---------------------------------------------------------------- pessoa
UM = np.eye(len(JN), dtype=np.float32)[M_OSSO]
def osso(n): return np.eye(len(JN), dtype=np.float32)[IDX[n]]
B_UVI = B_UV * [1, -1] + [0, 1]
OLHO_Y = 1.0

class Pessoa:
    """corpo pronto, esqueleto encaixado, e a porta pra vestir as pecas do MakeHuman"""
    def __init__(s, *forma):
        s.pos = corpo(*forma); p = s.pos / BASE["unitsPerMeter"]; s.chao = p[B_SRC].min(0)[1]; p[:, 1] -= s.chao
        s.esc = 1.80 / p[B_SRC].max(0)[1]; p *= s.esc; s.p = p                 # todo mundo perto de 1,80 m
        s.o, s.r = juntas(p); s.apagar = np.zeros(len(p), bool)
        d = np.zeros((len(p), len(RIG["bones"])), np.float32)
        for c in range(4): np.add.at(d, (np.arange(len(p)), PJ[:, c]), PW[:, c])
        s.corpo = Malha(p, B_SRC[B_IDX], B_UVI[B_IDX], d @ UM)
    def j(s, n): return s.o[IDX[n]]
    def veste(s, nome, apaga=True):
        """devolve os pedacos soltos da peca, na ordem em que aparecem"""
        pv, src, uv, tri, dens, dele, f = peca(nome, s.pos); pv = pv / BASE["unitsPerMeter"]; pv[:, 1] -= s.chao; pv *= s.esc
        if apaga: s.apagar[dele.astype(np.int64)] = True
        m = Malha(pv, src[tri] if len(pv) != len(src) else tri, (uv * [1, -1] + [0, 1])[tri], dens @ UM); l = m.ilhas()
        return [m.so(l == k) for k in dict.fromkeys(l.tolist())]
    def pele(s, mostrar=None):
        a = s.apagar.copy()
        if mostrar is not None: a &= ~mostrar(s.p)
        return s.corpo.so(~a[s.corpo.tri].any(1))

def curva(m):
    """quina pra fora da positivo, canto pra dentro da negativo"""
    n = m.normais(); e = np.concatenate([m.tri[:, [0, 1]], m.tri[:, [1, 2]], m.tri[:, [2, 0]]]); d = norm(m.pos[e[:, 0]] - m.pos[e[:, 1]])
    c = np.zeros(len(m.pos)); q = np.zeros(len(m.pos)); np.add.at(c, e[:, 0], (n[e[:, 0]] * d).sum(1)); np.add.at(q, e[:, 0], 1); return c / np.maximum(q, 1)

def manga(P, g):
    """onde o ponto esta no braco: distancia do cotovelo ao longo do braco, angulo em volta, e quanto e braco"""
    t = np.zeros(len(P)); co = np.zeros(len(P)); se = np.zeros(len(P)); e_braco = np.zeros(len(P))
    for L, sinal in (("L", 1), ("R", -1)):
        O, E, W = g.j(f"UpperArm.{L}"), g.j(f"LowerArm.{L}"), g.j(f"Wrist.{L}"); q = P[:, 0] * sinal > .12
        a, b = norm(E - O), norm(W - E); ta = (P - E) @ a; tb = (P - E) @ b; baixo = ta + tb > 0; tt = np.where(baixo, tb, ta); eixo = np.where(baixo[:, None], b, a)
        v = P - E - eixo * tt[:, None]; f = norm(np.array([0, 0, 1.0]) - eixo * eixo[:, 2:3]); l = np.cross(eixo, f)
        t[q] = tt[q]; co[q] = (norm(v) * f).sum(1)[q]; se[q] = (norm(v) * l).sum(1)[q]
        e_braco[q] = np.where(baixo, 1, sobe((P - O) @ a, .01, .10))[q]
    return t, co, se, e_braco

def dobras(P, g, grosso=1.0):
    """altura (m) das dobras do pano: cotovelo, punho, axila e cintura"""
    P = np.asarray(P, float); h = np.zeros(len(P)); t, co, se, br = manga(P, g); w = nuvem(P, 14, 2, 1) - .5
    a = br > .02
    onda = np.cos(2 * np.pi * (t / .030 + .55 * se + 1.6 * w)); onda = np.sign(onda) * np.abs(onda) ** .8
    h += br * a * onda * .0042 * sino(t - .004, .062) * (.35 + .65 * sobe(co, -.7, .7))                       # sanfona do cotovelo
    c = np.stack([t * 13 + se * 1.1, co * 1.3, se * 1.3 + np.sign(P[:, 0]) * 3], 1)
    h += br * a * (crista(c, 1.0, 2) ** 2.2 - .3) * .0045 * (1 - .5 * sino(t, .05))                               # torcao da manga
    h += br * a * np.cos(2 * np.pi * (t / .021 + 1.5 * w + .3 * co)) * .0022 * sobe(t, .15, .23)                    # monte no punho
    tr = 1 - br; y = P[:, 1]
    d = np.stack([P[:, 0] * 5, y * 9 + np.abs(P[:, 0]) * 12, P[:, 2] * 5], 1)
    h += tr * (crista(d, 1.0, 3) ** 2.5 - .25) * .0050 * sobe(np.abs(P[:, 0]), .03, .15) * sobe(y, 1.05, 1.2)       # puxado da axila
    d = np.stack([P[:, 0] * 4, y * 26 + w * 3, P[:, 2] * 4], 1)
    h += tr * (crista(d, 1.0, 1) ** 1.8 - .3) * .0040 * sino(y - 1.12, .07)                                       # amassado em cima do cinto
    return h * grosso

def dobras_calca(P, g):
    P = np.asarray(P, float); h = np.zeros(len(P)); w = nuvem(P, 11, 2, 2) - .5; lado = np.sign(P[:, 0]); y = P[:, 1]
    jy, py = g.j("LowerLeg.L")[1], g.j("Foot.L")[1]; cx = np.interp(y, [py, jy, g.j("UpperLeg.L")[1]], [g.j("Foot.L")[0], g.j("LowerLeg.L")[0], g.j("UpperLeg.L")[0]])
    cz = np.interp(y, [py, jy, g.j("UpperLeg.L")[1]], [g.j("Foot.L")[2], g.j("LowerLeg.L")[2], g.j("UpperLeg.L")[2]]); th = np.arctan2(np.abs(P[:, 0]) - cx, P[:, 2] - cz)
    tras = sobe(-np.cos(th), -.2, .8)
    h += np.cos(2 * np.pi * ((y - jy) / .032 + .5 * np.sin(th) + 1.8 * w)) * .0034 * sino(y - jy, .075) * (.3 + .7 * tras)
    h += np.cos(2 * np.pi * ((y - py) / .030 + .35 * np.sin(th + lado) + 1.7 * w)) * .0040 * sobe(-(y - py), -.20, -.05)       # sobra em cima do sapato
    d = np.stack([np.cos(th) * 1.2 + lado * 3, y * 7 + np.cos(th) * 1.0, np.sin(th) * 1.2], 1); h += (crista(d, 1.0, 1) ** 2.2 - .3) * .0040
    return h, th, lado

def amassar(m, f, forca=1.0):
    r = m.copia(); r.pos = m.pos + m.normais() * (f(m.pos) * forca)[:, None]; return r

# ---------------------------------------------------------------- tintas
MASCARA = cv2.imread(FONTE + "masks/mask_beard.png", cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
def foto(n): return ler(FONTE + "textures/" + n)

def couro(P, N, dens, g, base="2b211a", gasto="7a5a3c", uso=.6, quina=None, h=None, linha=None):
    """couro velho: mancha, vinco claro, quina comida. h: relevo que ja existe (costura, dobra)"""
    h = np.zeros(len(P)) if h is None else h; linha = np.zeros(len(P)) if linha is None else linha; quina = np.zeros(len(P)) if quina is None else quina
    a, b = nuvem(P, 5, 4, 0), nuvem(P, 21, 4, 2); fino = nuvem(P, 160, 2, 1)
    vinco = np.maximum(crista(P, (30, 44, 30), 1), crista(P + a[:, None] * .02, (52, 38, 52), 3)) ** 14 * sobe(b, .35, .7)       # rede de vinquinhos
    risco = crista(P @ np.array([[.8, .6, 0], [-.6, .8, 0], [0, 0, 1.0]]), (14, 160, 40), 2) ** 30 * sobe(nuvem(P, 9, 2, 3), .55, .75)
    c = mistura(cor(base) * .72, cor(base) * 1.35, a); c = mistura(c, cor(base) * cor("ffd9b0") * 1.25, .35 * sobe(b, .55, .9))
    comeu = np.clip(sobe(quina + .10 * (b - .5) + .06 * (fino - .5), .05, .22) * uso * 1.3, 0, 1); roca = sobe(a * .35 + b * .65, .66, .86) * uso * .38
    gas = np.clip(comeu + roca * (.5 + .5 * fino), 0, 1); c = mistura(c, cor(gasto) * (.75 + .5 * b[:, None]), gas * .75)
    c = mistura(c, cor(gasto) * 1.05, np.clip(vinco * .30 + risco * .45, 0, 1) * uso); c = c * (1 - .45 * sobe(-quina, .02, .2))[:, None]
    c = mistura(c, cor("8c7a62") * .8, linha * .8)
    r = .44 + .16 * (b - .5) + .20 * gas + .10 * vinco - .10 * sobe(a, .6, .9) + .15 * linha
    return c, h - .00035 * vinco - .0002 * risco + .00012 * (fino - .5), np.clip(r, .25, .9)

def pano(t, c, dobra, g, sujo=.4, trama=0.0, base_r=.82):
    """tecido comum: claro na crista, escuro no fundo, sujeira na barra"""
    a, b = nuvem(t.P, 4, 4, 1), nuvem(t.P, 17, 4, 2); fino = nuvem(t.P, 240, 2, 0)
    c = c * (.86 + .20 * a + .10 * (fino - .5))[:, None] * (1 + np.clip(dobra * 55, -.30, .16))[:, None]
    c = mistura(c, c * cor("9a8a74"), sujo * sobe(b * .45 + a * .55, .42, .85) * .5); return c, np.clip(base_r + .10 * (b - .5), 0, 1)

# ---------------------------------------------------------------- fechar o personagem
IMPORTA = """[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="res://assets/gente/tex/{a}"

[params]

compress/mode=2
compress/high_quality=false
compress/normal_map={n}
mipmaps/generate=true
mipmaps/preserve_alpha_test_coverage={alfa}
mipmaps/alpha_test_threshold=0.4
detect_3d/compress_to=0
"""
def gravar(arq, img, q=93):
    """imagem mais a ficha de importacao: comprimida na placa e com mipmap, senao pesa e pisca de longe"""
    c = f"{SAIDA}/tex/{arq}"
    if arq.endswith("png"): cv2.imwrite(c, cv2.cvtColor((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGBA2BGRA))
    else: salvar(c, img, q)
    if not os.path.exists(c + ".import"): open(c + ".import", "w").write(IMPORTA.format(a=arq, n=1 if "_n." in arq else 2, alfa="true" if arq.endswith("png") else "false"))

def fechar(nome, g, malhas, tintas, ao_px=1024):
    """malhas: nome -> Malha. tintas: nome -> (tamanho, funcao(tela) -> cor, altura, aspereza, metal, importancia)"""
    uvs = {k: (arrumar(malhas[k], v[0], v[2] if len(v) > 2 else None, folga=max(3, v[0] // 340)) if k in tintas else malhas[k].uv) for k, v in {k: tintas.get(k) for k in malhas}.items()}
    ao = sombra({k: m for k, m in malhas.items() if k not in ("Cabelo",)}, uvs, list(tintas), ao_px)
    for k, v in tintas.items():
        t = Tela(malhas[k], uvs[k], v[0]); t.ao = np.clip(t.le(ao[k]), 0, 1); c, h, r, me = v[1](t); a = "%s_%s" % (k.lower(), nome)
        gravar(a + ".jpg", t.cheia(c * (.62 + .38 * t.ao[:, None]))); gravar(a + "_n.jpg", t.relevo(h) * .5 + .5, 92)
        gravar(a + "_r.jpg", np.dstack([t.cheia(t.ao), t.cheia(r), t.cheia(np.broadcast_to(np.float32(me), r.shape))]), 90)
    loc, anims = animar(g.o, g.r); o, r = g.o, g.r
    gl = Glb()
    for i, n in enumerate(NOMES):
        p = PAI[i]; m = r[i] if p < 0 else r[p].T @ r[i]; no = {"name": n, "rotation": matq(m).tolist(), "translation": loc[i].tolist()}
        f = [k for k in range(len(JN)) if PAI[k] == i]
        if f: no["children"] = f
        gl.j["nodes"].append(no)
    ibm = np.zeros((len(JN), 4, 4), np.float32); ibm[:, 3, 3] = 1
    for i in range(len(JN)): ibm[i, :3, :3] = r[i].T; ibm[i, :3, 3] = -r[i].T @ o[i]
    gl.j["skins"].append({"name": "Esqueleto", "joints": list(range(len(JN))), "inverseBindMatrices": gl.add(ibm.transpose(0, 2, 1).reshape(-1, 16).astype(np.float32), "MAT4")})
    filhos = [IDX["Root"]]; total = 0; conta = {}
    for mat, m in malhas.items():
        nn = getattr(m, "nor", None); nn = m.normais() if nn is None else nn; uv = uvs[mat]
        ch = np.concatenate([m.tri.reshape(-1, 1), np.round(uv.reshape(-1, 2) * 65536)], 1).astype(np.int64); u, pri, inv = np.unique(ch, axis=0, return_index=True, return_inverse=True)
        v = u[:, 0]; ji = np.argsort(-m.peso[v], 1)[:, :4]; jw = np.take_along_axis(m.peso[v], ji, 1); jw = jw / np.maximum(jw.sum(1, keepdims=True), 1e-9)
        prim = {"attributes": {"POSITION": gl.add(m.pos[v].astype(np.float32), "VEC3", True), "NORMAL": gl.add(nn[v].astype(np.float32), "VEC3"), "TEXCOORD_0": gl.add(uv.reshape(-1, 2)[pri].astype(np.float32), "VEC2"),
                               "JOINTS_0": gl.add(ji.astype(np.uint16), "VEC4"), "WEIGHTS_0": gl.add(jw.astype(np.float32), "VEC4")},
                "indices": gl.add(inv.reshape(-1).astype(np.uint32), "SCALAR"), "material": len(gl.j["materials"])}
        gl.j["materials"].append({"name": mat}); gl.j["meshes"].append({"name": mat, "primitives": [prim]})
        gl.j["nodes"].append({"name": mat, "mesh": len(gl.j["meshes"]) - 1, "skin": 0}); filhos.append(len(gl.j["nodes"]) - 1); total += len(m.tri); conta[mat] = len(m.tri)
    gl.j["nodes"].append({"name": "CharacterArmature", "children": filhos}); gl.j["scenes"] = [{"nodes": [len(gl.j["nodes"]) - 1]}]; gl.j["scene"] = 0
    for an, q, rot, body, pes in anims:
        a = {"name": an, "samplers": [], "channels": []}; t = gl.add(q.astype(np.float32), "SCALAR", True)
        def canal(i, cam, v, tipo): a["samplers"].append({"input": t, "output": gl.add(v.astype(np.float32), tipo), "interpolation": "LINEAR"}); a["channels"].append({"sampler": len(a["samplers"]) - 1, "target": {"node": i, "path": cam}})
        for i, n in enumerate(NOMES):
            if not n.startswith("PT"): canal(i, "rotation", rot[:, i], "VEC4")
        canal(IDX["Body"], "translation", body, "VEC3"); canal(IDX["Foot.L"], "translation", pes[:, 0], "VEC3"); canal(IDX["Foot.R"], "translation", pes[:, 1], "VEC3")
        gl.j["animations"].append(a)
    gl.salvar(f"{SAIDA}/{nome}.glb"); print(nome, "triangulos", total, conta, "malhas", len(malhas), "KB", len(gl.b) // 1024)

# ---------------------------------------------------------------- guarda-roupa
def tinge(c, tinta, quanto=1.0, satura=.25, claro=1.0, liso=0.0):
    """troca a cor da foto guardando a sombra e a trama dela"""
    g = c.mean(1, keepdims=True); m = np.median(g); g = g * (1 - liso) + np.clip(g, m * .8, m * 1.15) * liso; c = c * (1 - liso) + g * liso; return mistura(np.clip(g + (c - g) * satura, 0, 1), cor(tinta) * np.clip(g / max(m, .02), .25, 2.2), quanto) * claro

def roupa(t, g, camadas):
    """camadas: parte -> (foto, tipo, dicionario). Pinta cada pedaco do seu jeito na mesma textura"""
    n = len(t.x); C, H, R = np.zeros((n, 3), np.float32), np.zeros(n, np.float32), np.full(n, .8, np.float32); q = t.vert(curva(t.m)); dob = dobras(t.P, g); dc, th, lado = dobras_calca(t.P, g)
    for parte, (arq, tipo, k) in camadas.items():
        i = t.parte == parte
        if not i.any(): continue
        f = foto(arq); c = t.foto(f[..., :3])[i]; hf = t.foto(fundo(f))[i]; P, d = t.P[i], dob[i]
        s = type("s", (), {})(); s.P = P
        if tipo == "couro":
            cc, h, r = couro(P, t.N[i], t.dens[i], g, k.get("base", "2b211a"), k.get("gasto", "7a5a3c"), k.get("uso", .6), q[i], hf * .0016 + d * .35)
            c = cc * np.clip(1 + hf * .9, .35, 1.25)[:, None]
        else:
            c = tinge(c, *k["tinta"]) if "tinta" in k else c * k.get("escuro", 1.0); dd = dc[i] if tipo == "calca" else d
            c, r = pano(s, c, dd, g, k.get("sujo", .4), 0, k.get("asp", .84)); h = hf * .0013 + dd * .4 + .00016 * (nuvem(P, 420, 1, 0) - .5)
            if tipo == "calca":
                c = c * (1 - .28 * sobe(-(P[:, 1] - .22), -.02, .16))[:, None]
                if k.get("jeans"): c = mistura(c, np.minimum(c * 1.45 + .02, 1), .45 * sino(P[:, 1] - .72, .13) * sobe(np.cos(th[i]), .2, .9)); 
        C[i], H[i], R[i] = c, h, r
    # chuva: ombro e barra molhados ficam mais escuros e lisos
    m = np.clip(sobe(t.N[:, 1], .25, .8) * .8 + .5 * sobe(-(t.P[:, 1] - .3), 0, .2), 0, 1) * sobe(nuvem(t.P, 7, 3, 1), .3, .6)
    return C * (1 - .3 * m)[:, None], H, R * (1 - .35 * m), 0.0

def rosto_de(arq, tinta="ffffff", barba=.5, escuro=.9, satura=.75, cansaco=.5, sardas=0.):
    def f(t):
        i = foto(arq)[..., :3]; c = t.foto(i); g_ = c.mean(1, keepdims=True); c = np.clip(g_ + (c - g_) * satura, 0, 1) * cor(tinta) * escuro
        a, b, fino = nuvem(t.P, 26, 4, 1), nuvem(t.P, 90, 3, 2), nuvem(t.P, 700, 1, 0); c = c * (.86 + .22 * a + .10 * (b - .5) + .07 * (fino - .5))[:, None]
        m = t.foto(cv2.GaussianBlur(MASCARA, (0, 0), 3)); m = m * (.75 + .5 * (nuvem(t.P, 1100, 1, 3) - .35)); c = mistura(c, cor("1b1613") * (.8 + .5 * a[:, None]), np.clip(m, 0, 1) * barba)
        y = t.P[:, 1]; oy = g_olho(t); olheira = sino(y - oy + .016, .009) * sino(np.abs(t.P[:, 0]) - .032, .018) * sobe(t.N[:, 2], .2, .6); c = mistura(c, c * cor("8a6a70"), cansaco * olheira)
        verm = sobe(t.P[:, 2], .1, .14) * sino(y - oy + .045, .02) * sino(t.P[:, 0], .03); c = mistura(c, c * cor("ffb0a0") * 1.05, .35 * verm)
        h = t.foto(fundo(foto(arq), 14)) * .0011 + .00022 * (fino - .5) + .0002 * (b - .5) - .0010 * olheira * cansaco
        r = np.clip(.52 + .12 * (b - .5) - .10 * sino(y - oy - .05, .03) * sobe(t.N[:, 2], .3, .7) - .08 * verm + .15 * m * barba, .3, .8); return c, h, r, 0.0
    return f
def g_olho(t): return OLHOS[0]
OLHOS = [1.66]

def bota(t, g, arq, tinta, gasto):
    f = foto(arq); c = tinge(t.foto(f[..., :3]), tinta, .75, .4); hf = t.foto(fundo(f)); a, b = nuvem(t.P, 18, 4, 1), nuvem(t.P, 70, 3, 2); q = t.vert(curva(t.m)); u = np.clip(sobe(q + .1 * (b - .5), .08, .25), 0, 1) * gasto
    c = mistura(c * (.8 + .4 * a[:, None]), cor("8a7a66") * .7, u); c = mistura(c, cor("4a3f33"), .6 * sobe(-(t.P[:, 1] - .05), -.03, .03) * b); return c, hf * .0012 - .0002 * b, np.clip(.36 + .3 * u + .2 * (b - .5), .2, .9), 0.0

def vira(m): m.tri = m.tri[:, ::-1].copy(); m.uv = m.uv[:, ::-1].copy(); return m      # o olho do MakeHuman vem do avesso

def pessoa(nome, forma, pecas, camadas, sapato, pele, cabelo=None, barba=None, sobr="eyebrow001", chapeu=None, extras=None, corta=None, px=2048, braco=False):
    g = Pessoa(*forma); OLHOS[0] = float(np.mean([m.pos[:, 1].mean() for m in g.veste("low-poly", False)])); ms = []; k = 0
    for arq, quais in pecas:
        for i, m in enumerate(g.veste(arq)):
            if quais is not None and i not in quais: continue
            m.parte[:] = k if quais is None else quais[i]; ms.append(m)
        k += 1
    fino = []
    for m in ms:
        if corta and corta[0] == m.parte[0]: m, _ = cortar(m, corta[1](m.pos))
        r = refinar(m, 1); e_calca = camadas[int(m.parte[0])][1] == "calca"
        r = amassar(r, (lambda P: dobras_calca(P, g)[0]) if e_calca else (lambda P: dobras(P, g)), .8 if camadas[int(m.parte[0])][1] == "couro" else .65); fino.append(bainha(r, lambda p: np.ones(len(p), bool), .005, .02))
    R = juntar(fino)
    if extras: R = juntar([R] + extras(g, Superficie(R)))
    malhas = {"Roupa": R, "Sapato": refinar(juntar(g.veste(sapato[0])), 1), "Olho": vira(juntar(g.veste("low-poly", False))), "Sobrancelha": juntar(g.veste(sobr, False)), "Cilio": juntar(g.veste("eyelashes01", False))}
    if cabelo: malhas["Cabelo"] = juntar(g.veste(cabelo, False))
    if barba: malhas["Barba"] = juntar(g.veste(barba, False))
    if chapeu: malhas["Chapeu"] = refinar(juntar(g.veste(chapeu[0], False)), 1)
    # so sobra pele onde aparece: cabeca, pescoco e mao (ou o braco todo, na camiseta)
    P = g.p; W, E = g.j("Wrist.L"), g.j("LowerArm.L"); d = norm(W - E); Q = np.abs(P[:, :1]) * [1, 0, 0] + P * [0, 1, 1]; ve = (P[:, 1] > 1.40) & (np.abs(P[:, 0]) < .16) | ((Q - W) @ d > -.05) & (np.abs(P[:, 0]) > .2) | (braco & (np.abs(P[:, 0]) > .17) & (P[:, 1] > .75))
    g.apagar[(P[:, 1] > 1.44) & (np.abs(P[:, 0]) < .1)] = False; ct = g.corpo.tri; malhas = {"Pele": refinar(g.corpo.so(~g.apagar[ct].any(1) & ve[ct].all(1)), 1, 16000), **malhas}
    tintas = {"Roupa": (px, lambda t: roupa(t, g, camadas)), "Pele": (px, rosto_de(*pele), lambda m, q: 2.6 if m.pos[m.tri[q]].reshape(-1, 3)[:, 1].max() > 1.6 else 1.0), "Sapato": (512, lambda t: bota(t, g, sapato[0] + ".jpg", *sapato[1:]))}
    if chapeu: tintas["Chapeu"] = (512, lambda t: (lambda x: (x[0], x[1], x[2], 0.0))(couro(t.P * 1.6, t.N, t.dens, g, *chapeu[1:], quina=t.vert(curva(t.m)))))
    fechar(nome, g, malhas, tintas); return g, R

if __name__ == "__main__":
    os.makedirs(SAIDA + "/tex", exist_ok=True); so = sys.argv[3:] ; quer = lambda n: not so or n in so
    J5 = {0: 0, 1: 0, 2: 1, 3: 2}
    if quer("heroi"):
        # Guto: jaqueta de couro que continua na aba do sobretudo, camisa escura, calça social velha
        g, R = pessoa("heroi", ({"caucasian": .72, "african": .28}, .48, .35, -.05), [("male_casualsuit05", J5)],
            {0: ("male_casualsuit05.jpg", "couro", dict(base="1d1917", gasto="6e5a48", uso=.75)), 1: ("male_casualsuit05.jpg", "pano", dict(tinta=("8d8c88", 1, 0, 1, .93), sujo=.12)), 2: ("male_casualsuit05.jpg", "calca", dict(tinta=("25262a", .92, .1), sujo=.5))},
            ("shoes02", "1a1512", .7), ("skin_middleage_caucasian_male.jpg", "f0dccd", .85, .86, .68, .9), "short02", None, "eyebrow001", corta=(0, lambda P: 1.035 - P[:, 1]))
        # onde a aba do casaco prende: anel medido na barra da jaqueta
        s = Superficie(R); anel = []; cx = g.j("Hips")
        for a in np.linspace(-np.pi + .42, np.pi - .42, 25):
            d = np.array([np.sin(a), 0, -np.cos(a)]); p, n = s.raio(np.array([0, 1.05, cx[2]]) + d * .6, np.array([0, 1.05, cx[2]])); anel.append((p + d * .004).tolist() if p is not None else (np.array([0, 1.05, cx[2]]) + d * .17).tolist())
        json.dump(anel, open(f"{SAIDA}/anel_casaco.json", "w"))
        # couro da aba, aberto numa folha de 1,15 m por 0,62 m
        n = 1024; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n; P = np.stack([(xx.ravel() - .5) * 1.15, 1.05 - yy.ravel() * .62, np.full(n * n, .3, np.float32)], 1); w = nuvem(P, 5, 3, 1) - .5
        h = (crista(np.stack([P[:, 0] * 9 + w * 1.2, P[:, 1] * 1.6, P[:, 2]], 1), 1.0, 2) ** 2 - .3) * .004; barra = 1.05 - .62 + .035; l1, li = costura(None, P[:, 1] - barra, P[:, 0]); racha = P[:, 0] * 1.0; l2, lj = costura(None, racha, P[:, 1]); q = sobe(-(P[:, 1] - (1.05 - .60)), 0, .02) * .3
        c, h, r = couro(P, None, None, g, "1d1917", "6e5a48", .75, q, h * .5 + l1 + l2, np.maximum(li, lj)); c = c * (1 - .35 * sobe(-(P[:, 1] - .62), 0, .2))[:, None]
        hi = h.reshape(n, n); dx, dy = cv2.Sobel(hi, cv2.CV_32F, 1, 0, scale=1 / 8) * n / 1.15, cv2.Sobel(hi, cv2.CV_32F, 0, 1, scale=1 / 8) * n / .62; nn = np.dstack([-dx, dy, np.ones_like(dx)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
        gravar("aba_heroi.jpg", c.reshape(n, n, 3)); gravar("aba_heroi_n.jpg", nn * .5 + .5, 92); gravar("aba_heroi_r.jpg", np.dstack([np.ones((n, n), np.float32), r.reshape(n, n), np.zeros((n, n), np.float32)]))
    cadeia = lambda t: (lambda g, s: [])
    if quer("capanga1"):   # Lourival: jaqueta jeans e cavanhaque
        pessoa("capanga1", ({"caucasian": .5, "african": .5}, .2, .45, .1), [("male_casualsuit02", {0: 1, 1: 0})], {0: ("male_casualsuit02.jpg", "pano", dict(tinta=("55606c", .8, .25), sujo=.6)), 1: ("male_casualsuit02.jpg", "calca", dict(tinta=("2a2b30", .9, .15), sujo=.6, jeans=True))},
            ("shoes04", "2a2018", .6), ("skin_young_caucasian_male.jpg", "d8b296", .35, .84, .7, .3), "short04", "beard_goatee", "eyebrow006")
    if quer("capanga2"):   # Tiao: camiseta branca encardida, careca
        pessoa("capanga2", ({"african": .8, "caucasian": .2}, .28, .85, .35), [("male_casualsuit06", {0: 0, 1: 1})], {0: ("male_casualsuit06.jpg", "pano", dict(tinta=("827e75", .9, .1), sujo=.8)), 1: ("male_casualsuit06.jpg", "calca", dict(tinta=("343d48", .85, .25), sujo=.7, jeans=True))},
            ("shoes02", "1c1815", .7), ("skin_young_african_male.jpg", "ffffff", .5, 1.15, .8, .3), None, None, "eyebrow009", braco=True)
    if quer("capanga3"):   # Quirino: camisa de botao, barriga e barba
        pessoa("capanga3", ({"caucasian": .85, "asian": .15}, .6, .1, .75), [("male_casualsuit03", {0: 0, 1: 1})], {0: ("male_casualsuit03.jpg", "pano", dict(tinta=("5a544e", .95, .1, 1, .55), sujo=.4)), 1: ("male_casualsuit03.jpg", "calca", dict(tinta=("3a342c", .9, .2), sujo=.6))},
            ("shoes06", "2a2018", .7), ("skin_middleage_caucasian_male.jpg", "ecc8b2", .9, .88, .8, .7), "short01", "beard_short", "eyebrow003")
    if quer("capanga4"):   # peao: macacao e chapeu
        pessoa("capanga4", ({"caucasian": .6, "african": .4}, .75, .25, .1), [("male_worksuit01", {0: 0, 1: 1, 2: 1, 3: 1, 4: 1, 5: 1})], {0: ("male_worksuit01.jpg", "pano", dict(tinta=("6e6a62", .9, .1), sujo=.9)), 1: ("male_worksuit01.jpg", "calca", dict(tinta=("343c44", .85, .2), sujo=.9, jeans=True))},
            ("shoes01", "33271c", .9), ("skin_old_caucasian_male.jpg", "cfa88c", .8, .85, .7, .8), None, None, "eyebrow011", ("fedora01", "3a2c20", "8a6a48", .8), braco=True)
    if quer("capanga5"):   # homem do Quintela: terno claro
        pessoa("capanga5", ({"caucasian": .9, "african": .1}, .4, .3, .2), [("male_elegantsuit01", {0: 1, 1: 0})], {0: ("male_elegantsuit01.jpg", "pano", dict(escuro=1.7, sujo=.2, asp=.75)), 1: ("male_elegantsuit01.jpg", "calca", dict(escuro=1.7, sujo=.3))},
            ("shoes02", "14100e", .3), ("skin_middleage_caucasian_male.jpg", "f5e2d6", .25, .92, .75, .4), "short02", None, "eyebrow010")
    if quer("capanga6"):   # couro e topete
        pessoa("capanga6", ({"caucasian": .65, "african": .35}, .1, .55, -.1), [("male_casualsuit05", J5)], {0: ("male_casualsuit05.jpg", "couro", dict(base="3a2418", gasto="8a6040", uso=.9)), 1: ("male_casualsuit05.jpg", "pano", dict(tinta=("55524d", .95, .1, 1, .8), sujo=.3)), 2: ("male_casualsuit05.jpg", "calca", dict(tinta=("2e363f", .85, .25), sujo=.6, jeans=True))},
            ("shoes04", "1c1512", .6), ("skin_young_caucasian_male.jpg", "e2c0a6", .55, .88, .72, .5), "short03", None, "eyebrow004")
    if quer("tonho"):   # dono do bar: 63 anos, barriga, camisa clara encardida
        pessoa("tonho", ({"caucasian": .7, "african": .3}, .92, .12, .62), [("male_casualsuit03", {0: 0, 1: 1})], {0: ("male_casualsuit03.jpg", "pano", dict(tinta=("a49d8c", .95, .1, 1, .8), sujo=.55)), 1: ("male_casualsuit03.jpg", "calca", dict(tinta=("38342f", .9, .2), sujo=.5))},
            ("shoes06", "241c16", .8), ("skin_old_caucasian_male.jpg", "d9b096", .35, .9, .75, .7), "short01", None, "eyebrow011")
    if quer("professor"):   # terno que ja foi bom, barba de muito tempo
        pessoa("professor", ({"caucasian": .55, "african": .45}, .82, .15, -.35), [("male_elegantsuit01", {0: 1, 1: 0})], {0: ("male_elegantsuit01.jpg", "pano", dict(tinta=("5c5546", .85, .15), sujo=1., asp=.9)), 1: ("male_elegantsuit01.jpg", "calca", dict(tinta=("4a4438", .85, .15), sujo=1.))},
            ("shoes02", "2a221c", 1.), ("skin_old_caucasian_male.jpg", "b98e74", .9, .8, .65, 1.), "short04", "beard_short", "eyebrow003")
    # cabelo, olho e sobrancelha
    for c in ("short01", "short04", "beard_short"): i = foto(c + ".webp"); q = i[..., :3].mean(2, keepdims=True); i[..., :3] = np.clip(q / max(float(np.median(q[i[..., 3] > .5])), .05) * np.array([.30, .30, .29]), 0, .55); gravar("grisalho_" + c + ".png", cv2.resize(i, (512, 512), interpolation=cv2.INTER_AREA))
    for c in ("short01", "short02", "short03", "short04", "beard_goatee", "beard_short"): i = foto(c + ".webp"); i[..., :3] *= .5; gravar("cabelo_" + c + ".png", cv2.resize(i, (512, 512), interpolation=cv2.INTER_AREA))
    for c in ("001", "003", "004", "006", "009", "010", "011"): i = foto(f"eyebrow{c}.webp"); i[..., :3] *= .6; gravar(f"eyebrow{c}.png", cv2.resize(i, (256, 256), interpolation=cv2.INTER_AREA))
    gravar("cilio.png", cv2.resize(foto("eyelashes01.webp"), (256, 256), interpolation=cv2.INTER_AREA)); i = cv2.resize(foto("eye_brown.jpg")[..., :3], (512, 512), interpolation=cv2.INTER_AREA); q = i.mean(2, keepdims=True); gravar("olho.jpg", (q + (i - q) * .55) * .9)
