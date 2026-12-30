"""Faz a cabeca de uma pessoa do comeco ao fim. A ficha da pessoa (fotos, pontos lidos na foto, cabelo) e um .py que mora FORA do repositorio.
Uso: python faz.py <ficha.py> [refaz]      grava em <saida>/<modelo>.glb e <saida>/tex, mais a folha de conferencia"""
import sys, os, pickle, hashlib, shutil
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import numpy as np, cv2
from ajuste import *; from pele import *; from acaba import *; from pelos import *
import armacao
from penteado import Glb
GENTE = os.path.join(os.path.dirname(os.path.dirname(AQUI)), "assets", "gente")
def abre_foto(f):
    im = cv2.imread(f["arq"])
    if f.get("gira90"): im = np.rot90(im, f["gira90"]).copy()
    if f.get("gira"):      # deixa a cabeca em pe: o leitor de pontos trabalha melhor
        h, w = im.shape[:2]; R = cv2.getRotationMatrix2D((w / 2, h / 2), f["gira"], 1.); c, s = abs(R[0, 0]), abs(R[0, 1]); W, H = int(h * s + w * c), int(h * c + w * s); R[0, 2] += (W - w) / 2; R[1, 2] += (H - h) / 2; im = cv2.warpAffine(im, R, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT); f["_R"] = R
    if f.get("aumenta"): im = cv2.resize(im, None, fx=f["aumenta"], fy=f["aumenta"], interpolation=cv2.INTER_CUBIC)
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
def le_marcos(im, f):
    from marcos import marcos
    if f.get("corta"): x, y, w, h = f["corta"]; r = marcos(im[y:y + h, x:x + w].copy()); r = None if r is None else (r[0] + [x, y, 0], r[1])
    else: r = marcos(im)
    return r
