# ---------------------------------------------------------------- luz assada em textura (mapa de luz), no chao e em sondas no ar
# Face com mais de 35 cm ganha um pedaco do mapa; o miudo continua com a luz no vertice (UV2 = -1).
import os as _os
import cv2, pyoidn
from mathutils import kdtree
TEXEL, LADO, MAPA_H = (.10 if RAPIDO else .035), 4096, 0
CHAO_AREA, SONDA_AREA = None, None

import subprocess
import tempfile, platform
TMP = "/tmp" if platform.system() != "Windows" else tempfile.gettempdir().replace("\\", "/")
def _compila(nome, prog, libs):
    fonte = f"{AQUI}/{nome}.cpp"
    if platform.system() == "Windows":      # llvm-mingw e embree soltos em build/ (baixados do GitHub de cada um)
        B = os.path.abspath(f"{AQUI}/../build"); import glob, shutil; cc = glob.glob(f"{B}/mingw/*/bin/clang++.exe")[0]; l = [f"{B}/embree/lib/embree4.lib" if x == "-lembree4" else x for x in libs if x != "-lpthread"]
        if not _os.path.exists(prog) or _os.path.getmtime(prog) < _os.path.getmtime(fonte): subprocess.check_call([cc, "-O3", "-march=native", "-ffast-math", "-std=c++17", "-static", f"-I{B}/embree/include", fonte, *l, "-o", prog])
        for d in glob.glob(f"{B}/embree/bin/*.dll"):
            if not _os.path.exists(f"{TMP}/{_os.path.basename(d)}"): shutil.copy(d, TMP)
        return
    if not _os.path.exists(prog) or _os.path.getmtime(prog) < _os.path.getmtime(fonte): subprocess.check_call(["g++", "-O3", "-march=native", "-ffast-math", "-std=c++17", fonte, *libs, "-o", prog])
