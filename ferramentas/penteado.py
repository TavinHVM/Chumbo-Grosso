"""Refaz o cabelo de um boneco ja pronto: cachos em fita enrolada de verdade (mola 3D) ou cabelo comprido em camadas. Mexe so na malha Fio e nas texturas fio_*.
Uso: python penteado.py <pasta assets/gente> <nome>...     (roda onde os arquivos privados estao; nada disso vai pro repositorio)"""
import sys, os, json, math, struct
import numpy as np, cv2
CEN, RAIO = np.array([0, .097, -.002]), np.array([.0785, .119, .106])
ESTILO = {
 "heroi": dict(tipo="cacho", cor=(.092, .068, .055), luz=1.0, n=560, alto=.050, lado=.024, nuca=.026, testa=.026, raio=(.0036, .0066), passo=(.011, .018), larg=(.0044, .0074), semente=4),
 "cido": dict(tipo="cacho", cor=(.080, .061, .050), luz=1.0, n=470, alto=.040, lado=.009, nuca=.030, testa=.002, raio=(.0034, .0058), passo=(.011, .017), larg=(.0044, .0070), semente=8),
 "quintela": dict(tipo="cacho", cor=(.120, .086, .062), luz=1.05, n=500, alto=.050, lado=.024, nuca=.022, testa=.008, raio=(.0045, .0085), passo=(.016, .026), larg=(.0050, .0084), semente=12),
 "capanga6": dict(tipo="cacho", encolhe=1, cor=(.080, .062, .052), luz=1.0, n=460, alto=.040, lado=.026, nuca=.022, testa=.006, raio=(.0034, .0056), passo=(.010, .015), larg=(.0044, .0070), semente=21),
 "capanga8": dict(tipo="curto", cor=(.135, .106, .088), luz=1.0, n=1900, comp=(.014, .024), sobe=.0036, frente=.6, limiar=.21, semente=31),
 "olimpio": dict(tipo="curto", cor=(.250, .226, .205), luz=1.0, n=1900, comp=(.015, .025), sobe=.0036, frente=-.8, limiar=.21, semente=32),
 "capanga9": dict(tipo="curto", cor=(.150, .114, .090), luz=1.0, n=2000, comp=(.013, .021), sobe=.0044, frente=.4, limiar=.155, semente=33),
 "professor": dict(tipo="curto", cor=(.300, .280, .260), luz=1.0, n=900, comp=(.015, .026), sobe=.0030, frente=-.7, cinza=1, semente=35),
 "celine": dict(tipo="liso", cor=(.070, .052, .046), luz=1.0, n=760, semente=2),
}
class Glb:
    def __init__(s, arq):
        b = open(arq, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; s.g = json.loads(b[20:20 + n]); s.b = bytearray(b[28 + n:]); s.arq = arq
    T = {5120: np.int8, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; K = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
    def le(s, i):
        a = s.g["accessors"][i]; v = s.g["bufferViews"][a["bufferView"]]; t, k = s.T[a["componentType"]], s.K[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); st = v.get("byteStride", 0); z = np.dtype(t).itemsize * k
        if st and st != z: return np.stack([np.frombuffer(s.b, t, k, o + j * st) for j in range(a["count"])])
        return np.frombuffer(s.b, t, a["count"] * k, o).reshape(-1, k).copy()
    def poe(s, a, tipo, norm=False):
        while len(s.b) % 4: s.b.append(0)
        s.g["bufferViews"].append(dict(buffer=0, byteOffset=len(s.b), byteLength=a.nbytes)); s.b.extend(a.tobytes()); ct = {np.dtype(v): k for k, v in s.T.items()}[a.dtype]; d = dict(bufferView=len(s.g["bufferViews"]) - 1, componentType=ct, count=len(a), type=tipo)
        if tipo == "VEC3" and a.dtype == np.float32: d |= dict(min=a.min(0).tolist(), max=a.max(0).tolist())
        if norm: d["normalized"] = True
        s.g["accessors"].append(d); return len(s.g["accessors"]) - 1
    def malha(s, nome): return next((n for n in s.g["nodes"] if n.get("name") == nome and "mesh" in n), None)
    def compacta(s):
        """joga fora os pedacos que ninguem usa mais"""
        usa = set(); ac = set()
        for m in s.g["meshes"]:
            for p in m["primitives"]: ac |= {*p["attributes"].values(), *([p["indices"]] if "indices" in p else [])} | {v for t in p.get("targets", []) for v in t.values()}
        for k in s.g.get("skins", []): ac.add(k["inverseBindMatrices"])
        for a in s.g.get("animations", []):
            for q in a["samplers"]: ac |= {q["input"], q["output"]}
        na, nv, nb = {}, [], bytearray(); novos = []
        for i in sorted(ac):
            a = s.g["accessors"][i]; v = s.g["bufferViews"][a["bufferView"]]; 
            while len(nb) % 4: nb.append(0)
            o = v.get("byteOffset", 0); nv.append(dict(v, byteOffset=len(nb))); nb.extend(s.b[o:o + v["byteLength"]]); na[i] = len(novos); novos.append(dict(a, bufferView=len(nv) - 1))
        for m in s.g["meshes"]:
            for p in m["primitives"]: p["attributes"] = {k: na[v] for k, v in p["attributes"].items()}; p.update(targets=[{k: na[v] for k, v in t.items()} for t in p["targets"]]) if "targets" in p else None; p.update(indices=na[p["indices"]]) if "indices" in p else None
        for k in s.g.get("skins", []): k["inverseBindMatrices"] = na[k["inverseBindMatrices"]]
        for a in s.g.get("animations", []):
            for q in a["samplers"]: q["input"], q["output"] = na[q["input"]], na[q["output"]]
        s.g["accessors"], s.g["bufferViews"], s.b = novos, nv, nb
    def salva(s):
        s.compacta()
        while len(s.b) % 4: s.b.append(0)
        s.g["buffers"] = [dict(byteLength=len(s.b))]; j = json.dumps(s.g, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); open(s.arq, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(s.b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(s.b), b"BIN\0") + s.b)
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
def cranio(p, c, f=1.): q = (p - c) / (RAIO * f); return np.linalg.norm(q, axis=-1), q

def folha_curta(cor, luz=1., px=2048, col=8, semente=3):
    r = np.random.default_rng(semente); W = px; lar = W / col; rgb = np.zeros((W, W, 3), np.float32); rgb[:] = np.array(cor) * .8; alf = np.zeros((W, W), np.float32); alt = np.zeros((W, W), np.float32); t = np.linspace(0, 1, 60)
    for c in range(col):
        x0 = (c + .5) * lar; C = []
        for i in range(70 if c < 6 else 34):
            a = r.uniform(-.40, .40); fim = r.uniform(.45, .985); C.append((r.random(), np.stack([x0 + lar * np.clip(a + r.normal(0, .10) * t ** 1.6 + a * .12 * t, -.47, .47), fim * t * W], 1), r.lognormal(0, .30)))
        for z, P, l in sorted(C, key=lambda q: q[0]):
            q = np.int32(P * 16)
            for a_, b_, e in ((0, 36, 4), (35, 50, 3), (49, 60, 2)):
                cv2.polylines(alf, [q[a_:b_]], False, 1., e, cv2.LINE_AA, 4); cv2.polylines(rgb, [q[a_:b_]], False, tuple(float(v) for v in np.array(cor) * min(l, 2.2) * (.70 + .5 * z)), e, cv2.LINE_AA, 4); cv2.polylines(alt, [q[a_:b_]], False, float(.3 + .7 * z), e, cv2.LINE_AA, 4)
    h = cv2.GaussianBlur(alt, (0, 0), 1.6); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3); nn = nrm(np.stack([-gx * 1.3, np.zeros_like(h), np.ones_like(h)], -1)); return np.dstack([np.clip(rgb * luz, 0, 1), np.clip(alf, 0, 1)]), nn * .5 + .5

def folha(tipo, cor, luz=1., px=2048, col=8, semente=3):
    """fios lado a lado, um tipo de mecha por coluna. Devolve cor+recorte e relevo"""
    r = np.random.default_rng(semente); W = px; lar = W / col; rgb = np.zeros((W, W, 3), np.float32); rgb[:] = np.array(cor) * .7; alf = np.zeros((W, W), np.float32); alt = np.zeros((W, W), np.float32); t = np.linspace(0, 1, 420)
    for c in range(col):
        x0 = (c + .5) * lar; ralo = c >= col - 2; n = int((90 if tipo == "cacho" else 150) * (1 - .22 * (c % 3) / 2) * (.16 if ralo else 1)); C = []
        for i in range(n):
            a = float(np.clip(r.normal(0, .20), -.46, .46)) if tipo == 'cacho' and not ralo else r.uniform(-.43, .43); ini = 0 if r.random() < .9 else r.uniform(0, .2); fim = r.uniform(.80, .995) if tipo == "cacho" else r.beta(3.2, 1.3) * .5 + .49; fecha = r.uniform(.78, 1.08) if not ralo else r.uniform(.9, 1.15); ph = r.uniform(0, 6.28); o = r.uniform(.004, .022) * (1 if tipo == "cacho" else .8)
            x = x0 + lar * np.clip(a * (1 - (1 - fecha) * t) + o * np.sin(2 * math.pi * r.uniform(1., 3.) * t + ph) + r.normal(0, .025) * t ** 2, -.47, .47); y = (ini + (fim - ini) * t) * W; C.append((r.random(), np.stack([x, y], 1), r.choice([2, 3, 3, 4, 5]) if not ralo else r.choice([2, 2, 3]), (r.lognormal(0, .38))))
        C.sort(key=lambda q: q[0])
        for z, P, g, l in C:
            q = np.int32(P * 16)
            for a_, b_, e in ((0, 300, 0), (298, 370, 1), (368, 420, 2)):
                e = max(1, int(g) - e); lin = [q[a_:b_]]; m = np.zeros((1,), np.uint8); cv2.polylines(alf, lin, False, 1., e, cv2.LINE_AA, 4); cv2.polylines(rgb, lin, False, tuple(float(v) for v in np.array(cor) * min(l, 2.4) * (.55 + .6 * z)), e, cv2.LINE_AA, 4); cv2.polylines(alt, lin, False, float(.25 + .75 * z), e, cv2.LINE_AA, 4)
    v = np.linspace(0, 1, W)[:, None]; rgb *= (.42 + .78 * np.clip(v * 2.6, 0, 1))[..., None] * luz; alf = np.clip(cv2.GaussianBlur(alf, (0, 0), .8) * 1.25, 0, 1); h = cv2.GaussianBlur(alt, (0, 0), 1.3); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3); nn = nrm(np.stack([-gx * 1.6, gy * .3, np.ones_like(h)], -1))
    rgb = np.where(alf[..., None] > .02, rgb, cv2.GaussianBlur(rgb, (0, 0), 6)); return np.dstack([np.clip(rgb, 0, 1), alf]), nn * .5 + .5

