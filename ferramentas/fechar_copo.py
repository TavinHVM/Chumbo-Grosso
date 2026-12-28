"""O vidro do copo da interface vinha transparente demais e o fundo parecia recorte de PNG: fecha o vidro, tira o chuvisco e acerta a base."""
import cv2, numpy as np, glob
for f in sorted(glob.glob("assets/interface/copo_*.png")):
    i = cv2.imread(f, -1); a = i[..., 3].astype(np.float32) / 255; c = i[..., :3].astype(np.float32); m = (a > .06).astype(np.uint8); ct, _ = cv2.findContours(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); s = np.zeros_like(m); cv2.drawContours(s, [cv2.convexHull(max(ct, key=cv2.contourArea))], -1, 1, -1); s = cv2.GaussianBlur(s.astype(np.float32), (0, 0), .8)
    c = cv2.bilateralFilter(c, 5, 38, 2.2); c = np.where(s[..., None] > 0, c, i[..., :3]); y = np.linspace(0, 1, len(i))[:, None]; x = np.linspace(-1, 1, i.shape[1])[None]
    base = np.clip((y - .815) * 26, 0, 1); borda = np.clip(np.abs(x) * 1.25, 0, 1) ** 3; fundo = np.dstack([30 + 40 * borda + 46 * base * (1 - np.abs(x)), 27 + 36 * borda + 44 * base * (1 - np.abs(x)), 24 + 32 * borda + 40 * base * (1 - np.abs(x))]); piso = (.42 + .14 * borda + .52 * base) * s
    liq = (a > .5) & (y > .3); piso = np.maximum(piso, np.where(liq, s, 0)); A = np.maximum(a, piso); rgb = c * a[..., None] + fundo * (1 - a[..., None]); cv2.imwrite(f, np.dstack([np.clip(rgb, 0, 255), np.clip(A, 0, 1) * 255]).astype(np.uint8))