def mapear(lista):
    """junta faces coplanares vizinhas em retalhos, da um retangulo do mapa pra cada um"""
    global MAPA_H, TEXEL
    kd = kdtree.KDTree(max(len(OLHOS), 1)); [kd.insert((p[0], -p[2], p[1]), i) for i, p in enumerate(OLHOS or [(0, 1, 0)])]; kd.balance()
    ret = []   # (w, h, objeto, [ (loop, u, v) ])
    for o in lista:
        if o.name.split("|")[1] == "folhagem" or o.name.startswith("fixo_v"): continue   # folha, lataria e pano levam a luz no vertice: superficie curva em retalho fica manchada
        me = o.data; P = me.polygons; nf = len(P); pai = list(range(nf))
        def raiz(a):
            while pai[a] != a: pai[a] = pai[pai[a]]; a = pai[a]
            return a
        N = np.empty(nf * 3, np.float32); P.foreach_get("normal", N); N = N.reshape(-1, 3); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        arestas = {}
        for i, p in enumerate(P):
            for e in p.edge_keys: arestas.setdefault(e, []).append(i)
        curva = set()
        for l in arestas.values():
            for b in l[1:]:
                q_ = N[l[0]] @ N[b]
                if q_ > .99995: pai[raiz(b)] = raiz(l[0])
                elif q_ > .93: curva |= {l[0], b}
        grupos = {}
        for i in range(nf): grupos.setdefault(raiz(i), []).append(i)
        for g in grupos.values():
            loops = [k for i in g for k in P[i].loop_indices]; vs = [me.loops[k].vertex_index for k in loops]; Q = co[vs]; tam = Q.max(0) - Q.min(0)
            if math.sqrt(float(tam @ tam)) < (.95 if any(i in curva for i in g) else .35): continue      # pedaco pequeno de peca arredondada: vertice
            n = N[g[0]]; maior = max(g, key=lambda i: P[i].area); pv = co[list(P[maior].vertices)]; d = np.roll(pv, -1, 0) - pv; u = d[int(np.argmax((d * d).sum(1)))]; u = u - n * (u @ n); lu = np.linalg.norm(u)
            if lu < 1e-6: continue
            u = u / lu; v = np.cross(n, u); a, b = Q @ u, Q @ v; w, h = float(a.max() - a.min()), float(b.max() - b.min()); c = Q.mean(0)
            dist = max(0., kd.find((float(c[0]), float(c[1]), float(c[2])))[2] - .5 * math.hypot(w, h)); f = min(5., max(1., (dist - 3.) / 5.))
            ret.append((w / f, h / f, o, loops, a - a.min(), b - b.min(), max(w, 1e-5), max(h, 1e-5)))
    while True:
        tam = [(max(1, round(r[0] / TEXEL)) + (1 if r[0] > TEXEL else 0), max(1, round(r[1] / TEXEL)) + (1 if r[1] > TEXEL else 0)) for r in ret]; vira = [(h > w and h < LADO - 4) for w, h in tam]; dim = [(h, w) if q else (w, h) for (w, h), q in zip(tam, vira)]
        ordem = sorted(range(len(ret)), key=lambda i: (-dim[i][1], -dim[i][0])); x = y = 1; faixa = 0; pos = {}
        for i in ordem:
            w, h = min(dim[i][0], LADO - 4), dim[i][1]
            if x + w + 2 > LADO: x = 1; y += faixa + 2; faixa = 0
            pos[i] = (x, y); x += w + 2; faixa = max(faixa, h)
        alt = y + faixa + 2
        if alt <= LADO: break
        TEXEL *= 1.07
    MAPA_H = int(math.ceil(alt / 256) * 256); print("mapa de luz: %d retalhos, texel %.3f m, %dx%d" % (len(ret), TEXEL, LADO, MAPA_H), round(time.time() - t0), "s", flush=True)
    uvs = {o.name: np.full((len(o.data.loops), 2), -1., np.float32) for o in lista}
    for i, r in enumerate(ret):
        x, y = pos[i]; (w, h) = tam[i]; w = min(w, LADO - 4); f = .3
        a, b = f + r[4] / r[6] * (w - 2 * f), f + r[5] / r[7] * (h - 2 * f)
        if vira[i]: a, b = b, a
        uvs[r[2].name][r[3]] = np.stack([(x + a) / LADO, (y + b) / MAPA_H], 1)
    for o in lista: o.data.uv_layers.new(name="Luz").data.foreach_set("uv", uvs[o.name].ravel())