class Tela:
    def __init__(s): s.V, s.N, s.U, s.T, s.P, s.k = [], [], [], [], [], 0
    def fita(s, P, lado, N, w, col, cols, vira=False, v0=0., v1=1., preso=None):
        n = len(P); u0, u1 = (col + .03) / cols, (col + .97) / cols; u0, u1 = (u1, u0) if vira else (u0, u1); w = np.broadcast_to(w, (n,))[:, None]; V = np.stack([P - lado * w / 2, P + lado * w / 2], 1).reshape(-1, 3); i = np.arange(n - 1)[:, None] * 2 + s.k
        s.V.append(V); s.N.append(np.repeat(N, 2, 0)); s.U.append(np.stack([np.tile([u0, u1], n), np.repeat(np.linspace(v0 + .003, v1 - .003, n), 2)], 1)); s.T.append(np.concatenate([i + [0, 1, 3], i + [0, 3, 2]])); s.k += 2 * n
    def fecha(s): return tuple(np.concatenate(a) for a in (s.V, s.N, s.U, s.T))
def transporte(P):
    """eixos que acompanham a curva sem rodopiar"""
    T = nrm(np.gradient(P, axis=0)); a = np.array([0, 1., 0]) if abs(T[0, 1]) < .9 else np.array([1., 0, 0]); u = nrm(np.cross(T[0], a)); U = [u]
    for i in range(1, len(P)): u = nrm(u - T[i] * (u @ T[i])); U.append(u)
    U = np.array(U); return T, U, np.cross(T, U)
