"""Escolhe onde vai cada marca (ferramentas/marcas.py) em cada fase. Olha a malha de verdade: parede plana, do material certo, sem janela, porta nem canto no meio.
Uso: python espalha_marcas.py <pasta com pontos_<fase>.json> [fase...]     grava assets/cenario/<fase>_marcas.json"""
import sys, os, json, math, collections
import numpy as np, trimesh
from penteado import Glb
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cenario"); TAM = json.load(open(f"{A}/marcas/marcas.json"))
GRUPO = collections.defaultdict(list); [GRUPO[d["g"]].append(n) for n, d in TAM.items()]
MALHA = {"boteco": "bar"}
MASSA = ("desc_", "ocre", "creme", "parede", "papel", "teto"); DURO = ("tijolo", "concreto"); LISO = ("azulejo", "pastilha", "painel", "granilite"); LATA = ("lata_", "zinco", "vagao_", "aco_velho", "chapa")
def tipo(m):
    if m.startswith("papelao"): return ""
    return "massa" if m.startswith(MASSA) else "duro" if m.startswith(DURO) else "liso" if m.startswith(LISO) else "lata" if m.startswith(LATA) else ""
# grupo: (onde pega, folga de relevo, regra de altura)
REGRA = {"tag": (("massa", "duro", "lata"), .035, "mao"), "frase": (("massa", "duro", "lata"), .035, "olho"), "bomb": (("massa", "duro", "lata"), .04, "mao"), "rolo": (("massa", "duro"), .04, "alto"), "apagado": (("massa", "duro"), .03, "mao"), "reboco": (("massa",), .02, "qualquer"), "trinca": (("massa", "duro"), .02, "qualquer"), "agua": (("massa", "duro", "liso"), .04, "topo"), "ferrugem": (("duro", "massa", "lata"), .04, "qualquer"), "umidade": (("massa", "duro", "liso"), .04, "chao"), "mofo": (("massa", "liso", "duro"), .04, "topo"), "cartaz": (("massa", "duro", "lata"), .03, "olho"), "molde": (("massa", "duro", "lata"), .03, "olho"), "oleo": ((), .05, "piso"), "folhas": ((), .05, "piso")}
FORA = {"tag": 34, "frase": 13, "bomb": 7, "rolo": 5, "apagado": 9, "reboco": 20, "trinca": 14, "agua": 26, "ferrugem": 6, "umidade": 26, "cartaz": 9, "molde": 5, "oleo": 12, "folhas": 18}
DENTRO = {"tag": 0, "frase": 1, "reboco": 10, "trinca": 14, "agua": 14, "ferrugem": 5, "umidade": 18, "mofo": 22, "oleo": 2}
JEITO = {"boteco": (1.0, .35, {}), "estacao": (1., 1., {"tag": 12, "frase": 6, "bomb": 2, "molde": 1}), "hotel": (.7, 1.5, {}), "frigorifico": (.7, 1.0, {"reboco": 3, "oleo": 6}), "praca": (1.8, .8, {"tag": 12, "frase": 3}), "secretaria": (.8, .9, {}), "galeria": (1., 1.6, {"tag": 16, "frase": 6, "bomb": 4, "apagado": 2, "molde": 1})}

def cena(f):
    g = Glb(f"{A}/{MALHA.get(f, f)}.glb"); V, T, M, nomes = [], [], [], [m["name"] for m in g.g["materials"]]; k = 0
    for n in g.g["nodes"]:
        if "mesh" not in n: continue
        for p in g.g["meshes"][n["mesh"]]["primitives"]:
            m = p["material"]
            if nomes[m].startswith(("tela_predio", "vidro", "folhagem", "pixo_", "carimbo")): continue
            v = g.le(p["attributes"]["POSITION"]).astype(np.float64); t = g.le(p["indices"]).reshape(-1, 3).astype(np.int64); V.append(v); T.append(t + k); M.append(np.full(len(t), m)); k += len(v)
    me = trimesh.Trimesh(np.vstack(V), np.vstack(T), process=False); return me, np.concatenate(M), nomes, trimesh.ray.ray_pyembree.RayMeshIntersector(me)