class Pessoa:
    def __init__(s, ficha, refaz=False):
        g = {}; exec(compile(open(ficha).read(), ficha, "exec"), g); s.c = c = g["P"]; s.nome = c["modelo"]; s.sai = c["saida"]; os.makedirs(s.sai + "/tex", exist_ok=True); s.M = M = Molde(c["sexo"]); M.V0 = M.V0 + sum((v * M.B[M.nomes.index(n)] for n, v in c.get("base", {}).items()), 0.); s.ims = [abre_foto(f) for f in c["fotos"]]; ch = hashlib.md5(repr((c["fotos"], c.get("ajuste"), c["sexo"], c.get("base"))).encode()).hexdigest()[:10]; cache = LAB + f"aj_{s.nome}_{ch}.pkl"
        if os.path.exists(cache) and not refaz: L, st = pickle.load(open(cache, "rb"))
        else: L, st = [], None
        if not L:
            for f, im in zip(c["fotos"], s.ims):
                r = le_marcos(im, f)
                if r is None:
                    assert "marcos" in f, "sem rosto em " + f["arq"]; r = (np.zeros((478, 3)), {})
                L.append(r)
        fs = []
        for f, im, (l, e) in zip(c["fotos"], s.ims, L):
            l = l.copy()
            for i, xy in f.get("acerta", {}).items(): l[i, :2] = xy
            fs.append(Foto(f["nome"], l, im.shape[1], im.shape[0], f["foco"], f.get("sf", .12), f.get("peso", 1.), f.get("contorno", ()), f.get("pontos", ()), f.get("sem", ()), f.get("exp", 1.), f.get("oval", .35)))
        s.A = Ajuste(M, fs, **c.get("ajuste", {}))
        if st: s.A.volta(st)
        else: s.A.resolve(c.get("voltas", 14), True); pickle.dump((L, s.A.guarda()), open(cache, "wb"))
        s.A.relato()
    def corpo(s):
        g = Glb(s.c.get("corpo_de") or f"{GENTE}/{s.nome}.glb"); p = g.g["meshes"][g.malha("Cabeca")["mesh"]]["primitives"][0]; a = p["attributes"]; sk = g.g["skins"][0]; ibm = g.le(sk["inverseBindMatrices"]).reshape(-1, 4, 4); s.J = {g.g["nodes"][j]["name"]: np.linalg.inv(ibm[i].T.astype(float))[:3, 3] for i, j in enumerate(sk["joints"])}; s.ix = {g.g["nodes"][j]["name"]: i for i, j in enumerate(sk["joints"])}; W = g.le(a["WEIGHTS_0"]); W = W.astype(float) / {np.dtype(np.uint8): 255, np.dtype(np.uint16): 65535}.get(W.dtype, 1); s.velha = dict(V=g.le(a["POSITION"]).astype(float), T=g.le(p["indices"]).reshape(-1, 3).astype(int), J=g.le(a["JOINTS_0"]), W=W, mat=p.get("material", 0)); return g
    def cabeca(s, px=2048):
        c, M, A = s.c, s.M, s.A; s.g = s.corpo(); pt = pintor(M, px, A.L3); fecho = lambda ids: cv2.convexHull(np.float32(pt.U[ids]))[:, 0]; limpa = np.ones((px, px), np.float32)
        for q in "de": limpa *= 1 - pt(fecho(OLHO[q]), .004, 1.5); limpa *= 1 - pt(fecho(SOBR[q]), .004, 1.25)
        limpa *= 1 - pt(fecho(BOCA_F + [2, 164, 18, 200, 199, 175, 152, 83, 313]), .006, 1.25); F_ = []
        for i, (f, im) in enumerate(zip(c["fotos"], s.ims)):
            if f.get("pinta", 1.): F_.append(dict(f, im=im.astype(np.float32) / 255, i=i, peso=f.get("pinta", 1.)))
        C, w, t, b, res = fontes(M, A, F_, px, dict(pele_limpa=limpa)); C, w = C.astype(np.float32), w.astype(np.float32); del res; ref = (s.velha["V"], s.velha["T"]); s.H = H = Cabeca(M, A, c["cabeca"], ref, c.get("olhos", (0, 1.683, .093))); s.col, s.nn, s.orm = H.pinta(C, w, px); (s.V, s.T, s.U, s.N), s.org = H.malha_final(); s.n_pele = H.n_pele; s.pecas = {}; r = np.random.default_rng(3); k = c["pelo"]; fo = Folha(k["cor"], ponta=k.get("ponta"), branco=k.get("branco", 0.)); fo.curtos(k.get("cor_barba"))
        if k["tipo"] == "cacho": fo.cachos(*k.get("mola", ((.050, .085), (.085, .14))))
        fo.lisos(k.get("ondula", .012), k["tipo"] != "cacho"); s.fio, s.fn = fo.pronta(); d = linha_cabelo(H.rel(H.V), c["cabeca"]["linha"]); dentro = ((d > .002) & M.fora_boca & ~M.orelha & ~(M.perto_orelha & (H.rel(H.V)[:, 1] < .022))).astype(float); s.sobre_pele = []; pl = {"cacho": cacheado, "liso": globals().get("comprido"), "curto": globals().get("aparado")}[k["tipo"]](H.V, H.N, M.T, H.olhos, dentro, dict(k, H=H, s=s)); n0 = pl.k
        # escuro da foto = onde tem pelo
        Y = np.log(np.maximum(cv2.GaussianBlur((H.pos_foto @ LU).astype(np.float32), (0, 0), 2.2), 1e-3) / (H.c0 @ LU)); esc = np.clip((-Y - .42) / .6, 0, 1) * np.clip(w * 1.5, 0, 1); s.esc = esc; u = pt.U
        for q in k.get("pelinhos", []): reg = pt(fecho(q["regiao"]) if not q.get("pontos") else np.array(q["pontos"]), .003, q.get("infla", 1.)) * (1 - pt(np.array(BOCA_F), .0015)); on = reg * np.clip(esc + q.get("minimo", 0), 0, 1); pelinhos(pl, H, r, on, q["n"], q["comp"], q["larg"], {"barba": BARBA[0], "sobr": SOBRANCELHA[0], "curto": CURTO[0]}[q["quadro"]], q["dir"], deita=q.get("deita", .30), abre=q.get("abre", .25))
        ci = k.get("cilio", (.0055, .003)); cilios(pl, H, *ci); s.fV, s.fT, s.fU, s.fN = pl.fecha(); s.n_cabelo = n0
        if "oculos" in c:
            q = dict(c["oculos"]); O = np.array(H.olhos); ce = O + np.array(q.pop("em")); ore = {}
            for sg, nm in ((1, "oe"), (-1, "od")): v = H.V[M.nome[nm + "_topo"]]; tr = H.V[M.nome[nm + "_tras"]]; ore[sg] = np.array([v[0] - sg * .007, v[1] - .001, v[2] - .004])
            s.arm, s.len = armacao.monta(ce, ore, **q)
        s.formas(); [setattr(s.H, q, None) for q in ('P', 'Nt', 'Rm', 'pos_foto', 'cab', 'ao', 'poro', 't', 'b', 'tem', 'cav')]; print("triangulos: cabeca", len(s.T), "fio", len(s.fT), "armacao", len(s.arm[1]) if "oculos" in c else 0)
    def formas(s):
        """piscar, falar e o que mais a ficha pedir, em metros no espaco do jogo"""
        M, A, H = s.M, s.A, s.H; R = H.f(np.eye(3)) - H.f(np.zeros((1, 3))); D = lambda d: d @ R; un = {n: M.E[i] for i, n in enumerate(M.enomes)}; L = A.L3; Pi = np.zeros_like(M.V0)
        for lado, (c_, b_), k in (("right", (159, 145), "r"), ("left", (386, 374), "l")):
            d = un[f"eye-{lado}-closure"].copy(); lad = -1 if lado == "right" else 1; cg, r = H.gl[k]; q = L(H.Vm + Pi); vao = q[c_, 1] - q[b_, 1] - .0006; dl = L(d); a = vao / max(dl[b_, 1] - dl[c_, 1], 1e-5); d = d * np.clip(a, 0, 1.6); V2 = H.Vm + d; e = V2 - cg; n = np.linalg.norm(e, axis=1); pto = (n < r * 1.04) & (np.linalg.norm(d, axis=1) > 1e-4) & (e[:, 2] > 0); V2[pto] = cg + e[pto] / n[pto][:, None] * r * 1.04; Pi += V2 - H.Vm; print("pisca", lado, "fator", round(float(a), 2))
        ab = un["mouth-open"]; dl = L(ab); Fa = ab * (.0115 / max(dl[13, 1] - dl[14, 1], 1e-4)); s.sh = {"Pisca": Pi, "Fala": Fa}; s.sh |= {k: f(s) for k, f in s.c.get("formas", {}).items()}; s.mv, s.mf = {}, {}
        from scipy.spatial import cKDTree
        pe = np.nonzero(M.fora_boca)[0]; dd, kv = cKDTree(H.V[pe]).query(s.fV); kv = pe[kv]
        for n, d in s.sh.items():
            z = np.zeros_like(s.V); z[:s.n_pele] = d[s.org]
            for k, (a, b) in H.faixa_dente.items(): z[a:b] = dentes(M, H.V + d, k)[0] - dentes(M, H.V, k)[0]
            f = d[kv].copy(); f[:s.n_cabelo] = 0; s.mv[n], s.mf[n] = D(z), D(f)
    def cena(s, dV=None, dF=None):
        P = [Peca(s.V + (0 if dV is None else dV), s.T, s.U, cor=s.col, tipo="pele", relevo=s.nn, orm=s.orm, N=s.N if dV is None else None), Peca(s.fV + (0 if dF is None else dF), s.fT, s.fU, cor=s.fio[..., :3], alfa=(s.fio[..., 3] * 255).astype(np.uint8), relevo=s.fn, tipo="fio", asp=.62, N=s.fN)]
        if "oculos" in s.c: P += [Peca(*s.arm, cor=(.55, .55, .54), tipo="pano", asp=.30), Vidro(*s.len)]
        if hasattr(s, "corpo_p"): P.append(s.corpo_p)
        return P
    def camera_foto(s, i):
        c, H = s.A.cam(i), s.H; cfg = s.c["cabeca"]; R2 = giro("x", cfg.get("sobe_queixo", 0)) @ giro("y", cfg.get("vira", 0)) @ giro("z", cfg.get("tomba", 0)); piv = np.array([0, -.02, -.085]); e = cfg.get("escala", 1.); T = H.f(piv[None])[0]; R = c.R @ R2.T; return Camera(R, -R @ T + e * (c.R @ piv + c.t), c.f, c.c, c.W, c.H)
    def grava(s):
        g, M = s.g, s.M; from scipy.spatial import cKDTree
        vj, vw = s.velha["J"], s.velha["W"]; _, k = cKDTree(s.velha["V"]).query(s.V); J = vj[k].copy(); W = vw[k].copy(); alto = s.V[:, 1] > s.H.olhos[1] - .062; J[alto] = 0; J[alto, 0] = s.ix["Head"]; W[alto] = 0; W[alto, 0] = 1; J[s.n_pele:] = 0; J[s.n_pele:, 0] = s.ix["Head"]; W[s.n_pele:] = 0; W[s.n_pele:, 0] = 1
        # passagem macia entre o pescoco velho e a cabeca
        Wc = np.zeros((len(s.V), len(s.ix)), np.float32); np.put_along_axis(Wc, J.astype(int), W.astype(np.float32), 1); y = s.V[:, 1]; q = np.clip((y - (s.J["Head"][1] - .045)) / .085, 0, 1); q[s.n_pele:] = 1; q = (q * q * (3 - 2 * q))[:, None]; alv = np.zeros_like(Wc); alv[:, s.ix["Head"]] = 1; Wc = Wc * (1 - q) + alv * q; J = np.argsort(-Wc, 1)[:, :4]; W = np.take_along_axis(Wc, J, 1); W /= W.sum(1, keepdims=True); tj = np.uint8 if len(s.ix) < 255 else np.uint16
        def poe(nome, V, N, U, T, J, W, al=None, cor=None):
            at = dict(POSITION=g.poe(V.astype(np.float32), "VEC3"), NORMAL=g.poe(nrm(N).astype(np.float32), "VEC3"), TEXCOORD_0=g.poe(U.astype(np.float32), "VEC2"), JOINTS_0=g.poe(np.ascontiguousarray(J.astype(tj)), "VEC4"), WEIGHTS_0=g.poe(np.ascontiguousarray(W, np.float32), "VEC4"))
            if cor is not None: at["COLOR_0"] = g.poe(cor.astype(np.float32), "VEC4")
            pr = dict(attributes=at, indices=g.poe(T.astype(np.uint32).ravel()[:, None], "SCALAR"), material=s.velha["mat"]); me = dict(name=nome, primitives=[pr])
            if al: pr["targets"] = [dict(POSITION=g.poe(d.astype(np.float32), "VEC3")) for d in al.values()]; me["weights"] = [0.] * len(al); me["extras"] = dict(targetNames=list(al))
            no = g.malha(nome)
            if no: g.g["meshes"][no["mesh"]] = me; return
            g.g["meshes"].append(me); b = g.malha("Cabeca"); kk = g.g["nodes"].index(b); g.g["nodes"].append(dict(b, name=nome, mesh=len(g.g["meshes"]) - 1)); pai = next((x for x in g.g["nodes"] if kk in x.get("children", [])), None); (pai["children"] if pai else g.g["scenes"][0]["nodes"]).append(len(g.g["nodes"]) - 1)
        poe("Cabeca", s.V, s.N, s.U, s.T, J, W, s.mv); y = s.fV[:, 1] - s.J["Head"][1]; h = np.clip((-y - .02) / .15, 0, 1); cab = np.arange(len(s.fV)) < s.n_cabelo; h = h * cab; Wf = np.zeros((len(s.fV), 4), np.float32); Wf[:, 0] = 1 - h; Wf[:, 1] = h * (1 - h); Wf[:, 2] = h * h; Wf /= Wf.sum(1, keepdims=True); Jf = np.zeros((len(s.fV), 4), int); Jf[:] = [s.ix["Head"], s.ix["Neck"], s.ix["Chest"], 0]; poe("Fio", s.fV, s.fN, s.fU, s.fT, Jf, Wf, s.mf); um = lambda n: (np.tile([s.ix["Head"], 0, 0, 0], (n, 1)), np.tile([1., 0, 0, 0], (n, 1)))
        if "oculos" in s.c: V, T = s.arm; poe("Armacao", V, normais(V, T), np.zeros((len(V), 2)), T, *um(len(V))); V, T, C = s.len; poe("Lente", V, normais(V, T), np.zeros((len(V), 2)), T, *um(len(V)), cor=C)
        for n in s.c.get("tira", []):
            no = g.malha(n)
            if not no: continue
            i = g.g["nodes"].index(no); no.pop("mesh"); no.pop("skin", None); no["name"] = "vazio_" + n
            for x in g.g["nodes"]:
                if i in x.get("children", []): x["children"].remove(i)
        g.arq = f"{s.sai}/{s.nome}.glb"; usados = sorted({n["mesh"] for n in g.g["nodes"] if "mesh" in n}); mapa = {m: i for i, m in enumerate(usados)}; g.g["meshes"] = [g.g["meshes"][m] for m in usados]
        for n in g.g["nodes"]:
            if "mesh" in n: n["mesh"] = mapa[n["mesh"]]
        g.salva(); t = f"{s.sai}/tex/"; j = lambda a, im, q=94: cv2.imwrite(a, cv2.cvtColor((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, q]); j(t + f"cabeca_{s.nome}.jpg", s.col, 95); j(t + f"cabeca_{s.nome}_n.jpg", s.nn, 93); j(t + f"cabeca_{s.nome}_r.jpg", cv2.resize(s.orm, (1024, 1024), interpolation=cv2.INTER_AREA), 92); cv2.imwrite(t + f"fio_{s.nome}.png", cv2.cvtColor((s.fio * 255 + .5).astype(np.uint8), cv2.COLOR_RGBA2BGRA)); j(t + f"fio_{s.nome}_n.jpg", s.fn, 90); de = s.c.get("corpo_nome")
        if de:
            for f in os.listdir(GENTE + "/tex"):
                if f.startswith(("corpo_", "peca")) and f.split(".")[0].replace("_n", "").replace("_r", "").endswith("_" + de) and f.endswith(".jpg"): shutil.copy(f"{GENTE}/tex/{f}", t + f.replace("_" + de, "_" + s.nome))
    def junta_corpo(s):
        """corpo do proprio boneco, so pra foto"""
        g = Glb(s.c.get("corpo_de") or f"{GENTE}/{s.nome}.glb"); p = g.g["meshes"][g.malha("Corpo")["mesh"]]["primitives"][0]; a = p["attributes"]; n = s.c.get("corpo_nome") or s.nome; V = g.le(a["POSITION"]); T = g.le(p["indices"]).reshape(-1, 3); k = V[T][:, :, 1].min(1) > 1.15; s.corpo_p = Peca(V, T[k], g.le(a["TEXCOORD_0"]), cor=le(f"{GENTE}/tex/corpo_{n}.jpg"), tipo="pano", asp=.7, N=g.le(a["NORMAL"]))
class Vidro(Peca):
    def __init__(s, V, T, C): super().__init__(V, T, tipo="vidro"); s.C = C
def contorno_cabelo(im, L, piso=.30):
    """borda da massa escura em volta do rosto, em unidades da distancia entre os cantos de fora dos olhos: {altura: (esq, dir)} e topo por coluna"""
    a, b = L[33, :2], L[263, :2]; D = np.linalg.norm(b - a); ang = np.degrees(np.arctan2(*(b - a)[::-1])); c = (a + b) / 2; k = 100 / D; M_ = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), ang, k); M_[:, 2] += np.array([250, 330]) - c; q = cv2.warpAffine(im.astype(np.float32), M_, (500, 420), borderValue=(-1, -1, -1)); fora_ = q.min(2) < -.5; m = cv2.GaussianBlur(((q.mean(2) < piso) & ~fora_).astype(np.float32), (0, 0), 3) > .55; r = {}
    for h in (0, 20, 40, 60, 80, 100, 120): x = np.nonzero(m[330 - h])[0]; r[h] = (int(x.min() - 250), int(x.max() - 250)) if len(x) else None
    t = {x: (int(330 - np.nonzero(m[:, 250 + x])[0].min()) if m[:, 250 + x].any() else None) for x in (-60, -40, -20, 0, 20, 40, 60)}; return r, t