def radiosidade(o, chaos, raios):
    """manda a cena pro luz.cpp e devolve a luz dos vertices; os mapas, o chao e as sondas ja saem gravados"""
    global CHAO_AREA, SONDA_AREA
    prog = TMP + "/luz_assador" + (".exe" if platform.system() == "Windows" else ""); _compila("luz", prog, ["-lembree4", "-lpthread"])
    me = o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles); g_ = lambda onde, q, n, tipo=np.float32: (lambda a: (onde.foreach_get(q, a), a)[1])(np.empty(n, tipo))
    lt = g_(me.loop_triangles, "loops", nt * 3, np.int32); vt = g_(me.loop_triangles, "vertices", nt * 3, np.int32).reshape(-1, 3); mt = g_(me.loop_triangles, "material_index", nt, np.int32); P = g_(me.vertices, "co", len(me.vertices) * 3).reshape(-1, 3); N = g_(me.vertices, "normal", len(me.vertices) * 3).reshape(-1, 3); uv = g_(me.uv_layers["Luz"].data, "uv", len(me.loops) * 2).reshape(-1, 2)[lt].reshape(-1, 6)
    nomes_ = [m_.name for m_ in me.materials]; alb = [np.minimum(np.array(cores(n)[:3]), .8) * (0. if n in LUZ else 1.) for n in nomes_]; alb = [np.full(3, -1.) if n == "carimbo" or n.startswith("pixo_") else a_ + 10. if n == "folhagem" else a_ for n, a_ in zip(nomes_, alb)]; precisa = np.zeros(len(P), np.int8); precisa[vt[uv[:, 0] < -.5].ravel()] = 1; nv0 = len(P)
    # o que acende: junta os triangulos de cada palmo num ponto de luz com tamanho
    lam = []
    for i, n in enumerate(nomes_):
        if n not in LUZ: continue
        q = np.nonzero(mt == i)[0]; A, B, C = (P[vt[q, k]] for k in range(3)); ar = .5 * np.linalg.norm(np.cross(B - A, C - A), axis=1); c = (A + B + C) / 3; cel = {}
        for j, k in enumerate(map(tuple, np.floor(c / .3).astype(int))): cel.setdefault(k, []).append(j)
        for js in cel.values():
            a_ = ar[js].sum()
            if a_ < 1e-5: continue
            p = (c[js] * ar[js, None]).sum(0) / a_; r = float(np.sqrt(((c[js] - p) ** 2).sum(1)).max()); lam.append([*p, *(np.array(linear(LUZ[n][0])) * LUZ[n][2] * a_ / (4 * pi) * .9), 0, 0, 0, max(.03, min(r, .22)), 0, -2, 0])
    luzes_ = len(lam)
    for d in LAMP:
        dir_, ci, co = np.zeros(3), 0, -2
        if "alvo" in d: dir_ = np.array(bl(d["alvo"])) - np.array(bl(d["p"])); dir_ /= np.linalg.norm(dir_); an = math.radians(min(d["angulo"] * 2, 178)) / 2; co = math.cos(an); ci = 1 - (1 - co) * .55
        lam.append([*bl(d["p"]), *(np.array(linear(d["cor"])) * d.get("w", d["forca"] * 20) / (4 * pi * pi) * (1. if d["viva"] else .9)), *dir_, .09, ci, co, 1. if d["viva"] else 0.])
    # vidro nao faz sombra
    fica = ~np.isin(mt, [i for i, n in enumerate(nomes_) if n in ("vidro", "vidro_carro")]); vt, mt, uv = vt[fica], mt[fica], uv[fica]
    # chao de verdade (o que o jogo desenha com reflexo)
    for q in chaos:
        m_ = q.data; b = len(P); v_ = np.array([v.co[:] for v in m_.vertices], np.float32); P = np.vstack([P, v_]); N = np.vstack([N, np.tile([0, 0, 1.], (len(v_), 1))]); alb.append(np.array(m_.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:3])); m_.calc_loop_triangles(); t_ = np.array([t.vertices[:] for t in m_.loop_triangles]) + b; vt = np.vstack([vt, t_]); mt = np.concatenate([mt, np.full(len(t_), len(alb) - 1)]); uv = np.vstack([uv, np.full((len(t_), 6), -2.)])
    precisa = np.concatenate([precisa, np.zeros(len(P) - nv0, np.int8)])
    x0, x1, z0, z1 = AREA_CHAO; CHAO_AREA = [float(v) for v in (x0, z0, x1 - x0, z1 - z0)]; e = .10 if RAPIDO else .04; cw, ch = (min(4096, max(16, int(math.ceil(v / e / 4) * 4))) for v in CHAO_AREA[2:])
    # sondas no ar
    E = np.array(OLHOS or [(0, 1, 0)], float); lo, hi = E.min(0) - (1.0, .3, 1.0), E.max(0) + (1.0, 1.2, 1.0); passo = np.array([.8, .7, .8])
    while np.prod(np.ceil((hi - lo) / passo) + 1) > 120000: passo = passo * (1.1, 1.03, 1.1)
    n = (np.ceil((hi - lo) / passo) + 1).astype(int); SONDA_AREA = dict(origem=[float(v) for v in lo], passo=[float(v) for v in passo], n=[int(v) for v in n]); G = np.stack(np.meshgrid(*[lo[i] + passo[i] * np.arange(n[i]) for i in range(3)], indexing="ij"), -1).reshape(-1, 3); G = np.stack([G[:, 0], -G[:, 2], G[:, 1]], 1)
    eixos = np.array([(1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0), (0, 1, 0)], np.float32); QP = np.repeat(G, 6, 0); QN = np.tile(eixos, (len(G), 1))
    f32 = lambda a: np.ascontiguousarray(a, np.float32).tobytes(); i32 = lambda a: np.ascontiguousarray(a, np.int32).tobytes(); ent, sai = f"{TMP}/luz_{FASE}.ent", f"{TMP}/luz_{FASE}.sai"
    with open(ent, "wb") as f:
        f.write(i32([len(P), len(vt), len(alb), len(lam), LADO, MAPA_H, cw, ch, len(QP)])); f.write(f32(CHAO_AREA)); f.write(f32(np.array(linear("56657e")) * .12 * .9 if "CEU" not in globals() else CEU))
        f.write(f32(P)); f.write(f32(N)); f.write(precisa.tobytes()); f.write(i32(vt)); f.write(i32(mt)); f.write(f32(uv)); f.write(f32(np.array(alb))); f.write(f32(np.array(lam))); f.write(f32(QP)); f.write(f32(QN))
    print("acesos", luzes_, "lampadas", len(LAMP), "sondas", list(n), round(time.time() - t0), "s", flush=True); subprocess.check_call([prog, ent, sai, str(raios)])
    R = np.fromfile(sai, np.float32).reshape(-1, 8); _os.remove(ent); _os.remove(sai); nm_ = LADO * MAPA_H; nc = cw * ch; nv_ = len(P)
    np.save(TMP + "/R.npy", R[:nm_].reshape(MAPA_H, LADO, 8)) if _os.environ.get("GUARDA") else None
    M = R[:nm_].reshape(MAPA_H, LADO, 8); C = R[nm_:nm_ + nc].reshape(ch, cw, 8); Vv = R[nm_ + nc:nm_ + nc + nv0]; S = R[nm_ + nc + nv_:].reshape(-1, 6, 8)
    grava_mapas(M, C, S); return {"luz": Vv[:, :3].copy(), "ao": np.repeat(Vv[:, 6:7], 3, 1)}

