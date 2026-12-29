"""Barra da manga do sobretudo do Guto: a divisa entre couro e punho seguia os triangulos e saia em dentes. Aqui o couro desce ate o fim da manga, com costura dupla.
Uso: python manga_sobretudo.py <pasta assets/gente/tex>     (roda uma vez so, em cima da textura que sai do gente_real.py; a do repositorio ja esta feita)"""
import sys, cv2, numpy as np
def barra(arq, tipo, q):
    im = cv2.imread(arq).astype(np.float32); k = len(im) / 2048; o = im.copy(); y0, y1 = int(1612 * k), int(1674 * k)
    for x0, x1 in ((88, 506), (1540, 1960)):
        x0, x1 = int(x0 * k), int(x1 * k); y = np.arange(y0 - int(10 * k), y1); novo = im[2 * y[0] - y - 1][:, x0:x1].copy()
        if tipo == "n": novo[..., 1] = 255 - novo[..., 1]      # relevo espelhado na vertical
        a = np.clip((y - y[0]) / (10 * k), 0, 1)[:, None, None]; o[y[0]:y1, x0:x1] = o[y[0]:y1, x0:x1] * (1 - a) + novo * a
        for yy in (1640, 1646):
            c = int(yy * k); d = max(1, int(k))
            if tipo == "c":
                o[c - int(2 * k):c + max(1, int(2 * k)), x0:x1] *= .62
                for x in range(x0, x1, max(2, int(9 * k))): p = np.s_[c - d:c + d, x:x + max(1, int(5 * k))]; o[p] = o[p] * .4 + np.array([52, 66, 80]) * .6
            if tipo == "n": o[c - int(3 * k):c, x0:x1, 1] -= 34; o[c:c + int(3 * k), x0:x1, 1] += 34
        if tipo == "c": o[int(1662 * k):y1, x0:x1] *= 1.28; o[int(1655 * k):int(1661 * k), x0:x1] *= .80
    cv2.imwrite(arq, np.clip(o, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])
if __name__ == "__main__":
    t = sys.argv[1] + "/corpo_heroi"; barra(t + ".jpg", "c", 94); barra(t + "_n.jpg", "n", 93); barra(t + "_r.jpg", "r", 93)
