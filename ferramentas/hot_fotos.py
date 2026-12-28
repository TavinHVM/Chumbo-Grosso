"""Monta a folha das fotos do Guto (parede do 34) a partir de imagens do proprio jogo: grao, preto e branco, desfoque de lente longa.
Uso: python3 hot_fotos.py <pasta com h_g1.png ... h_g8.png>"""
import sys, os, cv2, numpy as np
P = sys.argv[1]; S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "cenario", "tex", "fotos.jpg"); r = np.random.default_rng(4); W, H = 384, 288; L = []
for i in range(8):
    a = cv2.imread(f"{P}/h_g{i + 1}.png"); h, w = a.shape[:2]; q = min(w, int(h * 4 / 3)); a = a[:, (w - q) // 2:(w + q) // 2]; a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA); g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    lo, hi = np.percentile(g, 2), np.percentile(g, 98.5); g = np.clip((g - lo) / max(hi - lo, .02), 0, 1) ** .62
    if i in (5, 7):   # a lapide e a flor
        cx, cy = int(W * .36), int(H * .93); [(cv2.rectangle(g, (int(cx + d - 24 * s), int(cy + e - 30 * s)), (int(cx + d + 24 * s), int(cy + e)), t, -1), cv2.rectangle(g, (int(cx + d - 4 * s), int(cy + e - 92 * s)), (int(cx + d + 4 * s), int(cy + e - 30 * s)), t, -1), cv2.rectangle(g, (int(cx + d - 20 * s), int(cy + e - 76 * s)), (int(cx + d + 20 * s), int(cy + e - 68 * s)), t, -1)) for d, e, s, t in ((-70, -46, .5, .2), (190, -40, .55, .24), (120, -52, .4, .16), (0, 0, 1.15, .5))]; [cv2.circle(g, (cx - 16 + 8 * k, cy - 36 - 5 * (k % 2)), 6, .95, -1) for k in range(5)]; g = cv2.GaussianBlur(g, (3, 3), 0)
    g = cv2.GaussianBlur(g, (0, 0), .8) + r.normal(0, .06, g.shape); y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; g *= 1 - .35 * (x * x + y * y) / 2; g = .06 + .8 * np.clip(g, 0, 1); c = np.dstack([g * .86, g * .95, g]); b = 9; q = np.ones((H, W, 3)) * [.72, .8, .84]; q[b:-b, b:-b] = c[b:-b, b:-b]; L.append(q)
cv2.imwrite(S, (np.vstack([np.hstack(L[:4]), np.hstack(L[4:])]) * 255).astype(np.uint8), [1, 90]); print("ok")