def limpa(a, hdr=True):
    """tira o chuvisco com o filtro de mapa de luz do OIDN, em faixas pra caber na memoria"""
    h, w = a.shape[:2]; out = np.empty_like(a); passo, sobra = 1024, 64
    dev = pyoidn.Device(pyoidn.OIDN_DEVICE_TYPE_CPU); dev.commit()
    for y in range(0, h, passo):
        y0, y1 = max(0, y - sobra), min(h, y + passo + sobra); f = np.ascontiguousarray(a[y0:y1]); r = np.zeros_like(f)
        fl = pyoidn.Filter(dev, pyoidn.OIDN_FILTER_TYPE_RT_LIGHTMAP if hdr else pyoidn.OIDN_FILTER_TYPE_RT)
        fl.set_image(pyoidn.OIDN_IMAGE_COLOR, f, pyoidn.OIDN_FORMAT_FLOAT3, w, y1 - y0); fl.set_image(pyoidn.OIDN_IMAGE_OUTPUT, r, pyoidn.OIDN_FORMAT_FLOAT3, w, y1 - y0); fl.commit(); fl.execute(); er = dev.get_error()
        if er: raise RuntimeError(f"OIDN: {er}")
        out[y:min(h, y + passo)] = r[y - y0:y - y0 + passo]
    return np.maximum(out, 0)

