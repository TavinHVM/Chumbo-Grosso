"""Movimentos captados da Carnegie Mellon (mocap.cs.cmu.edu, uso livre) no esqueleto do jogo: passo de lado cruzando a perna, levantar do chao, pulo.
E a cambalhota de lado, montada a partir da de frente.
Uso: python3.13 gerar_captura.py <vrm-avatar-maker> <Suit.glb> <pasta do Rocketbox> <pasta data do cmu-mocap> <pasta com UAL1_Standard.glb>   -> assets/gente/captura.glb"""
import sys, os, json, struct, numpy as np
CMU, PASTA_UAL = sys.argv[4], sys.argv[5]; sys.argv = sys.argv[:4]
import gerar_gestos as gg
from gerar_gestos import *
QPS = 30
def le(arq):
    L = open(arq).read().split("\n"); nomes, pai, off, can, pilha, i = [], [], [], [], [], 0
    while "MOTION" not in L[i]:
        t = L[i].split()
        if t and t[0] in ("ROOT", "JOINT", "End"): nomes.append(t[1] if t[0] != "End" else nomes[pilha[-1]] + "_fim"); pai.append(pilha[-1] if pilha else -1); pilha.append(len(nomes) - 1); can.append([]); off.append(None)
        elif t and t[0] == "OFFSET": off[pilha[-1]] = np.array(list(map(float, t[1:4])))
        elif t and t[0] == "CHANNELS": can[pilha[-1]] = t[2:]
        elif t and t[0] == "}": pilha.pop()
        i += 1
    nf = int(L[i + 1].split()[1]); dt = float(L[i + 2].split()[2]); return nomes, pai, off, can, dt, np.array([list(map(float, l.split())) for l in L[i + 3:i + 3 + nf]])
def gira(e, g):
    a = np.radians(g); c, s = np.cos(a), np.sin(a); z, o = np.zeros_like(a), np.ones_like(a)
    return np.array({"X": [[o, z, z], [z, c, -s], [z, s, c]], "Y": [[c, z, s], [z, o, z], [-s, z, c]], "Z": [[c, -s, z], [s, c, z], [z, z, o]]}[e]).transpose(2, 0, 1)
