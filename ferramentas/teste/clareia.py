"""Folha clareada pra julgar modelo: python clareia.py saida colunas largura fotos..."""
import sys, cv2, numpy as np
s, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [cv2.imread(f) for f in sys.argv[4:]]; I = [cv2.resize(i, (w, int(i.shape[0] * w / i.shape[1])), interpolation=cv2.INTER_AREA) for i in I]; h = I[0].shape[0]; o = np.zeros(((len(I) + c - 1) // c * h, c * w, 3), np.uint8)
for k, i in enumerate(I): o[k // c * h:k // c * h + h, k % c * w:k % c * w + w] = (255 * np.clip(i[:h] / 255. * 1.25, 0, 1) ** .55).astype(np.uint8)
cv2.imwrite(s, o, [1, 86]); print(o.shape)