class Olho:
    def __init__(s, f): s.me, s.mat, s.nomes, s.ray = cena(f); s.nf = s.me.face_normals
    def tiro(s, o, d, alc=60.):
        """primeira batida de cada raio: distancia (inf se nada) e face"""
        o = np.atleast_2d(o).astype(float); d = np.atleast_2d(d).astype(float); d = d / np.linalg.norm(d, axis=1, keepdims=True); D = np.full(len(o), np.inf); F = np.full(len(o), -1); P, R, T = s.ray.intersects_location(o, d, multiple_hits=False) if False else (None, None, None); tri, ri, loc = s.ray.intersects_id(o, d, multiple_hits=False, return_locations=True)
        if len(ri): D[ri] = np.linalg.norm(loc - o[ri], axis=1); F[ri] = tri
        D[D > alc] = np.inf; return D, F

def faz(f, pts):
    ol = Olho(f); r = np.random.default_rng(sum(map(ord, f))); sai = []; postos = []; pts = np.array(pts, float); up = np.array([0, 1., 0]); ceu, _ = ol.tiro(pts + up * .5, np.repeat(up[None], len(pts), 0)); fora = ceu > 30; kf, kd, mais = JEITO[f]
    def livre(p, n, w, h, g):
        for q, m, W, H, G in postos:
            if n @ m < .9 or abs((q - p) @ n) > .3: continue
            d = q - p; du = abs(d @ np.cross(up, n)) if abs(n[1]) < .5 else abs(d[0]); dv = abs(d[1]) if abs(n[1]) < .5 else abs(d[2]); perto = du < (w + W) * .5 * .92 and dv < (h + H) * .5 * .92
            if not perto: continue
            tinta = ("tag", "frase", "bomb", "rolo", "molde", "cartaz"); suj = ("agua", "umidade", "mofo", "trinca", "ferrugem")
            if (g in suj) != (G in suj) and "reboco" not in (g, G): continue            # sujeira passa por cima da tinta
            if g in ("tag", "frase") and G in ("apagado", "bomb", "cartaz") and r.random() < .75: continue
            return False
        return True
    def tenta(g, dentro, alvo=None):
        onde, folga, alt = REGRA[g]; nome = GRUPO[g][r.integers(len(GRUPO[g]))]; d = TAM[nome]; esc = r.uniform(.8, 1.15) * (1 if g not in ("tag",) else r.uniform(.6, 1.1)); w, h = d["l"] * esc, d["a"] * esc
        op = np.where(fora != dentro)[0]
        if not len(op): return False
        p = pts[op[r.integers(len(op))]]
        if alt == "piso":
            c = p + [r.normal(0, .8), 0, r.normal(0, .8)]; G = np.array([[a * w * .42, 1.2, b * w * .42] for a in (-1, 0, 1) for b in (-1, 0, 1)]) + c; D, F = ol.tiro(G, np.repeat(-up[None], 9, 0)); y = np.where(np.isfinite(D), G[:, 1] - D, p[1])
            if np.abs(y - p[1]).max() > .02 or not livre(c, up, w, w, g): return False
            postos.append((c, up, w, w, g)); sai.append([nome, *np.round([c[0], p[1], c[2]], 3).tolist(), 0, 1, 0, round(float(r.uniform(0, 360)), 1), round(float(esc), 3), round(float(r.uniform(.75, 1)), 2)]); return True
        an = r.uniform(0, 2 * math.pi); dr = np.array([math.cos(an), 0, math.sin(an)]); hh = {"mao": r.uniform(1.0, 1.75), "olho": r.uniform(1.2, 1.85), "alto": r.uniform(2.4, 3.6), "qualquer": r.uniform(.5, 2.9), "chao": .3, "topo": 1.6}[alt]; o = p + up * hh; D, F = ol.tiro(o, dr)
        if not np.isfinite(D[0]) or D[0] > (16 if not dentro else 9) or D[0] < .25: return False
        n = ol.nf[F[0]].copy(); n = -n if n @ dr > 0 else n
        if abs(n[1]) > .04 or tipo(ol.nomes[ol.mat[F[0]]]) not in onde: return False
        n[1] = 0; n /= np.linalg.norm(n); q = o + dr * D[0]; u = np.cross(up, n)
        if D[0] > 3:       # do outro lado da rua o piso pode ser outro (calcada)
            e, _ = ol.tiro(q + n * .35 + up * .3, -up); 
        if alt == "chao": q = q.copy(); q[1] = p[1] + h / 2 - .01
        elif alt == "topo":
            # sobe ate achar o fim da parede (ou o forro)
            ys = np.arange(q[1], q[1] + 7, .12); O = np.stack([np.full(len(ys), q[0]), ys, np.full(len(ys), q[2])], 1) + n * .10; D2, F2 = ol.tiro(O, np.repeat(-n[None], len(ys), 0)); ok = np.abs(D2 - .10) < folga; k = int(np.argmax(~ok)) if (~ok).any() else len(ok)
            if k < 6 or ys[k - 1] - p[1] < 2.0: return False
            q = q.copy(); q[1] = ys[k - 1] + .05 - h / 2
            if g == "mofo" and h > (ys[k - 1] - p[1]) * .7: return False
        elif q[1] - h * .5 < p[1] + .12: q = q.copy(); q[1] = p[1] + h * .5 + r.uniform(.12, .3)
        # grade: todo pedaco da marca tem que cair na mesma parede
        nu, nv = max(5, int(w / .16) | 1), max(5, int(h / .16) | 1); a, b = np.meshgrid(np.linspace(-.5, .5, nu) * .97, np.linspace(-.5, .5, nv) * .97); 
        if alt == "topo": b = b * .92 - .04
        G = q + a.reshape(-1, 1) * w * u + b.reshape(-1, 1) * h * up + n * .30; D3, F3 = ol.tiro(G, np.repeat(-n[None], len(G), 0)); cheio = np.isfinite(D3) & (np.abs(D3 - .30) < folga); mt = np.array([tipo(ol.nomes[ol.mat[i]]) in onde if i >= 0 else False for i in F3]); cheio &= mt
        exige = {"umidade": .93, "agua": .93, "mofo": .93, "trinca": .95, "ferrugem": .95}.get(g, .995)
        if cheio.mean() < exige: return False
        if not dentro and ol.tiro(q + n * .5, up)[0][0] < 30 and g not in ("tag", "frase", "umidade", "trinca", "cartaz", "molde"): return False
        if not livre(q, n, w, h, g): return False
        postos.append((q, n, w, h, g)); gi = {"tag": r.normal(0, 3), "frase": r.normal(0, 3), "bomb": r.normal(0, 3), "cartaz": r.normal(0, .8), "apagado": r.normal(0, 1)}.get(g, 0.); fo = {"tag": r.uniform(.45, 1), "frase": r.uniform(.6, 1), "agua": r.uniform(.5, 1), "umidade": r.uniform(.55, 1), "mofo": r.uniform(.6, 1), "bomb": r.uniform(.7, 1), "rolo": r.uniform(.6, .95), "molde": r.uniform(.6, .95)}.get(g, 1.)
        sai.append([nome, *np.round(q, 3).tolist(), *np.round(n, 4).tolist(), round(float(gi), 1), round(float(esc), 3), round(float(fo), 2)]); return True
    conta = collections.Counter()
    ORD = ["apagado", "reboco", "cartaz", "rolo", "bomb", "molde", "tag", "frase", "trinca", "agua", "umidade", "mofo", "ferrugem", "oleo", "folhas"]
    for dentro, fator, base in ((False, kf, FORA), (True, kd, DENTRO)):
        frac = (fora != dentro).mean(); b = dict(base)
        if dentro: b.update(mais)
        for g in ORD:
            quer = int(round(b.get(g, 0) * fator * min(1., frac * 3))); t = 0
            while quer > 0 and t < 900 * max(1, quer) ** .8 and conta[(g, dentro)] < quer: t += 1; conta[(g, dentro)] += tenta(g, dentro)
    sai.sort(key=lambda s: ORD.index(TAM[s[0]]["g"])); open(f"{A}/{f}_marcas.json", "w").write("[\n" + ",\n".join(json.dumps(s) for s in sai) + "\n]\n"); print(f, len(sai), "| fora", {g: c for (g, d), c in conta.items() if not d}, "| dentro", {g: c for (g, d), c in conta.items() if d})
for f in sys.argv[2:] or JEITO: faz(f, json.load(open(f"{sys.argv[1]}/pontos_{f}.json")))