BV = {"Hips": "Pelvis", "LowerBack": "Spine", "Spine": "Spine1", "Spine1": "Spine2", "Neck": "Neck", "Head": "Head"}
for s, l in (("Left", "L"), ("Right", "R")): BV |= {f"{s}Shoulder": f"{l} Clavicle", f"{s}Arm": f"{l} UpperArm", f"{s}ForeArm": f"{l} Forearm", f"{s}Hand": f"{l} Hand", f"{s}UpLeg": f"{l} Thigh", f"{s}Leg": f"{l} Calf", f"{s}Foot": f"{l} Foot"}
FILHO = {"LowerBack": "Spine", "Spine": "Spine1", "Spine1": "Head", "Neck": "Head"}
for s in ("Left", "Right"): FILHO |= {f"{s}Shoulder": f"{s}Arm", f"{s}Arm": f"{s}ForeArm", f"{s}ForeArm": f"{s}Hand", f"{s}UpLeg": f"{s}Leg", f"{s}Leg": f"{s}Foot"}
def arco(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
Y = lambda a: np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
def filme(clipe, de, ate, o):
    """rotacoes globais por osso e a bacia, em QPS quadros, ja na altura do boneco do jogo"""
    nomes, pai, off, can, dt, D = le(f"{CMU}/{clipe.split('_')[0].zfill(3)}/{clipe}.bvh"); R, P, D0 = {}, {}, {}; k = 0
    for i, nm in enumerate(nomes):
        r = np.tile(np.eye(3), (len(D), 1, 1)); p = np.tile(off[i], (len(D), 1)).astype(float)
        for c in can[i]:
            if c.endswith("position"):
                if pai[i] < 0: p[:, "XYZ".index(c[0])] = D[:, k]
            else: r = r @ gira(c[0], D[:, k])
            k += 1
        q = nomes[pai[i]] if pai[i] >= 0 else None; R[nm] = r if q is None else R[q] @ r; P[nm] = p if q is None else P[q] + (R[q] @ p[:, :, None])[:, :, 0]; D0[nm] = off[i] if q is None else D0[q] + off[i]
    R0 = {}
    for b, k in BV.items():
        f = FILHO.get(b); R0[k] = arco(D0[f] - D0[b], o[IDX[MP[BV[f]]]] - o[IDX[MP[k]]]) if f else np.eye(3)
    # escala pela perna; altura pelo tornozelo de quando ele esta de pe (o primeiro quadro e a pose em T, noutra altura)
    d = lambda a, b: np.linalg.norm(o[IDX[a]] - o[IDX[b]]); e = lambda a, b: np.linalg.norm(D0[a] - D0[b]); esc = (d("UpperLeg.L", "LowerLeg.L") + d("LowerLeg.L", "Foot.L")) / (e("LeftUpLeg", "LeftLeg") + e("LeftLeg", "LeftFoot")); n = max(2, round((ate - de) * QPS) + 1); fs = np.clip(np.round((de + np.arange(n) / QPS) / dt).astype(int), 0, len(D) - 1)
    torn = np.minimum(P["LeftFoot"][:, 1], P["RightFoot"][:, 1]); torn = torn[-max(8, len(torn) // 7):]      # todo clipe termina com ele de pe
    chao = np.median(torn) - o[IDX["Foot.L"]][1] / esc
    rot = [{k: R[b][f] for b, k in BV.items()} for f in fs]; quadril = o[IDX["Hips"]][1] - o[IDX["UpperLeg.L"]][1] - (D0["Hips"][1] - D0["LeftUpLeg"][1]) * esc; pel = np.array([(P["Hips"][f] - [0, chao, 0]) * esc + [0, quadril, 0] for f in fs]); return R0, rot, pel, {"Pelvis": np.array([0, o[IDX["Hips"]][1], 0])}
def vira(rot, pel, ang):
    """gira a cena inteira (um angulo, ou um por quadro)"""
    ang = np.broadcast_to(ang, len(rot)); return [{k: Y(a) @ m for k, m in f.items()} for f, a in zip(rot, ang)], np.array([Y(a) @ p for p, a in zip(pel, ang)])
def rumo(m): z = m[:, 2]; return np.arctan2(z[0], z[2])          # pra onde o osso olha, no chao
def espelha(R0, rot, pel):
    S = np.diag([-1., 1, 1]); t = lambda k: ("R" + k[1:] if k.startswith("L ") else "L" + k[1:] if k.startswith("R ") else k); return {t(k): S @ m @ S for k, m in R0.items()}, [{t(k): S @ m @ S for k, m in f.items()} for f in rot], pel * [-1, 1, 1]
def orto(m): u, _, v = np.linalg.svd(m); return u @ v
def fecha(rot, pel, mistura):
    """o fim emenda no comeco: os ultimos quadros vao virando os que vem antes do primeiro"""
    n = len(rot) - mistura; out = [dict(f) for f in rot[mistura:]]; pe = pel[mistura:].copy()
    for i in range(mistura):
        w = (i + 1) / (mistura + 1); j = n - mistura + i; w = w * w * (3 - 2 * w)
        out[j] = {k: orto(out[j][k] * (1 - w) + rot[i][k] * w) for k in rot[0]}; pe[j] = pe[j] * (1 - w) + pel[i] * w
    return out, pe
def amostra(R0, rot, pel, q, sai):
    """reamostra em outros tempos (q em quadros, com fracao)"""
    r2, p2 = [], []
    for x in q:
        a = int(np.clip(np.floor(x), 0, len(rot) - 1)); b = min(a + 1, len(rot) - 1); w = float(np.clip(x - a, 0, 1)); r2.append({k: orto(rot[a][k] * (1 - w) + rot[b][k] * w) for k in rot[0]}); p2.append(pel[a] * (1 - w) + pel[b] * w)
    return r2, np.array(p2)
def de_lado(o):
    """um ciclo de passo de lado (pra esquerda), no lugar, com a bacia um pouco virada pra onde vai"""
    global QPS
    velho, QPS = QPS, 60; m = 8; R0, rot, pel, J = filme("141_32", 4.70, 4.70 + .597 + m / 60, o); QPS = velho
    anda = pel[-1 - m] - pel[0]; rot, pel = vira(rot, pel, np.arctan2(1, 0) - np.arctan2(anda[0], anda[2])); med = np.mean([rumo(f["Pelvis"]) for f in rot]); print("passo de lado: anda", np.round(pel[-1 - m] - pel[0], 2), "bacia virada", round(np.degrees(med)))
    v = (pel[-1 - m] - pel[0]) / (len(pel) - 1 - m); pel = pel - np.arange(len(pel))[:, None] * v * [1, 0, 1]; pel[:, [0, 2]] -= pel[:, [0, 2]].mean(0)
    rot, pel = fecha(rot, pel, m); rot.append(rot[0]); pel = np.vstack([pel, pel[:1]]); n = 32; r, p = amostra(R0, rot, pel, np.linspace(0, len(rot) - 1, n + 1), None); return R0, r, p, J, np.linspace(0, 1, n + 1)
def levanta(clipe, de, ate, o, dura, curva=1.0):
    """do chao ate em pe, terminando de frente. dura = quanto leva no jogo"""
    R0, rot, pel, J = filme(clipe, de, ate, o); rot, pel = vira(rot, pel, -rumo(rot[-1]["Spine2"])); pel[:, [0, 2]] -= pel[-1, [0, 2]]
    b = .14; pel[:, 1] = np.where(pel[:, 1] < 2 * b, b + pel[:, 1].clip(0) ** 2 / (4 * b), pel[:, 1])      # deitado, a bacia tem a grossura do corpo
    n = round(dura * QPS); u = np.linspace(0, 1, n + 1) ** curva; r, p = amostra(R0, rot, pel, u * (len(rot) - 1), None); return R0, r, p, J, np.linspace(0, dura, n + 1)
def torce(rot, pel, quanto, de=.42, ate=.86):
    """deitado de lado a cabeca aponta pro lado em que ele se jogou; enquanto levanta, o corpo vai virando de frente"""
    u = np.linspace(0, 1, len(rot)); w = np.clip((u - de) / (ate - de), 0, 1); return vira(rot, pel, quanto * (1 - w * w * (3 - 2 * w)))
def sem_altura(rot, pel, o, R0, voo):
    """o jogo ja sobe e desce o corpo no pulo: tira do clipe o tanto que o pe saiu do chao"""
    perna = sum(np.linalg.norm(o[IDX[a]] - o[IDX[b]]) for a, b in (("UpperLeg.L", "LowerLeg.L"), ("LowerLeg.L", "Foot.L"))); ds = [o[IDX["LowerLeg.L"]] - o[IDX["UpperLeg.L"]], o[IDX["Foot.L"]] - o[IDX["LowerLeg.L"]]]; pel = pel.copy(); chao = None; H = []
    for f, F in enumerate(rot): y = pel[f, 1] + sum((F[k] @ R0[k].T @ d)[1] for k, d in zip(("L Thigh", "L Calf"), ds)); H.append(y)
    H = np.array(H); base = np.median(H[:6]); sobra = np.clip(H - base - .02, 0, None); a, b = voo; m = np.zeros(len(H)); m[a:b] = 1; pel[:, 1] -= sobra * m; return pel, H - base
def cambalhota_de_lado(o, r, lado):
    """a cambalhota de frente do Quaternius, rodada no eixo de quem olha: encolhe, passa pelo ombro e pelas costas e sai de pe pro lado"""
    b = open(f"{SAIDA}/capanga5.glb", "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; T = {}
    def ac(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]; return np.frombuffer(B, np.float32, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    an_ = next(a for a in j["animations"] if a["name"] == "Roll")
    for c in an_["channels"]: sm = an_["samplers"][c["sampler"]]; T[(j["nodes"][c["target"]["node"]]["name"], c["target"]["path"])] = (ac(sm["input"])[:, 0], ac(sm["output"]))
    dur = max(t[-1] for t, _ in T.values()); N = round(dur * QPS) + 1; q = np.linspace(0, dur, N); nj = len(JN); G = np.zeros((N, nj, 3, 3)); lp = np.zeros((N, nj, 3)); no = {k["name"]: k for k in j["nodes"] if "name" in k}
    def pega(nm, cam, t, d):
        if (nm, cam) not in T: return np.array(d, float)
        tt, v = T[(nm, cam)]; k = int(np.clip(np.searchsorted(tt, t) - 1, 0, len(tt) - 1)); k2 = min(k + 1, len(tt) - 1); w = 0. if k2 == k else float(np.clip((t - tt[k]) / (tt[k2] - tt[k]), 0, 1)); a_, b_ = v[k].astype(float), v[k2].astype(float)
        if cam == "rotation" and a_ @ b_ < 0: b_ = -b_
        x = a_ * (1 - w) + b_ * w; return x / np.linalg.norm(x) if cam == "rotation" else x
    def mat(q_): x, y, z, w = q_; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    for f, t in enumerate(q):
        for i in ORD:
            nm = NOMES[i]; m = mat(pega(nm, "rotation", t, no[nm].get("rotation", (0, 0, 0, 1)))); G[f, i] = m if PAI[i] < 0 else G[f, PAI[i]] @ m; lp[f, i] = pega(nm, "translation", t, no[nm].get("translation", (0, 0, 0)))
    ih, ib, ir = IDX["Hips"], IDX["Body"], IDX["Root"]; H0 = r[ih]; giro = []
    for f in range(N): m = G[f, ih] @ H0.T; giro.append(np.arctan2(m[2, 1] - 0, m[1, 1]))      # pra onde foi o "pra cima" da bacia, no plano de quem olha de lado
    giro = np.unwrap(giro); giro -= giro[0]; tot = giro[-1]; print("giro da cambalhota", np.round(np.degrees(giro[::6])))
    X = lambda a: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Z = lambda a: np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); loc = np.zeros_like(o); L = np.zeros((N, nj, 4)); body = np.zeros((N, 3)); pes = np.zeros((N, 2, 3)); raio = {"Head": .13, "Neck": .09, "Chest": .13, "Hips": .13, "Abdomen": .12, "Torso": .13}
    for i in ORD: p = PAI[i]; loc[i] = o[i] if p < 0 else r[p].T @ (o[i] - o[p])
    # encolhido o tempo todo do giro: de lado, perna esticada vira catavento
    liso = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1)); u = np.linspace(0, 1, N); enc = int(round(.60 / dur * (N - 1))); w = liso(u / .20) * (1 - liso((u - .74) / .22)); ang = 2 * np.pi * (.55 * np.clip((u - .10) / .74, 0, 1) + .45 * liso((u - .10) / .74))
    bola = [X(-giro[enc]) @ G[enc, i] for i in range(nj)]
    for f in range(N):
        g2 = np.array([G[f, i] if i == ir else Z(-lado * ang[f]) @ orto(X(-giro[f]) @ G[f, i] * (1 - w[f]) + bola[i] * w[f]) for i in range(nj)]); P = np.zeros((nj, 3)); pf = {}
        for i in ORD:
            p = PAI[i]; m = g2[i] if p < 0 else g2[p].T @ g2[i]; L[f, i] = matq(m); P[i] = loc[i] if p < 0 else np.zeros(3) if i == ib else P[p] + g2[p] @ loc[i]
        for k, l in enumerate("LR"): c, e = IDX[f"LowerLeg.{l}"], IDX[f"Foot.{l}"]; pf[k] = P[c] + g2[c] @ (r[c].T @ (o[e] - o[c]))
        fundo = min([P[i][1] - raio.get(NOMES[i], .06) for i in range(nj) if i not in (ir,) and not NOMES[i].startswith(("PT", "Foot")) and NOMES[i] in no] + [pf[k][1] - .075 for k in pf]); sobe = np.array([0, -fundo, 0]) - P[ib] * [1, 0, 1]
        body[f] = g2[ir].T @ (P[ib] + sobe - loc[ir]); pes[f] = [g2[ir].T @ (pf[k] + sobe - loc[ir]) for k in (0, 1)]
    for f in range(1, N): s_ = (L[f] * L[f - 1]).sum(1) < 0; L[f, s_] *= -1
    return q, L, body, pes
if __name__ == "__main__":
    ms, nova, J_, _ = descanso("Adults/Male_Adult_12"); o, r = juntas_reais(nova); an = []
    def poe(nome, R0, rot, pel, J, q, anda=False): an.append((nome, q, *leva(o, r, J, R0, q, rot, pel, anda))); print(nome, round(q[-1], 2), "s", len(q), "quadros", flush=True)
    R0, rot, pel, J, q = de_lado(o); poe("lado_e", R0, rot, pel, J, q); poe("lado_d", *espelha(R0, rot, pel), J, q)
    anda = {}
    def sobe(nome, R0, rot, pel, J, q): k = np.linspace(0, len(pel) - 1, 17).round().astype(int); anda[nome] = [[round(float(v), 4) for v in pel[i, [0, 2]] - pel[0, [0, 2]]] for i in k]; poe(nome, R0, rot, pel, J, q, True)
    sobe("levanta_frente", *levanta("139_16", 1.30, 3.75, o, 1.75)); sobe("levanta_costas", *levanta("140_08", 1.75, 5.35, o, 1.9))
    R0, rot, pel, J, q = levanta("140_03", 1.60, 6.10, o, 1.9); rot, pel = torce(rot, pel, np.pi / 2); sobe("levanta_dir", R0, rot, pel, J, q); sobe("levanta_esq", *espelha(R0, rot, pel), J, q)
    json.dump(anda, open(f"{SAIDA}/captura.json", "w"))
    R0, rot, pel, J = filme("16_03", .85, 2.75, o); rot, pel = vira(rot, pel, -rumo(rot[0]["Spine2"])); pel[:, [0, 2]] -= pel[0, [0, 2]]; pel, alto = sem_altura(rot, pel, o, R0, (round(.55 * QPS), round(1.32 * QPS))); print("pe fora do chao", np.round(alto, 2)); poe("pulo", R0, rot, pel, J, np.arange(len(rot)) / QPS)
    # chute de frente: recolhe o joelho, estica, recolhe de novo e so entao pisa
    R0, rot, pel, J = filme("144_05", 2.42, 3.80, o); rot, pel = vira(rot, pel, -rumo(rot[0]["Spine2"])); pel[:, [0, 2]] -= pel[0, [0, 2]]; poe("chute", R0, rot, pel, J, np.arange(len(rot)) / QPS)
    for n_, l_ in (("rola_dir", 1), ("rola_esq", -1)): an.append((n_, *cambalhota_de_lado(o, r, -l_)))
    loc = np.zeros_like(o)
    for i in ORD: p = PAI[i]; loc[i] = o[i] if p < 0 else r[p].T @ (o[i] - o[p])
    g.animar = lambda *_: (loc, an); m = ms["Cabeca"]; m = Malha(m.pos[m.tri[0]], np.array([[0, 1, 2]]), m.uv[:1], m.peso[m.tri[0]], 0); m.nor = np.tile([0, 0, 1.], (3, 1)); g.exporta("captura", {"Nada": m}, o, r); print(os.path.getsize(f"{SAIDA}/captura.glb") // 1024, "KB")
