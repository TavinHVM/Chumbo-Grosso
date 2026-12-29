"""python3 inflavel.py [malha|murcho|pinta]: o tamandua-bandeira inflavel da praca, costurado em gomos e cheio de ar de verdade
(simulacao de tecido com pressao). Guarda em materia/inflavel.npz e pinta assets/cenario/tex/inflavel.jpg. y pra cima, focinho pra z+"""
import bpy, numpy as np, math, os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); pi = math.pi; ARQ = AQUI + "/materia/inflavel.npz"; VOX = .076
# cada parte: pontos do eixo, raios, quantos gomos, nome
def lados(P, R, g, n): return [([(l * x, y, z) for x, y, z in P], R, g, n) for l in (-1, 1)]
PARTES = [([(0, .75, -.15), (0, 2.2, -.35), (0, 3.7, -.15), (0, 5.0, .25), (0, 5.9, .75)], [1.55, 2.05, 1.78, 1.18, .78], 6, "corpo"),
          ([(0, 6.05, .75), (0, 6.55, 1.35), (0, 6.42, 2.2), (0, 5.95, 3.4), (0, 5.15, 4.75), (0, 4.62, 5.35)], [.78, .82, .62, .45, .33, .27], 7, "cabeca"),
          ([(0, .95, -1.5), (0, .85, -3.0), (.35, 1.9, -4.4), (.7, 4.0, -4.7), (.8, 5.9, -4.0)], [.75, 1.05, 1.25, 1.15, .30], 6, "rabo"),
          ([(0, 7.35, .95), (.03, 8.0, .85), (.28, 8.75, .85), (.95, 9.0, .95), (1.55, 8.45, 1.05)], [.74, .62, .46, .33, .20], 0, "gorro"), ([(1.70, 8.05, 1.08), (1.71, 8.04, 1.08)], [.36, .36], 0, "pompom"), ([(.74 * math.cos(a), 7.22 - .16 * math.sin(a), .98 + .74 * math.sin(a)) for a in np.linspace(0, 2 * pi, 11)], [.23] * 11, 0, "faixa"),
          *lados([(1.15, 4.75, .55), (2.0, 4.1, .95), (2.25, 3.25, 1.7), (1.75, 2.75, 2.75), (1.45, 2.65, 3.25)], [.62, .60, .54, .50, .40], 5, "braco"),
          *lados([(1.15, 1.20, .1), (1.75, 1.20, 1.1), (1.98, .92, 2.3), (2.0, .72, 3.2)], [1.0, .98, .78, .62], 4, "perna"), *lados([(2.0, .70, 3.25), (2.03, 1.30, 3.75)], [.60, .48], 0, "pe"),
          *lados([(.50, 6.95, .75), (.78, 7.3, .62), (.92, 7.5, .62)], [.20, .25, .10], 0, "orelha"),
          *[p for k in (-1, 0, 1) for p in lados([(1.42 + k * .24, 2.62, 3.45), (1.40 + k * .27, 2.42, 3.95), (1.36 + k * .26, 2.0, 4.2)], [.15, .12, .035], 0, "garra")]]
NOMES = sorted({p[3] for p in PARTES})
def eixo(P, R, n=14):
    P = np.array(P, float); R = np.array(R, float); m = len(P); out, ro = [], []
    for i in range(m - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, m - 1)]; ra, rb, rc, rd = R[max(i - 1, 0)], R[i], R[i + 1], R[min(i + 2, m - 1)]
        for t in np.linspace(0, 1, n, endpoint=False): h = lambda a, b, c, d: .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); out.append(h(a, b, c, d)); ro.append(h(ra, rb, rc, rd))
    return np.array(out + [P[-1]]), np.array(ro + [R[-1]])
