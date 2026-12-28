"""Folhagem recortada e janelas dos predios do fundo."""
import cairocffi as c, numpy as np, cv2, math, os
S = os.path.dirname(os.path.abspath(__file__)) + "/../assets/cenario/tex/"; r = np.random.default_rng(3)
N = 512; s = c.ImageSurface(c.FORMAT_ARGB32, N, N); g = c.Context(s)
def folha(x, y, a, L, cor):
    g.save(); g.translate(x, y); g.rotate(a); g.move_to(0, 0); g.curve_to(L * .3, -L * .3, L * .75, -L * .22, L, 0); g.curve_to(L * .75, L * .22, L * .3, L * .3, 0, 0); g.set_source_rgb(*cor); g.fill(); g.move_to(0, 0); g.line_to(L * .95, 0); g.set_source_rgb(*[q * 1.5 for q in cor]); g.set_line_width(1.6); g.stroke(); g.restore()
for k in range(9):
    a = k * 2 * math.pi / 9 + r.random() * .4; x = y = N / 2
    for i in range(9):
        a += r.normal(0, .16); nx, ny = x + 25 * math.cos(a), y + 25 * math.sin(a); g.move_to(x, y); g.line_to(nx, ny); g.set_source_rgb(.13, .1, .06); g.set_line_width(4 - i * .35); g.stroke(); x, y = nx, ny
        for l in (-1, 1): t = .7 + .5 * r.random(); folha(x, y, a + l * (.75 + .3 * r.random()), 46 + 16 * r.random(), (.16 * t, .22 * t, .1 * t))
    folha(x, y, a, 50, (.17, .23, .1))
im = np.ndarray((N, N, 4), np.uint8, bytes(s.get_data())).copy(); al = im[..., 3:4].astype(np.float32) / 255; cor = np.where(al > 0, im[..., :3] / np.maximum(al, .01), 0); bor = cv2.blur(cor.astype(np.float32) * al, (41, 41)) / np.maximum(cv2.blur(np.repeat(al, 3, 2), (41, 41)), .01)
cor = np.where(al > .02, cor, bor); cv2.imwrite(S + "folhagem.png", np.dstack([np.clip(cor, 0, 255), im[..., 3]]).astype(np.uint8))
# fachada de predio: 18 m x 36 m por repeticao, 12 andares
W, H = 768, 1536; p = np.zeros((H, W, 3), np.float32); p[:] = (.028, .022, .018); an = H // 12; cols = 9; cw = W / cols
for a in range(12):
    p[a * an:a * an + 10] = (.045, .038, .033)
    for k in range(cols):
        x0, x1 = int(k * cw + cw * .2), int(k * cw + cw * .82); y0, y1 = a * an + 34, a * an + 104; t = r.random()
        if k % 3 == 1: p[y0 + 40:y1 + 14, int(k * cw + 4):int(k * cw + cw - 4)] = (.05, .043, .038)
        cor = np.array([(.35, .6, .85), (.5, .72, .8), (.85, .8, .7), (.25, .42, .62)][r.integers(4)]) * (.35 + .75 * r.random()) if t < .17 else np.array([.05, .042, .036]) * (.5 + r.random())
        p[y0:y1, x0:x1] = cor
        if t < .17: p[y0:y0 + int(8 + r.random() * 34), x0:x1] *= .55; p[y0:y1, (x0 + x1) // 2 - 1:(x0 + x1) // 2 + 1] *= .25
cv2.imwrite(S + "predio.jpg", (np.clip(cv2.GaussianBlur(p, (0, 0), .8), 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