def compara_cabelo(s):
    for i in range(len(s.c["fotos"])):
        if s.c["fotos"][i].get("mede", 1):
            L = s.A.fotos[i].L; f = contorno_cabelo(s.ims[i] / 255., L); m = contorno_cabelo(foto(s.cena(), s.camera_foto(i), ESTUDIO, ss=1), L); print("cabelo", s.c["fotos"][i]["nome"], "\n  foto  ", f, "\n  modelo", m)
def folha(s, arq, so=None):
    """foto e render na mesma pose e lente, perfil, tres quartos no noir e o rosto de 60 pontos"""
    fil = []; H = 720
    for i in (so if so is not None else range(len(s.c["fotos"]))):
        L = s.A.fotos[i].L[:, :2]; a, b = L.min(0), L.max(0); t = (b - a).max(); cx, cy = (a + b) / 2; y0, y1, x0, x1 = cy - t * 1.25, cy + t * .95, cx - t * .95, cx + t * .95; k = H / (y1 - y0); cam = s.camera_foto(i); M_ = np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]]); w = int((x1 - x0) * k); f = cv2.warpAffine(s.ims[i], M_, (w, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderValue=(200, 200, 200)).astype(np.float32) / 255; c2 = Camera(cam.R, cam.t, cam.f * k, (cam.c - [x0, y0]) * k, w, H); lz = s.c["fotos"][i].get("luz", ESTUDIO); r = foto(s.cena(), c2, lz); fil.append(np.hstack([f, r]))
    grava_ = lambda a, im: grava(a, im)
    m = max(f.shape[1] for f in fil); grava(arq + "_foto.jpg", np.vstack([np.pad(f, ((0, 0), (0, m - f.shape[1]), (0, 0))) for f in fil])); s.junta_corpo(); c0 = np.array(s.H.olhos) * [0, 1, 0] + [0, -.012, .02]; ims = []
    for a, l in ((0, ESTUDIO), (.62, ESTUDIO), (1.5708, ESTUDIO), (0, NOIR), (.62, NOIR), (-.75, NOIR)): ims.append(foto(s.cena(), olhando(c0 + [np.sin(a) * 1.6, .02, np.cos(a) * 1.6], c0, 2900, 600, 720), l, expo=1.15 if l is NOIR else 1.))
    mini = []
    for a, l in ((0, ESTUDIO), (.62, ESTUDIO), (0, NOIR), (.62, NOIR), (1.57, NOIR)): im = foto(s.cena(), olhando(c0 + [np.sin(a) * 4, .3, np.cos(a) * 4], c0 + [0, -.03, 0], 880, 110, 110), l, ss=3); mini.append(np.pad(im, ((0, 10), (0, 10), (0, 0)))); mini.append(cv2.resize(im, (330, 330), interpolation=cv2.INTER_NEAREST) if len(mini) < 0 else np.zeros((120, 1, 3)))
    mm = np.hstack(mini); base = np.vstack([np.hstack(ims[:3]), np.hstack(ims[3:])]); fx = np.full((130, base.shape[1], 3), .05); fx[5:125, 5:5 + mm.shape[1]] = mm; grava(arq + "_angulos.jpg", np.vstack([base, fx])); del s.corpo_p
if __name__ == "__main__":
    p = Pessoa(sys.argv[1], "refaz" in sys.argv); p.cabeca(); p.grava(); compara_cabelo(p); folha(p, f"{p.sai}/conferencia", p.c.get("folha")); k = cv2.imread(f"{p.sai}/conferencia_foto.jpg"); cv2.imwrite(LAB + "ult.jpg", k[:720]); a = cv2.imread(f"{p.sai}/conferencia_angulos.jpg"); cv2.imwrite(LAB + "ang.jpg", cv2.resize(a, None, fx=.62, fy=.62, interpolation=cv2.INTER_AREA))