EIX = [eixo(p[0], p[1]) for p in PARTES]
def campo(Q):
    """distancia ate a uniao macia das partes, parte dona e quanto andou no eixo dela (0 a 1)"""
    ds, us = [], []
    for A, R in EIX:
        a, b = A[:-1], A[1:]; ab = b - a; L2 = (ab ** 2).sum(1) + 1e-9; mel, mu = np.full(len(Q), 9e9), np.zeros(len(Q))
        for i in range(len(a)): t = np.clip(((Q - a[i]) @ ab[i]) / L2[i], 0, 1); d = np.linalg.norm(Q - a[i] - t[:, None] * ab[i], axis=1) - (R[i] + (R[i + 1] - R[i]) * t); m = d < mel; mel[m] = d[m]; mu[m] = ((i + t) / len(a))[m]
        ds.append(mel); us.append(mu)
    D = np.stack(ds); U = np.stack(us); k = 9.; s = -np.log(np.exp(-k * np.clip(D, -3, 6)).sum(0)) / k; dono = D.argmin(0); return s, dono, U[dono, np.arange(len(Q))], D
def malha():
    # casca de quadrados iguais (surface nets): o tecido precisa de malha regular pra enrugar direito
    lo, hi = np.array([-3.4, -1.2, -6.8]), np.array([3.4, 10.0, 6.2]); n = ((hi - lo) / VOX).astype(int) + 1; g = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * VOX for i in range(3)], indexing="ij"), -1).reshape(-1, 3); S = np.concatenate([campo(q)[0] for q in np.array_split(g, 60)]).reshape(n); D_ = S < 0
    nc = n - 1; ac, ct = np.zeros((*nc, 3)), np.zeros(nc)
    for ax in range(3):
        for a in (0, 1):
            for b in (0, 1):
                o1, o2 = [i for i in range(3) if i != ax]; sl0 = [slice(0, nc[k]) for k in range(3)]; sl0[o1] = slice(a, nc[o1] + a); sl0[o2] = slice(b, nc[o2] + b); sl1 = list(sl0); sl1[ax] = slice(1, nc[ax] + 1); s0, s1 = S[tuple(sl0)], S[tuple(sl1)]; m = (s0 < 0) != (s1 < 0); t = np.where(m, s0 / np.where(m, s0 - s1, 1), 0); q = np.zeros((*nc, 3)); q[..., ax] = t; q[..., o1] = a; q[..., o2] = b; ac += q * m[..., None]; ct += m
    ok = ct > 0; ix = np.full(nc, -1); ix[ok] = np.arange(ok.sum()); c0 = np.stack(np.where(ok), 1); Q = lo + (c0 + ac[ok] / ct[ok][:, None]) * VOX; F = []
    for ax in range(3):
        o1, o2 = [(1, 2), (2, 0), (0, 1)][ax]; d = np.zeros(3, int); d[ax] = 1; sl0 = tuple(slice(0, nc[k] + (0 if k == ax else 1)) for k in range(3)); sl1 = tuple(slice(1, nc[k] + 1) if k == ax else slice(0, nc[k] + 1) for k in range(3)); m = D_[sl0] != D_[sl1]; I = np.stack(np.where(m), 1); I = I[(I[:, o1] > 0) & (I[:, o2] > 0) & (I[:, o1] < nc[o1]) & (I[:, o2] < nc[o2])]; e1 = np.zeros(3, int); e1[o1] = 1; e2 = np.zeros(3, int); e2[o2] = 1
        q = np.stack([ix[tuple((I - a * e1 - b * e2).T)] for a, b in ((1, 1), (0, 1), (0, 0), (1, 0))], 1); dentro = D_[tuple(I.T)]; F.append(np.where(dentro[:, None], q, q[:, ::-1]))
    F = np.concatenate(F); viz = np.zeros((len(Q), 3)); gr = np.zeros(len(Q)); E_ = np.concatenate([F[:, [k, (k + 1) % 4]] for k in range(4)])
    for _ in range(6):   # alisa sem encolher: anda na media dos vizinhos e volta pra superficie
        viz[:] = 0; gr[:] = 0; np.add.at(viz, E_[:, 0], Q[E_[:, 1]]); np.add.at(gr, E_[:, 0], 1); Q = Q * .4 + .6 * viz / gr[:, None]; s0 = campo(Q)[0]; e = 1e-3; G = np.stack([campo(Q + e * np.eye(3)[k])[0] - s0 for k in range(3)], 1) / e; Q = Q - np.clip(s0, -.1, .1)[:, None] * G / np.maximum((G ** 2).sum(1), .2)[:, None]
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new("m"); me.from_pydata([(x, -z, y) for x, y, z in Q], [], F.tolist()); o = bpy.data.objects.new("m", me); sc = bpy.context.scene; sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    P = np.array([v.co[:] for v in me.vertices]); Q = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1); _, dono, u, D = campo(Q); print("tecido", len(P), "vertices", flush=True)
    # costura: volta de cada gomo, meio das costas ate o focinho, e a emenda de uma parte na outra
    cost = np.full(len(P), 9.)
    for i, (A, R) in enumerate(EIX):
        gm = PARTES[i][2]; m = dono == i; L = np.linalg.norm(np.diff(A, axis=0), axis=1).sum()
        if gm: f = (u[m] * gm) % 1; cost[m] = np.minimum(cost[m], np.minimum(f, 1 - f) * L / gm + 9 * ((u[m] < .02) | (u[m] > .98)))
        if PARTES[i][3] in ("corpo", "rabo", "gorro"): c = np.array([np.interp(u[m], np.linspace(0, 1, len(A)), A[:, 0])]).T[:, 0]; cost[m] = np.minimum(cost[m], np.abs(Q[m, 0] - c))
    D2 = np.sort(D, 0); emenda = np.abs(D2[1] - D2[0]) * .6; dd = np.argsort(D, 0)[:2]; igual = np.array([PARTES[a][3] == PARTES[b][3] for a, b in dd.T]); cost = np.minimum(cost, np.where(igual, 9, emenda)); lat = np.where((dono == 0) & (np.abs(Q[:, 0]) > .3), np.abs(np.arctan2(np.abs(Q[:, 0]), Q[:, 2] + .15) - 1.15) * 1.6, 9.); cost = np.minimum(cost, lat); chap = np.isin(dono, [i for i, p in enumerate(PARTES) if p[3] in ("gorro", "faixa", "pompom", "garra", "orelha")]); peso = np.exp(-(cost / .07) ** 2) * np.where(chap, .35, 1.) * np.where(dono == 1, .62, 1.)
    gs = o.vertex_groups.new(name="costura"); [gs.add([int(i)], float(peso[i]), "REPLACE") for i in np.where(peso > .02)[0]]; pr = o.vertex_groups.new(name="preso"); [pr.add([int(i)], 1., "REPLACE") for i in np.where(Q[:, 1] < -.30)[0]]
    c = o.modifiers.new("c", "CLOTH"); t = c.settings; t.quality = 8; t.mass = .35; t.tension_stiffness = t.compression_stiffness = 22; t.shear_stiffness = 12; t.bending_stiffness = .06; t.air_damping = 3.; t.effector_weights.gravity = 0.; t.use_pressure = True; t.uniform_pressure_force = 16.; t.vertex_group_shrink = "costura"; t.shrink_min = -.02; t.shrink_max = .42; t.vertex_group_mass = "preso"; c.collision_settings.use_collision = False; c.collision_settings.use_self_collision = False
    N = 46; sc.frame_start = 1; sc.frame_end = N; c.point_cache.frame_end = N; t0 = time.time()
    for f in range(1, N + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W = np.array([v.co[:] for v in e.vertices]); print("encheu em", round(time.time() - t0), "s; andou ate", np.abs(W - P).max().round(2), flush=True)
    chao = W[:, 2] < .02; W[chao, 2] = .02 * np.exp((W[chao, 2] - .02) * 2) * .5; F = [list(p.vertices) for p in me.polygons]; me.vertices.foreach_set("co", W.ravel()); o.modifiers.clear(); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=.0015, area_weight=.2); bpy.ops.object.mode_set(mode="OBJECT"); uv = np.array([l.uv[:] for l in me.uv_layers.active.data], np.float32)
    ff = np.array([f + [-1] * (4 - len(f)) for f in F], np.int32); np.savez_compressed(ARQ, v=np.stack([W[:, 0], W[:, 2], -W[:, 1]], 1).astype(np.float32), rep=Q.astype(np.float32), f=ff, uv=uv, dono=dono.astype(np.int16), u=u.astype(np.float32), cost=cost.astype(np.float32)); print("faces", len(ff), "uv", uv.min(0), uv.max(0))