def reamostra(P, n): d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s = np.linspace(0, d[-1], n); return np.stack([np.interp(s, d, P[:, i]) for i in range(3)], 1), d[-1]
def raizes(T3, n, r):
    a = np.linalg.norm(np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]), axis=1); i = r.choice(len(T3), n * 12, p=a / a.sum()); u, v = r.random((2, n * 12)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; P = T3[i, 0] + (T3[i, 1] - T3[i, 0]) * u[:, None] + (T3[i, 2] - T3[i, 0]) * v[:, None]; S = [P[0]]; dm = np.linalg.norm(P - P[0], axis=1)
    for _ in range(n - 1): j = int(np.argmax(dm)); S.append(P[j]); dm = np.minimum(dm, np.linalg.norm(P - P[j], axis=1))
    return np.array(S)

def cachos(T3, cab, c_):
    r = np.random.default_rng(c_["semente"]); c = cab + CEN; tela = Tela(); R = raizes(T3, c_["n"], r)
    def guia(p, sobe=1.):
        d = p - cab; nn = nrm((p - c) / RAIO ** 2); topo = np.clip((d[1] - .13) / .07, 0, 1); tras = np.clip(-(d[2] + .02) / .05, 0, 1); H = (c_["lado"] * (1 - topo) + c_["alto"] * topo) * (1 - tras * (1 - topo)) + c_["nuca"] * tras * (1 - topo); H *= r.uniform(.60, 1.08) * sobe
        f = d - np.array([0, .215, -.03]); f -= nn * (f @ nn); f = nrm(f); al = r.normal(size=3); al -= nn * (al @ nn); al = nrm(al); t = nrm(f * .9 + al * .55); C = r.uniform(.8, 1.2) * (.022 + H * .85); testa = (d[2] > .066) & (d[1] > .145)
        if testa: t = np.array([d[0] * 2.6 + r.normal(0, .22), -.20, 1.]); t -= nn * (t @ nn) * .85; t = nrm(t); C *= 1.05
        s = np.linspace(0, 1, 16)[:, None]; P = p - nn * .003 + nn * H * np.sin(np.minimum(s * 2.2, 2.7)) + t * C * s ** 1.1
        if testa: P[:, 1] -= (c_["testa"] * r.uniform(.4, 1.25) * s ** 2.2)[:, 0]
        else: P[:, 1] -= (.012 * s ** 2)[:, 0] * (1 - topo)
        k, q = cranio(P, c, 1.04); return np.where(k[:, None] < 1, c + q / np.maximum(k, .2)[:, None] * RAIO * 1.04, P), nn
    # camada de baixo: mechas curtas e fechadas que tapam o couro cabeludo
    for p in raizes(T3, int(c_["n"] * .55), r):
        dd = p - cab
        if dd[2] > .040 or dd[1] < .055: continue            # na beirada do rosto e da nuca so mecha enrolada
        P, nn = guia(p, .42); P, L = reamostra(P, 7); T, U, W = transporte(P); rad = nrm(P - c); l = nrm(np.cross(T, rad)); tela.fita(P, l, nrm(rad + r.normal(0, .1, 3)), .021 * r.uniform(.8, 1.2), r.integers(6), 8, r.random() < .5, 0, .85)
    fora = nrm(np.array([0, 1., 0]))
    def mola(P0, rc, passo, larg, col, fino=False):
        _, L = reamostra(P0, 16); volt = L / passo * 1.25; n = int(max(10, volt * 6.5)); P, _ = reamostra(P0, n); T, U, W = transporte(P); s = np.linspace(0, 1, n); mao = 1 if r.random() < .5 else -1; de, fr, ab = r.uniform(.3, 1.1), r.uniform(3, 7), r.uniform(.7, 1.35); fi = r.uniform(0, 6.28) + mao * 2 * math.pi * volt * s ** ab + de * np.sin(s * fr + de * 9); ra = rc * np.clip(s * 4.5 + .12, 0, 1) * (1 - .30 * s ** 2) * (1 + .28 * np.sin(s * fr * 1.7 + de * 5)); e = U * np.cos(fi)[:, None] + W * np.sin(fi)[:, None]
        Q = P + e * ra[:, None]; k, q = cranio(Q, c, 1.015); Q = np.where(k[:, None] < 1, c + q / np.maximum(k, .2)[:, None] * RAIO * 1.015, Q); Tq = nrm(np.gradient(Q, axis=0)); l = nrm(np.cross(e, Tq)); w = larg * np.interp(s, [0, .12, .7, 1], [.55, 1, .95, .45]); N = nrm(e * .62 + nrm(Q - c) * .75); tela.fita(Q, l, N, w, col, 8, r.random() < .5)
    R = R[~((R[:, 1] - cab[1] < .040) & (R[:, 2] - cab[2] > -.045))]
    for p in R: P, nn = guia(p); sol = r.random() < .22; mola(P, r.uniform(*c_["raio"]) * (.8 if sol else 1), r.uniform(*c_["passo"]) * (1.9 if sol else 1), r.uniform(*c_["larg"]), r.integers(6))
    # frizz: poucos fios soltos por fora do volume
    for p in R[r.permutation(len(R))[:int(c_["n"] * .42)]]: P, nn = guia(p, 1.16); mola(P, r.uniform(*c_["raio"]) * r.uniform(1.1, 1.8), r.uniform(*c_["passo"]) * 1.25, .010, r.integers(6, 8), True)
    return tela.fecha()

def curto(T3, cab, c_):
    """cabelo aparado: tufos curtos deitados no sentido do redemoinho, com a ponta levantada"""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(c_["semente"]); tela = Tela(); cn = T3.mean(1); nt = nrm(np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0])); nt *= np.where(((cn - cab - CEN) * nt).sum(1) < 0, -1, 1)[:, None]; K = cKDTree(cn); red = cab + np.array([.012, .205, -.050])
    for p in raizes(T3, c_["n"], r):
        _, i = K.query(p, k=min(6, len(cn))); nn = nrm(nt[i].mean(0)); d = p - cab; topo = np.clip((d[1] - .14) / .05, 0, 1); f = nrm(p - red); f = f * (1 - topo * .5) + np.array([0, -.8 * (1 - topo), c_["frente"] * topo - .45 * (1 - topo)]); f -= nn * (f @ nn); f = nrm(f + r.normal(0, .20, 3)); f = nrm(f - nn * (f @ nn)); C = r.uniform(*c_["comp"]) * (.62 + .38 * topo); s = np.linspace(0, 1, 5)[:, None]
        P = p - nn * .0012 + f * C * s + nn * c_["sobe"] * r.uniform(.55, 1.25) * (.35 + .65 * topo) * s ** .8; l = nrm(np.cross(f, nn)); gi = r.normal(0, .35); l = l * math.cos(gi) + nn * math.sin(gi); tela.fita(P, np.repeat(l[None], 5, 0), np.repeat(nrm(nn + r.normal(0, .12, 3))[None], 5, 0), r.uniform(.0075, .0125) * np.array([1, 1, 1, .95, .85]), r.integers(8) if r.random() < .5 else r.integers(6), 8, r.random() < .5, r.uniform(0, .18), 1.)
    return tela.fecha()

