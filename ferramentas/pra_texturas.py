"""grama pisada, sem emenda. Uso: python3 pra_texturas.py"""
import numpy as np, cv2, os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "texturas"); r = np.random.default_rng(9); N = 1024
H = np.zeros((N * 2, N * 2), np.uint8); C = np.zeros((N * 2, N * 2, 3), np.uint8); C[:] = (22, 30, 34)
for k in range(52000):
    x, y = r.integers(0, N, 2); a = r.normal(1.57, .75) if r.random() < .75 else r.random() * 6.28; L = r.integers(10, 34); d = np.array([np.cos(a), np.sin(a)]) * L; t = k / 52000; v = .35 + .65 * t; seco = r.random() < .22; c = np.array((44, 84, 86) if seco else (34, 78, 50)) * v * (.75 + .5 * r.random())
    for ox in (0, N):
        for oy in (0, N): p = (int(x + ox - N * .5), int(y + oy - N * .5)); q = (int(p[0] + d[0]), int(p[1] - d[1])); cv2.line(C, p, q, tuple(map(float, c)), 2, cv2.LINE_AA); cv2.line(H, p, q, float(255 * v), 2, cv2.LINE_AA)
C = C[N // 2:N // 2 + N, N // 2:N // 2 + N].astype(np.float32); H = H[N // 2:N // 2 + N, N // 2:N // 2 + N].astype(np.float32) / 255
B = np.zeros((N, N), np.float32)
for f in (2, 3, 5): y, x = np.mgrid[0:1:N * 1j, 0:1:N * 1j]; B += np.sin(6.283 * (f * x + r.random())) * np.sin(6.283 * (f * y + r.random())) / f
C *= (1 + .22 * B)[..., None]; C = C * 1.9; h = cv2.GaussianBlur(H, (0, 0), .8); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 2.2; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 2.2; n = np.dstack([np.ones_like(h), gy, -gx]); n /= np.linalg.norm(n, axis=2, keepdims=True)
cv2.imwrite(S + "/grama.jpg", np.clip(C, 0, 255), [1, 88]); cv2.imwrite(S + "/grama_n.jpg", (n * .5 + .5) * 255, [1, 88]); cv2.imwrite(S + "/grama_r.jpg", np.clip(235 - 40 * H, 0, 255), [1, 85]); print("ok")