TAM = 4096
def ruido(Q, f, sem=0):
    """ruido suave no espaco (tres camadas)"""
    r = np.random.default_rng(sem); g = r.random((64, 64, 64)).astype(np.float32); P = Q * f; i = np.floor(P).astype(np.int32); t = (P - i).astype(np.float32); t = t * t * (3 - 2 * t); s_ = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): s_ = s_ + g[(i[..., 0] + a) & 63, (i[..., 1] + b) & 63, (i[..., 2] + c) & 63] * (t[..., 0] if a else 1 - t[..., 0]) * (t[..., 1] if b else 1 - t[..., 1]) * (t[..., 2] if c else 1 - t[..., 2])
    return s_
def pinta():
    import cv2
    from PIL import Image, ImageDraw, ImageFont
    d = np.load(ARQ); V, REP, F, UV, DN, U_, CT = d["v"], d["rep"], d["f"], d["uv"].reshape(-1, 4, 2), d["dono"], d["u"], d["cost"]; C = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
    NM = np.array([p[3] for p in PARTES]); faixa_t = Image.new("L", (2400, 520), 0); dr = ImageDraw.Draw(faixa_t); ft = ImageFont.truetype(AQUI + "/fontes/shrikhand.ttf", 330); dr.text((1200, 250), "Feliz Natal", font=ft, fill=255, anchor="mm"); TX = np.asarray(faixa_t, np.float32) / 255
    im = np.zeros((TAM, TAM, 3), np.float32); cob = np.zeros((TAM, TAM), np.uint8); N = 24; a, b = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N); w = np.stack([(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b], -1).reshape(-1, 4).astype(np.float32)
    # normal de cada vertice, pra saber o que olha pra cima (onde a chuva deixa sujeira)
    fn = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); vn = np.zeros_like(V); [np.add.at(vn, F[:, k], fn) for k in range(4)]; vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-9
    for bl in np.array_split(np.arange(len(F)), 60):
        f = F[bl]; mix = lambda A: np.einsum("qk,fk...->fq...", w, A[f].astype(np.float32)); Q = mix(REP); P = mix(V); ct = mix(CT); u = mix(U_); ny = mix(vn[:, 1]); uv = np.einsum("qk,fkc->fqc", w, UV[bl]); nm = NM[DN[f[:, 0]]][:, None].repeat(N * N, 1); x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]; ax = np.abs(x)
        pelo = ruido(Q * np.array([5., 1.6, 5.], np.float32), 3.2, 1); pelo2 = ruido(Q * np.array([9., 1.2, 9.], np.float32), 4.1, 2); fio = np.clip((pelo * .6 + pelo2 * .4 - .5) * 2.6, -1, 1)[..., None]; c = np.empty((*x.shape, 3), np.float32)
        c[:] = C("7a7166"); c *= 1 + .20 * fio
        m = nm == "corpo"; t = np.clip((1.7 - z) / 3.6, 0, 1); cen = 4.55 - 1.65 * t; hw = .78 * (1 - t) ** .75 + .02; dl = np.abs(y - cen) - hw; preta = (dl < 0) & (z > -1.95); branca = (dl >= 0) & (dl < .19 * (1 - .5 * t)) & (z > -2.0); tm = m | ((nm == "braco") & (u < .16)); c[tm & branca] = C("d9d2c2"); k_ = tm & preta; c[k_] = C("16150f") * (1 + .35 * fio[k_])
        barr = m & (z > .3) & (y < 3.35) & ((x / 1.25) ** 2 + ((y - 1.75) / 1.55) ** 2 < 1); c[barr] = C("b3a48c") * (1 + .10 * fio[barr])
        m = nm == "braco"; c[m & (u > .16)] = C("cfc7b6"); k_ = m & (u > .70) & (u < .82); c[k_] = C("1a1812"); k_ = m & (u > .16) & (u < .22); c[k_] = C("1a1812"); c[nm == "perna"] = C("2c2721"); c[nm == "perna"] *= (1 + .5 * fio[nm == "perna"]); c[nm == "pe"] = C("1f1b16"); c[nm == "garra"] = C("d8cba2")
        m = nm == "rabo"; k_ = np.clip(u, 0, 1)[..., None]; tail = (C("5a4f43") * (1 - k_) + C("8a7a64") * k_) * (1 + .45 * fio); c[m] = tail[m]
        m = nm == "cabeca"; k_ = np.clip((u - .35) / .5, 0, 1)[..., None]; cab = (C("7d7468") * (1 - k_) + C("a59a86") * k_) * (1 + .14 * fio); c[m] = cab[m]; c[m & (u > .955)] = C("120f0d"); c[nm == "orelha"] = C("4a4238")
        lin = m & (u > .60) & (u < .955) & (np.abs(y - np.interp(z, [3.4, 4.75, 5.35], [5.80, 5.06, 4.55])) < .022); c[lin] = C("1a1412")
        ex, ey = (z - 1.95) / .27, (y - 6.72) / .24; e2 = ex ** 2 + ey ** 2; ol = m & (ax > .2); c[ol & (e2 < 1.9)] = C("1b1712"); c[ol & (e2 < 1.0)] = C("ece6d6"); ir = ((z - 2.02) / .15) ** 2 + ((y - 6.69) / .16) ** 2; c[ol & (e2 < 1) & (ir < 1)] = C("3a2412"); c[ol & (e2 < 1) & (ir < .36)] = C("0a0908"); br = ((z - 2.07) / .045) ** 2 + ((y - 6.76) / .05) ** 2; c[ol & (br < 1)] = 1.; c[ol & (e2 < 1.0) & (ey > .42 + .15 * ex)] = C("5a5148"); [c.__setitem__(ol & (np.abs((z - 1.95) - (j - 1) * .15 - (y - 6.95) * (j - 1) * .5) < .018) & (y > 6.93) & (y < 7.10), C("15120e")) for j in range(3)]
        c[np.isin(nm, ["gorro"])] = C("a3140f"); c[np.isin(nm, ["faixa", "pompom"])] = C("d8d2c4"); g_ = np.isin(nm, ["faixa", "pompom"]); c[g_] *= (.86 + .24 * ruido(Q[g_], 9., 5))[:, None]
        # fita vermelha com o recado, dando a volta na barriga
        fy = 2.72 + .12 * np.cos(x * 1.4); m = (nm == "corpo") & (np.abs(y - fy) < .42) & (z > -.3); c[m] = C("8f130f"); m2 = m & (np.abs(np.abs(y - fy) - .36) < .025); c[m2] = C("c9a24a"); an = np.arctan2(x, z + .3); tx = ((an * 1.95) / 3.5 + .5) * 2400; ty = ((fy - y) / .76 + .5) * 520; k_ = m & (z > .2) & (tx > 0) & (tx < 2399) & (ty > 0) & (ty < 519); al = np.zeros(x.shape, np.float32); al[k_] = TX[ty[k_].astype(int), tx[k_].astype(int)]; c = c * (1 - al[..., None]) + C("e6dcc0") * al[..., None]
        # costura: fita de reforco, ponto de linha, encardido junto
        fita = np.clip(1.25 - np.abs(ct) / .045, 0, 1) * .55; c = c * (1 - fita[..., None]) + (c * .62) * fita[..., None]; pt = (np.abs(np.abs(ct) - .032) < .006) & (np.sin((x + y * 1.3 + z * .9) * 90) > -.2); c[pt] = c[pt] * .5 + .32; suj = np.exp(-np.abs(ct) / .13) * (.25 + .5 * ruido(Q, 2.2, 7)); c *= (1 - .42 * suj)[..., None]
        # chuva, barro e sol
        esc = ruido(P * np.array([6.5, .55, 6.5], np.float32), 1.3, 9); c *= (1 - .34 * np.clip((esc - .52) * 3.2, 0, 1) * np.clip(1.15 - np.abs(ny), 0, 1))[..., None]; c *= (.86 + .24 * ruido(P, .9, 11))[..., None]; bar = np.clip(1 - (P[..., 1] - .1 - .5 * ruido(P, 1.7, 13)) / .7, 0, 1) * .75; c = c * (1 - bar[..., None]) + C("3a2a1a") * bar[..., None]
        # remendo de fita prateada
        for px, py, pz, g1 in ((.9, 3.55, 1.5, 30), (-1.5, 1.6, 1.1, -20), (.7, 5.9, 3.4, 60), (-.9, 3.9, -4.9, 10)):
            h1, h2 = (x - px) + (z - pz) * .4, y - py; ca, sa = math.cos(math.radians(g1)), math.sin(math.radians(g1)); perto = np.sqrt((x - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2) < .8
            for q1, q2 in ((ca, sa), (-sa, ca)): l1, l2 = h1 * q1 + h2 * q2, -h1 * q2 + h2 * q1; k_ = perto & (np.abs(l1) < .34) & (np.abs(l2) < .055); c[k_] = C("8c9092") * (.8 + .3 * ruido(Q[k_], 14., 3))[:, None]
        X = np.clip((uv[..., 0] * TAM).astype(int), 0, TAM - 1); Y = np.clip(((1 - uv[..., 1]) * TAM).astype(int), 0, TAM - 1); im[Y, X] = c; cob[Y, X] = 1
    print("cobriu", cob.mean().round(3), flush=True)
    for _ in range(10):   # sangra a cor pra fora da ilha
        q = cv2.blur(im * cob[..., None], (3, 3)); k = cv2.blur(cob.astype(np.float32), (3, 3)); m = (cob == 0) & (k > 0); im[m] = (q[m] / k[m][:, None]); cob[m] = 1
    im = np.clip(im, 0, 1); cv2.imwrite(AQUI + "/../assets/cenario/tex/inflavel.jpg", (im[..., ::-1] * 255).astype(np.uint8), [1, 90])
def murcho():
    """o mesmo bicho depois de perder o ar: tomba pra frente e a lona assenta no chao, com bolsa de ar presa aqui e ali"""
    d = dict(np.load(ARQ)); V, F = d["v"], d["f"]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; a = math.radians(38); y, z = V[:, 1] * math.cos(a) - V[:, 2] * math.sin(a), V[:, 1] * math.sin(a) + V[:, 2] * math.cos(a); W = np.stack([V[:, 0], y - y.min() + .1, z], 1)
    me = bpy.data.meshes.new("m"); me.from_pydata([(x, -z, y) for x, y, z in W], [], F.tolist()); o = bpy.data.objects.new("m", me); sc.collection.objects.link(o); bpy.ops.mesh.primitive_plane_add(size=60); ch = bpy.context.object; ch.modifiers.new("c", "COLLISION"); ch.collision.thickness_outer = .02; ch.collision.cloth_friction = 25
    c = o.modifiers.new("c", "CLOTH"); t = c.settings; t.quality = 6; t.mass = .5; t.tension_stiffness = t.compression_stiffness = 16; t.shear_stiffness = 8; t.bending_stiffness = .12; t.air_damping = 1.2; t.use_pressure = True; t.uniform_pressure_force = .55; k = c.collision_settings; k.collision_quality = 3; k.distance_min = .02; k.use_self_collision = True; k.self_distance_min = .022; k.self_friction = 8
    N = 130; sc.frame_start = 1; sc.frame_end = N; c.point_cache.frame_end = N; t0 = time.time()
    for f in range(1, N + 1): sc.frame_set(f); f % 20 == 0 and print("quadro", f, round(time.time() - t0), "s", flush=True)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W = np.array([v.co[:] for v in e.vertices]); d["m"] = np.stack([W[:, 0], W[:, 2], -W[:, 1]], 1).astype(np.float32); print("murchou", d["m"].min(0), d["m"].max(0)); np.savez_compressed(ARQ, **d)
def palco():
    """na praca ele cai pra frente, por cima da faixa e do palanque. Coordenada da praca, pronta pra usar em (0, 0, 0)"""
    d = dict(np.load(ARQ)); V, F = d["v"], d["f"]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W = V + [1.0, .03, -35.2]
    me = bpy.data.meshes.new("m"); me.from_pydata([(x, -z, y) for x, y, z in W], [], F.tolist()); o = bpy.data.objects.new("m", me); sc.collection.objects.link(o)
    def solido(c, t):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(c[0], -c[2], c[1])); q = bpy.context.object; q.scale = (t[0], t[2], t[1]); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); q.modifiers.new("b", "BEVEL").width = .03; q.modifiers.new("c", "COLLISION"); q.collision.thickness_outer = .03; q.collision.cloth_friction = 18
    solido((0, -.5, -30), (60, 1, 50)); solido((0, .6, -28.3), (18, 1.2, 6.6)); solido((0, 5.0, -31.9), (13, 1.1, .3)); [solido((x, 2.8, -32), (.2, 5.6, .2)) for x in (-6.3, -2.1, 2.1, 6.3)]; [solido((x, 1.2 + .47, -29.4), (1.5, .94, .75)) for x in (-6, -2.1, 2.1, 6)]; solido((0, 1.8, -26), (.8, 1.2, .6)); [solido((x, 1.5, -25.8), (1, 3, .8)) for x in (-9.4, 9.4)]
    c = o.modifiers.new("c", "CLOTH"); t = c.settings; t.quality = 8; t.mass = .5; t.tension_stiffness = t.compression_stiffness = 16; t.shear_stiffness = 8; t.bending_stiffness = .12; t.air_damping = 1.; t.use_pressure = True; k = c.collision_settings; k.collision_quality = 4; k.distance_min = .025; k.use_self_collision = True; k.self_distance_min = .022; k.self_friction = 6
    N = 150; sc.frame_start = 1; sc.frame_end = N; c.point_cache.frame_end = N; t0 = time.time()
    for q, v in ((1, 6.), (25, 3.), (70, .5)): t.uniform_pressure_force = v; t.keyframe_insert("uniform_pressure_force", frame=q)
    for q, g in ((1, (0, -7.5, -7.)), (55, (0, -7.5, -8.)), (85, (0, 0, -9.8))): sc.gravity = g; sc.keyframe_insert("gravity", frame=q)
    serie = []
    for f in range(1, N + 1):
        sc.frame_set(f)
        if f == 1 or f % 7 == 0 or f == N: e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W = np.array([v.co[:] for v in e.vertices]); serie.append(np.stack([W[:, 0], W[:, 2], -W[:, 1]], 1).astype(np.float16)); print("quadro", f, round(time.time() - t0), "s", serie[-1].min(0).round(1), serie[-1].max(0).round(1), flush=True); np.savez_compressed(AQUI + "/materia/inflavel_queda.npz", serie=np.stack(serie))