def comprido(T3, cab, c_, corpo):
    from scipy.spatial import cKDTree
    r = np.random.default_rng(c_["semente"]); c = cab + CEN; tela = Tela(); K = cKDTree(corpo[0]); risca = .008; R = raizes(T3[(T3[:, :, 1].min(1) > cab[1] + .055)], c_["n"], r)
    for i, p in enumerate(R):
        d = p - cab; cam = i / len(R); nn = nrm((p - c) / RAIO ** 2); lad = np.sign(d[0] - risca) or 1; C = r.uniform(.33, .47) * (1 - .18 * (r.random() < .35)) - max(0, .16 - d[1]) * .8; N = 18; ds = C / (N - 1); fr_ = np.clip((d[2] + .045) / .075, .04, 1); v = np.array([lad * (.75 + .4 * abs(d[0]) / .07) * fr_ + r.normal(0, .10), -.05 - .5 * (1 - fr_), -.30 - 1.6 * max(0, d[2]) - .5 * (1 - fr_)]); v -= nn * (v @ nn); v = nrm(v); P = [p - nn * .002]; folga = r.uniform(1.025, 1.085); ph, am = r.uniform(0, 6.3), r.uniform(.002, .007)
        for j in range(1, N):
            v = nrm(v * .66 + np.array([0, -1., 0]) * .36); q = P[-1] + v * ds; a, b = cranio(q, c, folga)
            if a < 1: q = c + b / a * RAIO * folga
            dd = q - cab
            xm = .077 * np.clip((.196 - dd[1]) / .075, 0, 1) ** .8
            if dd[2] > .034 and abs(dd[0]) < xm: q[0] = cab[0] + lad * (xm + .003 * r.random())      # nao cobre o rosto
            sol = np.clip((.03 - dd[1]) / .14, 0, 1); lx = .086 + .046 * sol + .014 * (folga - 1.03) / .07; q[0] = cab[0] + np.clip(q[0] - cab[0], -lx, lx); q[2] = max(q[2], cab[2] - .124 - .035 * sol)
            dist, k = K.query(q, k=5); nv = nrm(corpo[1][k].mean(0)); fo = float((q - corpo[0][k].mean(0)) @ nv); marg = .010 + .016 * (folga - 1.03) / .07
            if fo < marg and dist[0] < .07: q = q + nv * (marg - fo)
            v = q - P[-1]; v[1] = min(v[1], -.35 * ds) if j > 5 else v[1]; v = nrm(v); P.append(q)
        P = np.array(P); s = np.linspace(0, 1, N); P[:, 0] += am * np.sin(ph + s * 7.) * np.clip(s * 2 - .5, 0, 1); P[:, 2] += am * .8 * np.cos(ph + s * 6.) * np.clip(s * 2 - .5, 0, 1); T = nrm(np.gradient(P, axis=0)); rad = P - c; rad[:, 1] = np.where(P[:, 1] > c[1], rad[:, 1], 0); rad = nrm(rad); l = nrm(np.cross(T, rad)); gi = r.normal(0, .20); l = l * math.cos(gi) + np.cross(T, l) * math.sin(gi)
        w = r.uniform(.017, .028) * np.interp(s, [0, .2, .8, 1], [.75, 1, .95, .65]); tela.fita(P, l, nrm(rad + r.normal(0, .07, 3)), w if i % 9 else w * .8, r.integers(6) if i % 9 else r.integers(6, 8), 8, r.random() < .5)
    # franja de cortina: comprida dos lados, rala e na altura da sobrancelha no meio
    for i in range(46):
        x = (i + .5) / 46 * 2 - 1 + r.normal(0, .03); a0 = np.array([x * .040 + risca * .4, .2085 - .010 * x * x, .058 - .014 * x * x]); C = .078 + .095 * abs(x) ** 1.8 + r.uniform(-.014, .010); P = []; abre = .30 + 1.0 * abs(x)
        for s in np.linspace(0, 1, 11):
            y = a0[1] + .013 * math.sin(s * 3.1) * (1 - s) - C * s; xx = a0[0] + np.sign(x) * abre * .030 * s ** 1.3 + a0[0] * .55 * s + r.normal(0, .0006); w = (y - CEN[1]) / RAIO[1]; zz = CEN[2] + RAIO[2] * math.sqrt(max(.10, 1 - min(w * w, .85) - (xx / RAIO[0]) ** 2 * .70)) * 1.03 + .012 + .004 * r.random(); P.append(cab + [xx, y, zz])
        P = np.array(P); T = nrm(np.gradient(P, axis=0)); rad = nrm(P - c); l = nrm(np.cross(T, rad)); tela.fita(P, l, rad, .0125 * r.uniform(.7, 1.25) * np.interp(np.linspace(0, 1, 11), [0, .3, 1], [.8, 1, .7]), r.integers(6) if r.random() < .6 else r.integers(6, 8), 8, r.random() < .5)
    return tela.fecha()