def preenche(a, bom, voltas=3):
    """texel que caiu dentro de parede pega a cor do vizinho"""
    a = a.copy(); bom = bom.astype(np.float32)
    for _ in range(voltas):
        s_ = cv2.blur(a * (bom[..., None] if a.ndim == 3 else bom), (3, 3)); w_ = cv2.blur(bom, (3, 3)); falta = (bom < .5) & (w_ > 1e-3); a[falta] = s_[falta] / (w_[falta][:, None] if a.ndim == 3 else w_[falta]); bom = np.maximum(bom, (w_ > 1e-3).astype(np.float32))
    return a

def grava_mapas(M, C, S):
    pasta = f"{SAI}/luz"; _os.makedirs(pasta, exist_ok=True)
    def bloco(tipo, n, a):
        h, w = a.shape[0] // 4 * 4, a.shape[1] // 4 * 4; np.ascontiguousarray(a[:h, :w], np.float32).tofile(TMP + "/bloco.f32"); _bl = TMP + "/blocos" + (".exe" if platform.system() == "Windows" else ""); _compila("blocos", _bl, ["-lpthread"]); subprocess.check_call([_bl, tipo, str(w), str(h), TMP + "/bloco.f32", f"{pasta}/{n}.bin"]); _os.remove(TMP + "/bloco.f32")
    def exr(n, a): bloco("hdr", n, a)
    def png(n, d, a): bloco("rgba", n, np.dstack([d * .5 + .5, a]))
    jogo = lambda D: np.stack([D[..., 0], D[..., 2], -D[..., 1]], -1)   # Z pra cima vira Y pra cima
    def trata(R, voltas):
        ok = R[..., 7] > .5; L = limpa(preenche(R[..., :3], ok, voltas)); D = cv2.GaussianBlur(preenche(R[..., 3:6], ok, voltas), (0, 0), .8); A = limpa(np.repeat(preenche(R[..., 6], ok, voltas)[..., None], 3, 2), False)[..., 0]; return L, jogo(D), A
    meio = lambda a: cv2.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA)
    L, D, A = trata(M, 3); exr(FASE, L[::-1]); png(FASE + "_dir", meio(D)[::-1], meio(A)[::-1]); print("mapa: media %.3f p99 %.3f" % (L[M[..., 7] > .5].mean(), np.percentile(L[M[..., 7] > .5], 99)), round(time.time() - t0), "s", flush=True)
    L, D, A = trata(C, 8); exr(FASE + "_chao", L); png(FASE + "_chao_dir", D, A); print("chao: media %.3f" % L.mean())
    n = SONDA_AREA["n"]; ruim = (S[..., 7].mean(1) < .6).reshape(n); T3 = S[..., :3].reshape(*n, 6, 3).copy(); peso = (~ruim).astype(np.float32)
    for _ in range(4):   # sonda dentro de parede copia as vizinhas
        s_ = np.zeros_like(T3); w_ = np.zeros_like(peso)
        for e in range(3):
            for d in (1, -1):
                k0 = [slice(None)] * 3; k1 = [slice(None)] * 3; k0[e] = slice(1, None) if d > 0 else slice(None, -1); k1[e] = slice(None, -1) if d > 0 else slice(1, None); s_[tuple(k0)] += T3[tuple(k1)] * peso[tuple(k1)][..., None, None]; w_[tuple(k0)] += peso[tuple(k1)]
        f = (peso < .5) & (w_ > 0); T3[f] = s_[f] / w_[f][..., None, None]; peso[f] = 1.
    T = np.zeros((n[2], n[1], n[0] * 6, 4), np.float16); T[..., 3] = 1   # x = as 6 faces lado a lado
    for d in range(6): T[:, :, d * n[0]:(d + 1) * n[0], :3] = T3[:, :, :, d].transpose(2, 1, 0, 3)
    open(f"{pasta}/{FASE}_sonda.bin", "wb").write(T.tobytes()); print("mapas gravados", round(time.time() - t0), "s; sondas em parede %.0f%%" % (100 * ruim.mean()), flush=True)