def empacota():
    """a queda em folha de textura: posicao (meia precisao) e normal de cada ponto em cada quadro -> assets/cenario/inflavel_queda.bin (zlib)"""
    import zlib
    d = np.load(ARQ); S = np.load(AQUI + "/materia/inflavel_queda.npz")["serie"].astype(np.float32); F = d["f"]; UV = d["uv"].reshape(-1, 2); ct = d["cost"]; canto = np.concatenate([F.reshape(-1, 1), np.round(UV * 8192).astype(np.int64)], 1); un, pri, inv = np.unique(canto, axis=0, return_index=True, return_inverse=True); src = un[:, 0].astype(int); inv = inv.reshape(-1, 4); nv = len(src); tri = np.concatenate([inv[:, [0, 2, 1]], inv[:, [0, 3, 2]]]).astype(np.int32); L = 2048; fx = (nv + L - 1) // L; P, N = [], []
    for V in S:
        fn = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); vn = np.zeros_like(V); [np.add.at(vn, F[:, k], fn) for k in range(4)]; vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-9
        a = np.zeros((fx * L, 4), np.float16); a[:nv, :3] = V[src]; P.append(a); b = np.zeros((fx * L, 4), np.uint8); b[:nv, :3] = np.round((vn[src] * .5 + .5) * 255); N.append(b)
    ao = np.round((.62 + .38 * np.clip(np.abs(ct[src]) / .16, 0, 1)) * 255).astype(np.uint8); uv = UV[pri].copy(); uv[:, 1] = 1 - uv[:, 1]; bruto = np.array([nv, len(tri) * 3, len(S), fx], np.int32).tobytes() + uv.astype(np.float32).tobytes() + ao.tobytes() + tri.tobytes() + np.concatenate(P).tobytes() + np.concatenate(N).tobytes()
    q = zlib.compress(bruto, 9); open(AQUI + "/../assets/cenario/inflavel_queda.bin", "wb").write(np.array([len(bruto)], np.int32).tobytes() + q); print("pontos", nv, "quadros", len(S), "bruto", len(bruto) >> 20, "MB, arquivo", len(q) >> 20, "MB")
if "malha" in sys.argv: malha()
if "palco" in sys.argv: palco()
if "murcho" in sys.argv: murcho()
if "pinta" in sys.argv: pinta()
if "empacota" in sys.argv: empacota()
