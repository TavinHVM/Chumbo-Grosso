"""Pichacao feita de traco de spray, nao de fonte: cada letra e um caminho riscado na mao, com pressao, respingo e escorrido.
faz(texto, jeito, cor) grava assets/cenario/tex/pixo_<nome>.png e devolve (nome, proporcao largura/altura). jeito: "reto" (alto, anguloso, de tag) ou "mao" (frase escrita correndo)"""
import os, re, unicodedata, zlib
import numpy as np, cv2
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cenario", "tex")
# letra: tracos em caixa de 1 x 2 (y pra baixo). Varias tem perna sobrando, como quem risca com pressa
L = {
 "A": ["0,2 .45,0 .95,2", ".12,1.3 .9,1.15"], "B": [".1,2 .12,0 .8,.25 .75,.8 .12,1 .95,1.35 .85,1.85 .1,2"], "C": [".95,.2 .3,.05 .05,.9 .2,1.85 1,1.75"], "D": [".1,0 .12,2 .95,1.3 .85,.4 .05,.05"],
 "E": [".95,.05 .1,.1 .12,1.95 1,1.9", ".1,1 .75,.92"], "F": [".95,.05 .1,.1 .1,2.2", ".1,1 .7,.92"], "G": [".95,.25 .4,0 .05,.9 .25,1.9 .9,1.75 .9,1.05 .5,1.08"], "H": [".1,0 .08,2", ".9,0 .95,2.15", ".08,1.1 .92,.95"],
 "I": [".5,0 .48,2"], "J": [".75,0 .75,1.7 .4,2 .05,1.6"], "K": [".12,0 .1,2", ".95,.05 .12,1.05 1,2.1"], "L": [".12,0 .1,1.95 1,1.88"], "M": ["0,2 .15,0 .5,1.1 .85,0 1,2.1"], "N": [".05,2 .1,0 .9,2 .95,-.1"],
 "O": [".5,0 .05,.7 .15,1.7 .6,2 .98,1.2 .85,.3 .45,.02"], "P": [".1,2.2 .12,.05 .9,.3 .85,.9 .1,1.1"], "Q": [".5,0 .05,.7 .15,1.7 .6,2 .98,1.2 .85,.3 .45,.02", ".6,1.5 1.05,2.25"], "R": [".1,2 .12,.05 .9,.3 .8,.9 .12,1.05 1,2.1"],
 "S": [".95,.2 .4,0 .1,.45 .85,1.2 .75,1.8 .05,1.9"], "T": ["0,.08 1.05,0", ".52,.05 .5,2.1"], "U": [".08,0 .1,1.6 .5,2 .9,1.6 .95,-.05"], "V": [".02,0 .5,2.05 1,-.1"], "W": ["0,0 .25,2 .5,.9 .75,2 1.05,-.1"], "X": [".02,0 1,2.1", "1,0 0,2"],
 "Y": [".02,0 .5,1 1,-.05", ".5,1 .45,2.15"], "Z": [".02,.08 .98,.02 .02,1.95 1.05,1.88"], "?": [".1,.4 .5,0 .9,.4 .5,1 .5,1.45", ".5,1.85 .52,1.95"], "!": [".5,0 .48,1.4", ".5,1.85 .5,1.95"], ",": [".5,1.85 .35,2.3"], ".": [".5,1.92 .52,1.98"], "-": [".1,1.1 .9,1.05"],
 "0": [".5,0 .05,.7 .15,1.7 .6,2 .98,1.2 .85,.3 .45,.02"], "1": [".2,.4 .55,0 .52,2"], "2": [".1,.4 .5,0 .9,.4 .1,1.95 1,1.9"], "3": [".1,.15 .8,.1 .4,.85 .95,1.3 .6,1.95 .05,1.8"], "4": [".7,2 .72,0 .05,1.3 1,1.25"], "5": [".9,.05 .2,.08 .15,.85 .9,1.1 .75,1.8 .05,1.9"], "6": [".8,0 .1,1.1 .3,1.95 .9,1.6 .7,1 .1,1.2"], "7": [".05,.08 .95,.02 .4,2"], "8": [".5,1 .1,.4 .5,0 .9,.4 .5,1 .05,1.6 .5,2 .95,1.6 .5,1"], "9": [".9,.8 .3,.95 .1,.4 .6,0 .95,.5 .7,2"],
}
def curva(P, n=10):
    P = np.array(P, float); out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])
