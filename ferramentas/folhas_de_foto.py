"""Galho de folha de foto (ambientCG LeafSet022 e 024, CC0) pras arvores de rua. Uso: python folhas_de_foto.py <pasta com os clones>  -> assets/cenario/tex/folhagem.png"""
import sys, os, glob, math, numpy as np, cv2
F = sys.argv[1]; S = os.path.dirname(os.path.abspath(__file__)) + "/../assets/cenario/tex/"; r = np.random.default_rng(5); N = 1024; folhas = []
for n in ("LeafSet022", "LeafSet024"):
    c = cv2.imread(f"{F}/ambientcg-atlases/{n}/2K-JPG/{n}_2K-JPG_Color.jpg").astype(np.float32) / 255; a = cv2.imread(f"{F}/ambientcg-atlases/{n}/2K-JPG/{n}_2K-JPG_Opacity.jpg", 0).astype(np.float32) / 255
    k, lab, st, _ = cv2.connectedComponentsWithStats((a > .5).astype(np.uint8))
    for i in range(1, k):
        x, y, w, h, ar = st[i]
        if ar > 9000: folhas.append(np.dstack([c[y:y + h, x:x + w], a[y:y + h, x:x + w] * (lab[y:y + h, x:x + w] == i)]))
print("folhas", len(folhas)); tela = np.zeros((N, N, 4), np.float32)
def cola(f, x, y, ang, L, luz):
    """x, y = pe da folha; a folha da foto tem o pe embaixo"""
    h, w = f.shape[:2]; e = L / h; M = cv2.getRotationMatrix2D((w / 2, h * .98), 0, 1); a = ang + math.pi / 2; R = np.array([[e * math.cos(a), -e * math.sin(a)], [e * math.sin(a), e * math.cos(a)]]) @ np.diag([r.uniform(.6, 1.) * (1 if r.random() < .5 else -1), 1.]); t = np.array([x, y]) - R @ np.array([w / 2, h * .98]); M = np.hstack([R, t[:, None]])
    q = np.dstack([f[..., :3] * luz * f[..., 3:], f[..., 3]]); p = cv2.warpAffine(cv2.GaussianBlur(q, (0, 0), max(.1, .42 / e)), M, (N, N), flags=cv2.INTER_LINEAR); al = p[..., 3:]; tela[:] = tela * (1 - al) + p
for camada, luz in ((0, .42), (1, .66), (2, .95)):
    for b in range(8):
        a = b * 2 * math.pi / 8 + r.random() * .7 + camada * .35; x = y = N / 2; pts = [(x, y)]
        for i in range(12): a += r.normal(0, .13); x += 33 * math.cos(a); y += 33 * math.sin(a); pts.append((x, y))
        q = np.zeros((N, N), np.float32); [cv2.line(q, tuple(int(v * 8) for v in pts[i]), tuple(int(v * 8) for v in pts[i + 1]), 1., max(1, 7 - i // 2), cv2.LINE_AA, 3) for i in range(12)]; tela[:] = tela * (1 - q[..., None]) + np.dstack([q * .07, q * .10, q * .13, q]) * np.array([luz, luz, luz, 1.])
        for i, (px, py) in enumerate(pts[2:]):
            for l in (-1, 1):
                if r.random() < .93: cola(folhas[r.integers(len(folhas))], px, py, a + l * r.uniform(.45, 1.15), r.uniform(74, 118) * (1.1 - i * .035), luz * r.uniform(.7, 1.12))
        cola(folhas[r.integers(len(folhas))], *pts[-1], a, 92, luz)
al = tela[..., 3:]; cor = np.where(al > .02, tela[..., :3] / np.maximum(al, .02), 0); m = lambda v: cv2.blur(v, (61, 61)); borda = m((cor * al).astype(np.float32)) / np.maximum(m(np.repeat(al, 3, 2).astype(np.float32)), .01); cor = np.where(al > .3, cor, borda)
cor = cor ** 1.1 * np.array([.78, .88, .86]); cv2.imwrite(S + "folhagem.png", (np.clip(np.dstack([cor, al[..., 0]]), 0, 1) * 255).astype(np.uint8)); print("cobertura %.2f" % al.mean())
