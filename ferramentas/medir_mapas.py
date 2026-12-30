"""Mede cada comodo e corredor das fases e desenha a planta de cima, com os lugares apertados marcados.
python3.13 ferramentas/medir_mapas.py <pasta> [fase ...]
Antes, pra cada malha: SAIDA=<pasta> python3.13 ferramentas/gerar_fase.py <malha> ferramentas/fontes rapido mede   (uns 20 s cada, nao assa nada)
Sai <pasta>/planta_<fase>_<andar>.png e <pasta>/medidas.md. Pra comparar antes e depois, rode em duas pastas.

Largura de um ponto = o maior circulo que cabe no chao livre e passa por ele (com movel). Vermelho menos de 1,6 m, laranja menos de 2,6 m, amarelo menos de 4 m."""
import sys, json, re, os, math
import numpy as np
PASSO_TETO = .5
ANDARES = {"bar": [("terreo", 0.), ("sobrado", 3.36)], "estacao": [("terreo", 0.), ("mezanino", 3.6)], "hotel": [("subsolo", -5.), ("terreo", 0.), ("andar1", 4.5), ("andar2", 8.), ("andar3", 11.5)],
           "frigorifico": [("terreo", 0.), ("doca", 1.1), ("escritorio", 4.)], "praca": [("chao", 0.), ("p1", 3.4), ("p2", 6.8), ("gabinete", 7.6), ("terraco", 10.2)], "secretaria": [("subsolo", -4.2), ("terreo", 0.), ("reparticao", 4.2)], "galeria": [("tunel", 0.), ("salao", -.9)]}
CEL = .1
# o que segura o jogador e foi posto pelo roteiro, nao pela malha: [x, z, largura em x, em z]
FORA = {"hotel": [[-31.6, 7.4, .3, 15], [34.6, 7.4, .3, 15], [0, 14.9, 64, .3], [-22, .1, 12, .3], [22, .1, 12, .3]], "secretaria": [[0, 3.6, 20, .3]], "estacao": [[-.5, 12.55, 31, .3], [-16, 5, .3, 18], [14.9, 7, .3, 14]], "bar": [[-44.4, 13, .3, 14], [18, 12, .3, 14]], "galeria": [[0, 2.4, 6, .3], [0, -150, 12, .3]]}
def percursos():
    t = open(os.path.dirname(os.path.abspath(__file__)) + "/teste/rodar.py", encoding="utf-8").read(); g = {}
    exec(t[t.index("ROTA_FRI ="):t.index("DESTINOS")], g); r = dict(g["PERCURSOS"]); r["frigorifico"] = g["ROTA_FRI"]; r["bar"] = r.pop("boteco"); return r
def rota(txt):
    out = []
    for s in txt.split(";"):
        v = [float(q) for q in s.split(",") if re.fullmatch(r"-?[\d.]+", q)]
        if len(v) > 1: out.append((v[0], v[2] if len(v) > 2 else 0., v[1]))
    return out
def do_bar():
    """a casca do bar foi escrita no roteiro, antes de o modelador anotar colisao"""
    t = open(os.path.dirname(os.path.abspath(__file__)) + "/../scripts/boteco.gd", encoding="utf-8").read(); t = t[t.index("func _solidos"):t.index("func _vidros")]; S, C = [], []; val = lambda s: float(eval(s, {"ALT": 3.5, "l": 1.0}))
    for a, b, c, x, y, z, g in re.findall(r"solido\(Vector3\(([^,]+), ([^,]+), ([^)]+)\), Vector3\(([^,]+), ([^,]+), ([^)]+)\)(?:, ([\d.-]+))?\)", t):
        try: S.append([val(x), val(y), val(z), val(a), val(b), val(c), float(g or 0)])
        except Exception: pass
    for r, h, x, z in re.findall(r"solido_redondo\(([\d.]+), (\w+|[\d.]+), Vector3\(([-\d.]+), 0, ([-\d.]+)\)\)", t): C.append([float(x), val(h) / 2, float(z), float(r), val(h)])
    return S, C