def faz(texto, jeito="mao", cor=(12, 12, 14), refaz=False):
    nome = "pixo_" + re.sub(r"[^a-z0-9]+", "_", unicodedata.normalize("NFD", texto.lower()).encode("ascii", "ignore").decode()).strip("_")[:28] + "_%03x" % (zlib.crc32(f"{texto}{jeito}{cor}".encode()) % 4096); arq = f"{TEX}/{nome}.png"
    rng = np.random.default_rng(zlib.crc32(texto.encode())); H = 340 if jeito == "reto" else 220; esc = H / 2.9; larg = {"reto": .62, "mao": .78}[jeito]; vao = {"reto": .22, "mao": .26}[jeito]; tr = []; linhas = texto.split("\n"); cam = 0; maxx = 0
    for li, linha in enumerate(linhas):
        x = .55; base = .42 + li * 2.75
        for ch in linha:
            if ch == " ": x += larg * .62; continue
            nfd = unicodedata.normalize("NFD", ch.upper()); g = L.get(nfd[0])
            if g is None: continue
            lw = larg * (.45 if nfd[0] in "I!,.1" else 1.18 if nfd[0] in "MW" else 1.) * rng.uniform(.9, 1.12); alt = rng.uniform(.93, 1.08); dy = rng.normal(0, .05) - .03 * np.sin(x * .7); inc = rng.normal(-.05 if jeito == "mao" else 0, .03)
            for t in g:
                p = np.array([[float(q) for q in c.split(",")] for c in t.split()]); p = p + rng.normal(0, .035, p.shape); p = np.stack([x + (p[:, 0] * lw) - inc * (p[:, 1] - 1), base + dy + p[:, 1] * alt], 1); tr.append(curva(p, 9) if jeito == "mao" else np.vstack([np.linspace(a, b, 12, endpoint=False) for a, b in zip(p, p[1:])] + [p[-1:]]))
            if "\u0327" in nfd: tr.append(curva([[x + lw * .5, base + 1.95], [x + lw * .62, base + 2.15], [x + lw * .4, base + 2.3]]))
            if "\u0303" in nfd: tr.append(curva([[x + .05, base - .12], [x + lw * .35, base - .25], [x + lw * .6, base - .12], [x + lw, base - .26]]))
            if "\u0301" in nfd: tr.append(np.linspace([x + lw * .45, base - .1], [x + lw * .85, base - .35], 8))
            if "\u0302" in nfd: tr.append(np.array([[x + lw * .2, base - .1], [x + lw * .5, base - .32], [x + lw * .8, base - .1]]))
            x += lw + vao * rng.uniform(.8, 1.25)
        maxx = max(maxx, x)
    if jeito == "reto": tr.append(np.linspace([.35, .42 + 2.32], [maxx - .1, .42 + 2.2 + rng.normal(0, .05)], 40)) if rng.random() < .6 else None      # risco embaixo da tag
    W = int((maxx + .55) * esc); HH = int((len(linhas) * 2.75 + .95) * esc); m = np.zeros((HH, W), np.float32); vel = np.zeros((HH, W), np.float32); r0 = .072 * esc if jeito == "mao" else .066 * esc
    for t in tr:
        q = t * esc; n = len(q); pres = np.interp(np.arange(n), [0, n * .12, n * .8, n - 1], [1.18, .95, .92, .72]) * rng.uniform(.9, 1.1)
        for i in range(n - 1):
            k = max(1, int(np.linalg.norm(q[i + 1] - q[i]) / 1.5))
            for j in range(k): p = q[i] + (q[i + 1] - q[i]) * j / k; cv2.circle(m, (int(p[0] * 16), int(p[1] * 16)), max(1, int(r0 * pres[i] * 16)), 1., -1, cv2.LINE_AA, 4)
        if rng.random() < (.42 if jeito == "mao" else .3):   # escorrido
            i = rng.integers(0, n); x, y = q[i]; d = rng.uniform(.3, 1.6) * esc * .8; w = r0 * rng.uniform(.18, .32)
            for j in range(int(d)): cv2.circle(m, (int((x + .6 * np.sin(j * .05)) * 16), int((y + j) * 16)), int(w * (1 - .35 * j / d) * 16) + 4, .95, -1, cv2.LINE_AA, 4)
            cv2.circle(m, (int(x * 16), int((y + d) * 16)), int(w * 1.35 * 16), .95, -1, cv2.LINE_AA, 4)
    nucleo = cv2.GaussianBlur(m, (0, 0), 1.3); halo = cv2.GaussianBlur(m, (0, 0), r0 * .9); nev = np.clip(halo * 1.15, 0, 1) ** 1.6
    pont = (rng.random((HH, W)) < nev * .42).astype(np.float32); pont = np.maximum(pont, (rng.random((HH, W)) < cv2.GaussianBlur(m, (0, 0), r0 * 2.6) * .035).astype(np.float32)); pont = cv2.GaussianBlur(cv2.dilate(pont, np.ones((2, 2))), (0, 0), .6)
    g1 = cv2.resize(rng.random((HH // 3 + 2, W // 3 + 2)).astype(np.float32), (W, HH)); g2 = cv2.resize(rng.random((HH // 28 + 2, W // 28 + 2)).astype(np.float32), (W, HH), interpolation=cv2.INTER_CUBIC)
    a = np.clip(np.maximum(nucleo * (.80 + .2 * g2), np.maximum(pont * .8, nev * .22)), 0, 1) * np.clip(.74 + .5 * g1, 0, 1) * np.clip(.7 + .55 * g2, 0, 1); im = np.zeros((HH, W, 4), np.uint8); im[..., :3] = np.array(cor[::-1]); im[..., 3] = (a * 255).astype(np.uint8); cv2.imwrite(arq, im); return nome, W / HH
CORES = {"preto": (14, 13, 16), "branco": (214, 210, 200), "vermelho": (138, 18, 16), "azul": (24, 40, 96), "prata": (150, 152, 156)}
if __name__ == "__main__":
    P = [faz("CADÊ O TREM?", "mao", CORES["branco"]), faz("caroço mata", "mao", CORES["preto"]), faz("ZÓIO 94", "reto", CORES["preto"]), faz("KBÇA", "reto", CORES["azul"]), faz("quem viu não fala", "mao", CORES["vermelho"])]; y = 0; f = np.full((1300, 1500, 3), 150, np.float32); f += np.random.default_rng(1).normal(0, 8, f.shape)
    for n, _ in P:
        i = cv2.imread(f"{TEX}/{n}.png", -1).astype(np.float32); s = 240 / i.shape[0]; i = cv2.resize(i, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)[:, :1480]; al = i[..., 3:] / 255; f[y:y + i.shape[0], :i.shape[1]] = f[y:y + i.shape[0], :i.shape[1]] * (1 - al) + i[..., :3] * al; y += 255; os.remove(f"{TEX}/{n}.png")
    cv2.imwrite("/tmp/pixo.png", f)