def faz(pasta, nome):
    c_ = ESTILO[nome]; g = Glb(f"{pasta}/{nome}.glb"); sk = g.g["skins"][0]; ibm = g.le(sk["inverseBindMatrices"]).reshape(-1, 4, 4); J = {g.g["nodes"][j]["name"]: np.linalg.inv(ibm[i].T.astype(float))[:3, 3] for i, j in enumerate(sk["joints"])}; ix = {g.g["nodes"][j]["name"]: i for i, j in enumerate(sk["joints"])}; cab = J["Head"]
    pr = lambda n: g.g["meshes"][g.malha(n)["mesh"]]["primitives"][0]; p = pr("Cabeca"); at = p["attributes"]; V, U, T = g.le(at["POSITION"]).astype(float), g.le(at["TEXCOORD_0"]).astype(float), g.le(p["indices"]).reshape(-1, 3).astype(int); im = cv2.cvtColor(cv2.imread(f"{pasta}/tex/cabeca_{nome}.jpg"), cv2.COLOR_BGR2RGB).astype(np.float32) / 255; px = len(im)
    uv = np.clip((U * px).astype(int), 0, px - 1); L = cv2.GaussianBlur(im, (0, 0), px / 300)[uv[:, 1], uv[:, 0]].mean(1); d = V - cab; k, _ = cranio(V, cab + CEN)
    if c_.get("encolhe"):
        # o cabelo do modelo e um capacete: murcha ate a cabeca e vira so o fundo escuro
        e = (L < .17) & ((d[:, 1] > .112) | ((d[:, 2] < -.022) & (d[:, 1] > .0))) & (d[:, 1] > -.01) & ~((d[:, 2] > .055) & (d[:, 1] < .14)); q = (V - cab - CEN) / RAIO; m_ = e & (k > 1); V[m_] = cab + CEN + q[m_] / k[m_][:, None] * RAIO; Nh = g.le(at["NORMAL"]).astype(float); Nh[m_] = nrm(q[m_] / RAIO); at["POSITION"], at["NORMAL"] = g.poe(V.astype(np.float32), "VEC3"), g.poe(Nh.astype(np.float32), "VEC3"); d = V - cab; k, _ = cranio(V, cab + CEN)
        z = np.zeros((px, px), np.uint8); [cv2.fillPoly(z, [np.int32(U[t] * px)], 255) for t in T[e[T].all(1)]]; z = cv2.GaussianBlur(cv2.dilate(z, np.ones((5, 5), np.uint8)), (0, 0), px / 170).astype(np.float32)[..., None] / 255; im = im * (1 - z) + np.array(c_["cor"], np.float32) * .42 * z; cv2.imwrite(f"{pasta}/tex/cabeca_{nome}.jpg", cv2.cvtColor((im * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95]); L = cv2.GaussianBlur(im, (0, 0), px / 300)[uv[:, 1], uv[:, 0]].mean(1)
    topo = (L < .10) & (d[:, 1] > .02) & (k > .86) & ~((d[:, 2] > .05) & (d[:, 1] < .135)); print(nome, "cabeca em", cab.round(3), "couro cabeludo", topo.sum(), "de", len(V), "y", d[topo, 1].min().round(3), d[topo, 1].max().round(3))
    if c_["tipo"] == "curto":
        cor = cv2.GaussianBlur(im, (0, 0), px / 200)[uv[:, 1], uv[:, 0]]; sat = 1 - cor.min(1) / np.maximum(cor.max(1), 1e-3); rosto_ = (d[:, 2] > .045) & (d[:, 1] < .150); orelha = (np.abs(d[:, 0]) > .070) & (d[:, 1] < .085); topo = ((sat < .34) & (cor.mean(1) > .16) if c_.get("cinza") else cor.mean(1) < c_["limiar"]) & (d[:, 1] > .030) & (k > .80) & ~rosto_ & ~orelha; print("curto", topo.sum())
    T3 = V[T[topo[T].sum(1) >= 2]]
    if c_["tipo"] == "cacho": M = cachos(T3, cab, c_)
    elif c_["tipo"] == "curto": M = curto(T3, cab, c_)
    else:
        q = pr("Corpo"); Vc, Nc = g.le(q["attributes"]["POSITION"]).astype(float), g.le(q["attributes"]["NORMAL"]).astype(float); pes = (d[:, 1] < -.02) & (k > .3); Nh = g.le(at["NORMAL"]).astype(float); M = comprido(T3, cab, c_, (np.vstack([Vc, V[pes]]), np.vstack([Nc, Nh[pes]])))
        # o resto do cabelo velho, atras do pescoco, vira sombra de cabelo
        velho = (d[:, 2] < -.035) & (d[:, 1] < .10); m = np.zeros((px, px), np.uint8); [cv2.fillPoly(m, [np.int32(U[t] * px)], 255) for t in T[velho[T].all(1)]]; m = cv2.GaussianBlur(m, (0, 0), px / 260).astype(np.float32)[..., None] / 255; pe = im.mean(2, keepdims=True) < .42; im = im * (1 - m * pe) + np.array(c_["cor"], np.float32) * .45 * m * pe; cv2.imwrite(f"{pasta}/tex/cabeca_{nome}.jpg", cv2.cvtColor((im * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
    V2, N2, U2, T2 = M; W = np.zeros((len(V2), 4), np.float32); y = V2[:, 1] - cab[1]; h = np.clip((-y - .02) / .15, 0, 1); W[:, 0] = 1 - h; W[:, 1] = h * (1 - h); W[:, 2] = h * h; W /= W.sum(1, keepdims=True); jo = np.zeros((len(V2), 4), np.uint8 if len(ix) < 255 else np.uint16); jo[:] = [ix["Head"], ix["Neck"], ix["Chest"], 0]
    f = pr("Fio") if g.malha("Fio") else None
    if f is None: g.g["meshes"].append(dict(name="Fio", primitives=[dict(attributes={}, indices=0, material=pr("Cabeca").get("material", 0))])); b_ = dict(g.malha("Cabeca"), name="Fio", mesh=len(g.g["meshes"]) - 1); g.g["nodes"].append(b_); pai = next((x for x in g.g["nodes"] if g.g["nodes"].index(g.malha("Cabeca")) in x.get("children", [])), None); (pai["children"] if pai else g.g["scenes"][0]["nodes"]).append(len(g.g["nodes"]) - 1); f = pr("Fio")
    f["attributes"] = dict(POSITION=g.poe(V2.astype(np.float32), "VEC3"), NORMAL=g.poe(nrm(N2).astype(np.float32), "VEC3"), TEXCOORD_0=g.poe(U2.astype(np.float32), "VEC2"), JOINTS_0=g.poe(jo, "VEC4"), WEIGHTS_0=g.poe(W, "VEC4")); f["indices"] = g.poe(T2.astype(np.uint32).ravel()[:, None], "SCALAR"); f.pop("targets", None); g.salva()
    a, nn = folha_curta(c_["cor"], c_["luz"], 1024, 8, c_["semente"]) if c_["tipo"] == "curto" else folha("cacho" if c_["tipo"] == "cacho" else "liso", c_["cor"], c_["luz"], 2048, 8, c_["semente"]); cv2.imwrite(f"{pasta}/tex/fio_{nome}.png", cv2.cvtColor((a * 255).astype(np.uint8), cv2.COLOR_RGBA2BGRA)); cv2.imwrite(f"{pasta}/tex/fio_{nome}_n.jpg", cv2.cvtColor((nn * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); print(nome, "triangulos de cabelo", len(T2))
if __name__ == "__main__":
    for n in sys.argv[2:]: faz(sys.argv[1], n)