def main():
    import cv2
    pasta = sys.argv[1]; fases = sys.argv[2:] or [f for f in ANDARES if os.path.exists(f"{pasta}/{f}_medida.json")]; linhas = []; R_ = percursos()
    for f in fases:
        d = json.load(open(f"{pasta}/{f}_medida.json")); S, C = d["sol"], d["cil"]
        if f == "bar": s, c = do_bar(); S = S + s; C = C + c
        x0, z0 = d["x0"] - 1, d["z0"] - 1; te0 = np.array(d["andares"][0][2]); W = int((te0.shape[1] * PASSO_TETO + 2) / CEL); H = int((te0.shape[0] * PASSO_TETO + 2) / CEL); px = lambda x, z: (int(round((x - x0) / CEL)), int(round((z - z0) / CEL))); rt = rota(R_[f])
        for nome, y, teto in d["andares"]:
            teto = np.array(teto); par = np.zeros((H, W), np.uint8); mov = par.copy(); porta = par.copy()
            def pinta(M, cx, cz, sx, sz, g): a = math.radians(g); P = [((cx + u * math.cos(a) + v * math.sin(a) - x0) / CEL, (cz - u * math.sin(a) + v * math.cos(a) - z0) / CEL) for u, v in ((-sx / 2, -sz / 2), (sx / 2, -sz / 2), (sx / 2, sz / 2), (-sx / 2, sz / 2))]; cv2.fillPoly(M, [np.round(np.array(P) * 16).astype(np.int32)], 255, shift=4)
            chao = par.copy()
            for q in S:
                b, t = q[1] - q[4] / 2, q[1] + q[4] / 2
                if abs(t - y) < .2: pinta(chao, q[0], q[2], q[3], q[5], q[6])
                if t < y + .32 or b > y + 1.7: continue
                pinta(par if t > y + 2. else mov, q[0], q[2], q[3], q[5], q[6])
            for q in FORA.get(f, []) if y == 0 else []: pinta(par, q[0], q[1], q[2], q[3], 0)
            for q in C:
                b, t = q[1] - q[4] / 2, q[1] + q[4] / 2
                if t < y + .32 or b > y + 1.7: continue
                cv2.circle(par if t > y + 2. else mov, px(q[0], q[2]), int(q[3] / CEL), 255, -1)
            for (px_, py_, pz_, nx, nz, dx, dz, w, e) in d["vaos"]:
                if abs(py_ - y) < .3: a_ = math.degrees(math.atan2(-dz, dx)); pinta(porta, px_, pz_, w + .15, e + .12, a_)
            pr = [px(x, z) for x, h_, z in rt if abs(h_ - y) < .45]
            if not pr: continue
            livre = ((par == 0) & (mov == 0)).astype(np.uint8); anda = (cv2.distanceTransform(livre, cv2.DIST_L2, 5) * CEL > .3).astype(np.uint8)
            if y == 0 and f != "galeria":   # o piso do terreo e feito pelo roteiro
                pass
            elif chao.any(): anda &= (cv2.dilate(chao, np.ones((5, 5))) > 0).astype(np.uint8)
            _, lb = cv2.connectedComponents(anda); ok = set()
            for p in pr:
                j, i = p[1], p[0]; q = lb[max(0, j - 5):j + 6, max(0, i - 5):i + 6]; q = q[q > 0]
                if len(q): ok.add(int(np.bincount(q).argmax()))
            alc = np.isin(lb, list(ok)).astype(np.uint8); alc = cv2.dilate(alc, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) & livre
            for k_, p in enumerate(pr):
                if not alc[max(0, p[1] - 2):p[1] + 3, max(0, p[0] - 2):p[0] + 3].any(): print(f"ROTA PRESA {f} {nome}: ponto {p[0] * CEL + x0:.1f},{p[1] * CEL + z0:.1f}")
            if len(ok) > 1: print(f"ROTA EM {len(ok)} PEDACOS {f} {nome} (normal se liga por escada)")
            arq = os.path.dirname(os.path.abspath(__file__)) + f"/../assets/cenario/{'boteco' if f == 'bar' else f}_objetos.json"
            if os.path.exists(arq):
                for o in json.load(open(arq)):
                    j, i = px(o[1], o[3])[::-1]
                    if abs(o[2] - y) < .25 and 0 <= j < H and 0 <= i < W and (par[j, i] or mov[j, i]): print(f"OBJETO DENTRO DE MOVEL {f}: {o[0]} em {o[1]}, {o[2]}, {o[3]}")
            larg = np.zeros((H, W), np.float32); dt = cv2.distanceTransform(livre, cv2.DIST_L2, 5) * CEL
            for w_ in np.arange(.6, 12.1, .2):
                nuc = (dt >= w_ / 2).astype(np.uint8)
                if not nuc.any(): break
                larg[(cv2.distanceTransform(1 - nuc, cv2.DIST_L2, 5) * CEL <= w_ / 2) & (livre > 0)] = w_
            sala = ((par == 0) & (porta == 0)).astype(np.uint8); n, ls, st, _ = cv2.connectedComponentsWithStats(sala, connectivity=4); img = np.full((H, W, 3), 60, np.uint8)
            for lim, cor in ((99, (225, 225, 220)), (4, (150, 225, 240)), (2.6, (80, 170, 245)), (1.6, (70, 70, 230))): img[(alc > 0) & (larg < lim)] = cor
            img[mov > 0] = (140, 120, 100); img[par > 0] = (15, 15, 15); img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
            for a, b in zip(pr, pr[1:]): cv2.line(img, (a[0] * 2, a[1] * 2), (b[0] * 2, b[1] * 2), (200, 120, 0), 1, cv2.LINE_AA)
            k = 0
            for i in range(1, n):
                m_ = (ls == i); dentro = m_ & (alc > 0)
                if dentro.sum() * CEL * CEL < 2.5: continue
                k += 1; dw = cv2.distanceTransform(m_.astype(np.uint8), cv2.DIST_L2, 5) * CEL; jj, ii = np.nonzero(dentro); (cx_, cz_), (a, b), _g = cv2.minAreaRect(np.stack([ii, jj], 1).astype(np.float32)); a, b = sorted((a * CEL, b * CEL)); arr = (m_ & ~(dt < 0)).sum() * CEL * CEL
                tj = np.clip(((jj * CEL + z0 - d["z0"]) / PASSO_TETO).astype(int), 0, teto.shape[0] - 1); ti = np.clip(((ii * CEL + x0 - d["x0"]) / PASSO_TETO).astype(int), 0, teto.shape[1] - 1); hs = teto[tj, ti]; hh = float(np.median(hs)); L = larg[dentro]; tot = dentro.sum() * CEL * CEL
                j, i_ = np.unravel_index(np.where(dentro, dw, 0).argmax(), dw.shape); circ = 2 * dw[j, i_]; X, Z = i_ * CEL + x0, j * CEL + z0
                linhas.append(f"| {f} | {nome} | {k} | {X:.1f}, {Z:.1f} | {a:.1f} x {b:.1f} | {circ:.1f} | {np.median(L):.1f} | {'ceu' if hh > 20 else f'{hh:.1f}'} | {tot:.0f} | {100 * (L < 1.6).mean():.0f}% | {100 * (L < 2.6).mean():.0f}% |")
                t_ = f"{k}: {a:.1f}x{b:.1f}"; cv2.putText(img, t_, (max(2, i_ * 2 - 34), j * 2), cv2.FONT_HERSHEY_SIMPLEX, .42, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(img, t_, (max(2, i_ * 2 - 34), j * 2), cv2.FONT_HERSHEY_SIMPLEX, .42, (255, 255, 255), 1, cv2.LINE_AA)
            jj, ii = np.nonzero(alc)
            if len(jj): img = img[max(0, jj.min() - 15) * 2:(jj.max() + 15) * 2, max(0, ii.min() - 15) * 2:(ii.max() + 15) * 2]
            cv2.line(img, (8, 12), (8 + int(5 / CEL * 2), 12), (255, 255, 255), 2); cv2.putText(img, "5 m", (12, 28), cv2.FONT_HERSHEY_SIMPLEX, .45, (255, 255, 255), 1, cv2.LINE_AA); cv2.imwrite(f"{pasta}/planta_{f}_{nome}.png", img)
    t = "| fase | andar | n | meio (x, z) | medida m | maior circulo entre paredes | largura livre tipica | pe-direito | chao livre m2 | abaixo de 1,6 m | abaixo de 2,6 m |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n" + "\n".join(linhas); open(f"{pasta}/medidas.md", "w", encoding="utf-8").write(t + "\n"); print(t)
if __name__ == "__main__": main()
