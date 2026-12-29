"""Tira do rosto a barba que e do modelo original e nao da pessoa, apaga risco de oculos e de mecha que sobrou da foto e deixa o couro cabeludo fosco.
Uso: python limpa_rosto.py <pasta assets/gente> <nome>...     (roda sempre em cima da textura original guardada; nada disso vai pro repositorio)"""
import sys, numpy as np, cv2
P_ = lambda L, n: np.int32(np.array(L) * n)
# o que e da pessoa e fica: bigode, queixo, cavanhaque (u, v da folha). barba = quanto da barba de baixo do queixo continua
QUEM = {
 "heroi": dict(fica=[[(.425, .352), (.575, .352), (.585, .405), (.545, .425), (.52, .47), (.48, .47), (.455, .425), (.415, .405)]], barba=0., risco=1, tom=(1.12, 1.03, .95)),
 "quintela": dict(fica=[], barba=0., risco=0, tom=(1.06, .985, .92)),
 "cido": dict(fica=[[(.40, .350), (.60, .350), (.60, .42), (.57, .47), (.545, .515), (.455, .515), (.43, .47), (.40, .42)]], barba=.22, risco=0),
}
def le(a): return cv2.cvtColor(cv2.imread(a), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
def grava(a, im, q=95): cv2.imwrite(a, cv2.cvtColor((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, q])
def poli(L, n, s): m = np.zeros((n, n), np.uint8); cv2.fillPoly(m, [P_(L, n)], 255); return cv2.GaussianBlur(m, (0, 0), s).astype(np.float32) / 255
def media(im, w, s, n):
    k = 4; g = lambda a: cv2.resize(cv2.GaussianBlur(cv2.resize(a, (n // k, n // k), interpolation=cv2.INTER_AREA), (0, 0), s / k), (n, n), interpolation=cv2.INTER_LINEAR); return g(im * w[..., None]) / np.maximum(g(w), 1e-4)[..., None], g(w)
def limpa(pasta, nome):
    c = QUEM[nome]; f = f"{pasta}/tex/cabeca_{nome}"; im = le(f + ".jpg"); n = len(im); L = im @ np.array([.3, .59, .11], np.float32); r = np.random.default_rng(3)
    zona = poli([(.262, .30), (.738, .30), (.735, .40), (.725, .50), (.66, .61), (.34, .61), (.275, .50), (.265, .40)], n, n / 260); uu = np.linspace(0, 1, n, dtype=np.float32)[None]; vv0 = np.linspace(0, 1, n, dtype=np.float32)[:, None]; lado = np.clip((np.abs(uu - .5) - .15) / .05, 0, 1); zona *= 1 - lado * (1 - np.clip((vv0 - .285) / .075, 0, 1)) ** 1.0; rosto = poli([(.33, .20), (.67, .20), (.70, .34), (.66, .44), (.34, .44), (.30, .34)], n, 4)
    ref = float(np.median(L[(rosto > .5) & (L > .12)])); limpo = np.clip((L / ref - .70) * 5, 0, 1); limpo *= 1 - poli([(.36, .24), (.64, .24), (.64, .31), (.36, .31)], n, 6); limpo = cv2.erode(limpo, np.ones((n // 250, n // 250), np.uint8))
    # pele de verdade em volta, do perto pro longe
    A, wa = media(im, limpo, n / 40, n); B, wb = media(im, limpo, n / 12, n); C, _ = media(im, limpo * rosto, n / 5, n); q = np.clip(wa * 6, 0, 1)[..., None]; z = np.clip(wb * 5, 0, 1)[..., None]; pele = (A * q + B * (1 - q)) * z + C * (1 - z); pele = cv2.GaussianBlur(pele, (0, 0), n / 90)
    # embaixo do queixo a pele e um pouco mais escura; poro e mancha pra nao virar plastico
    v = np.linspace(0, 1, n, dtype=np.float32)[:, None]; pele = pele * (1 - .10 * np.clip((v - .46) / .08, 0, 1))[..., None]; ru = lambda s: cv2.GaussianBlur(r.normal(size=(n, n)).astype(np.float32), (0, 0), s) * s * 3.5; poro = 1 + .030 * ru(1.1) + .022 * ru(3.) + .020 * ru(n / 110); pele = pele * np.clip(poro, .85, 1.15)[..., None]
    fica = np.zeros((n, n), np.float32)
    for p in c["fica"]: fica = np.maximum(fica, poli(p, n, n / 110))
    Lp = pele @ np.array([.3, .59, .11], np.float32); M = np.clip((1 - cv2.GaussianBlur(L, (0, 0), 1.5) / np.maximum(Lp, .02) - .05) * 6, 0, 1); M = cv2.GaussianBlur(cv2.dilate(M, np.ones((n // 170, n // 170), np.uint8)), (0, 0), n / 340) * zona * (1 - fica)
    boca = poli([(.435, .392), (.565, .392), (.555, .432), (.445, .432)], n, n / 200); M *= 1 - boca
    if c["barba"]: M *= 1 - c["barba"] * poli([(.42, .47), (.58, .47), (.62, .53), (.5, .58), (.38, .53)], n, n / 60)
    som = im * (1 - M[..., None]) + pele * M[..., None]
    # sombra de barba feita, bem de leve, em quem tem barba
    az = zona * (1 - fica) * np.clip((v - .36) / .10, 0, 1) * M; som *= (1 - az[..., None] * np.array([.055, .035, .015], np.float32))
    if c["risco"]:
        g8 = (np.clip(som, 0, 1) * 255).astype(np.uint8); bh = cv2.morphologyEx(cv2.cvtColor(g8, cv2.COLOR_RGB2GRAY), cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n // 85, n // 85))).astype(np.float32); area = np.maximum(poli([(.375, .150), (.625, .150), (.635, .232), (.545, .236), (.50, .262), (.455, .236), (.365, .232)], n, 2), np.maximum(poli([(.365, .300), (.47, .296), (.47, .345), (.365, .345)], n, 2), poli([(.53, .296), (.635, .300), (.635, .345), (.53, .345)], n, 2)))
        # testa: refaz a pele por cima de tudo, sem mecha nem sombra de mecha
        lt = cv2.GaussianBlur(cv2.resize(cv2.medianBlur((np.clip(som @ np.array([.3, .59, .11], np.float32), 0, 1) * 255).astype(np.uint8)[::4, ::4], 31), (n, n)).astype(np.float32) / 255, (0, 0), n / 120); te = poli([(.345, .16), (.655, .16), (.668, .216), (.60, .222), (.54, .232), (.50, .246), (.46, .232), (.40, .222), (.332, .216)], n, n / 75) * np.clip((lt / ref - .55) * 4, 0, 1); w = np.clip((som @ np.array([.3, .59, .11], np.float32) / ref - .86) * 9, 0, 1) * (te > .2); fl, _ = media(som, w, n / 14, n); som = som * (1 - te[..., None]) + fl * np.clip(poro, .85, 1.15)[..., None] * te[..., None]
        g8 = (np.clip(som, 0, 1) * 255).astype(np.uint8); area = area * (te < .15)
        area = np.maximum(area, poli([(.47, .262), (.53, .262), (.53, .30), (.47, .30)], n, 2)); area = area * (cv2.resize(cv2.medianBlur(cv2.resize(cv2.cvtColor(g8, cv2.COLOR_RGB2GRAY), (n // 4, n // 4), interpolation=cv2.INTER_AREA), 41), (n, n)).astype(np.float32) / 255 > .80 * ref); mk = ((bh > 6) & (area > .5)).astype(np.uint8); mk = cv2.dilate(mk, np.ones((n // 340, n // 340), np.uint8)); print(nome, "riscos", int(mk.sum())); g8 = cv2.inpaint(g8, mk, n // 200, cv2.INPAINT_TELEA); som = som * (1 - mk[..., None]) + g8.astype(np.float32) / 255 * mk[..., None] * np.clip(1 + .03 * ru(1.2), .9, 1.1)[..., None]
    if "tom" in c: pk = np.clip((som @ np.array([.3, .59, .11], np.float32) / ref - .35) * 3, 0, 1) * (np.linspace(0, 1, n)[:, None] < .70); som = som * (1 + (np.array(c["tom"], np.float32) - 1) * pk[..., None])
    if nome == "heroi": fo = cv2.GaussianBlur(fica, (0, 0), n / 200)[..., None] * (1 - poli([(.44, .385), (.56, .385), (.55, .43), (.45, .43)], n, n / 260))[..., None]; Lq = (som @ np.array([.3, .59, .11], np.float32))[..., None]; som = som * (1 - fo * np.clip((.80 - Lq / ref) * 1.9, 0, .72))
    grava(f + ".jpg", som); nn = le(f + "_n.jpg"); k = cv2.resize(M, (nn.shape[1], nn.shape[0]))[..., None] * .75; grava(f + "_n.jpg", nn * (1 - k) + np.array([.5, .5, 1], np.float32) * k, 94)
    orm = le(f + "_r.jpg"); m = cv2.resize(M, (orm.shape[1], orm.shape[0])); cab = np.clip((.075 - cv2.resize(som.mean(2), (orm.shape[1], orm.shape[0]))) * 40, 0, 1); vv = np.linspace(0, 1, orm.shape[0])[:, None]; cab = cab * (vv < .46); orm[..., 1] = orm[..., 1] * (1 - m) + .52 * m; orm[..., 1] = np.maximum(orm[..., 1], cab); orm[..., 0] = orm[..., 0] * (1 - m) + 1 * m; orm[..., 0] *= 1 - .7 * cab; grava(f + "_r.jpg", orm, 92); print(nome, "barba tirada em", round(float((M > .5).mean() * 100), 1), "% da folha, pele", ref)
def celine(pasta, nome="celine"):
    """tira a sombra do cabelo antigo da testa e do lado, iguala a luz da pele, esquenta o tom e escurece a iris"""
    f = f"{pasta}/tex/cabeca_{nome}"; im = le(f + ".jpg"); n = len(im); K = np.array([.3, .59, .11], np.float32); L = im @ K; r = np.random.default_rng(6); ru = lambda s: cv2.GaussianBlur(r.normal(size=(n, n)).astype(np.float32), (0, 0), s) * s * 3.5
    rosto = poli([(.36, .16), (.64, .16), (.66, .30), (.63, .42), (.55, .475), (.45, .475), (.37, .42), (.34, .30)], n, n / 90); ref = float(np.median(L[(rosto > .8) & (L > .3)])); print(nome, "pele", ref)
    # testa e temporas
    te = poli([(.325, .135), (.40, .125), (.60, .125), (.655, .140), (.66, .225), (.60, .232), (.53, .245), (.47, .245), (.40, .235), (.335, .30), (.300, .37), (.262, .43), (.262, .33), (.305, .24)], n, n / 80); w = np.clip((L / ref - .84) * 9, 0, 1); fl, wa = media(im, w, n / 10, n); fl = fl * np.clip(1 + .025 * ru(1.2) + .02 * ru(3.5), .88, 1.12)[..., None]; pel = np.clip((L / ref - .25) * 4, 0, 1); te = te * cv2.GaussianBlur(pel, (0, 0), 3) * np.clip(wa * 9, 0, 1); som = im * (1 - te[..., None]) + fl * te[..., None]
    # luz larga do rosto e do pescoco
    z = poli([(.26, .13), (.72, .13), (.70, .42), (.90, .50), (.92, .60), (.62, .77), (.38, .77), (.08, .60), (.10, .50), (.28, .42)], n, n / 50); Ls = som @ K; w = np.clip((Ls / ref - .45) * 5, 0, 1); lo, wb = media(som, w, n / 16, n); g = np.clip(ref * .97 / np.maximum(lo @ K, .05), .8, 1.7) ** .72; g = 1 + (g - 1) * z * np.clip(wb * 4, 0, 1); som = som * g[..., None]
    pele = np.clip((som @ K / ref - .35) * 3, 0, 1) * (np.linspace(0, 1, n)[:, None] < .80); boca = poli([(.43, .372), (.57, .372), (.565, .435), (.435, .435)], n, n / 120); t = np.array([1.03, .970, .895], np.float32); som = som * (1 + (t - 1) * (pele * (1 - boca * .8))[..., None])
    # iris castanho escura
    c = np.array([.268, .932]) * n; yy, xx = np.mgrid[0:n, 0:n]; d = np.hypot(xx - c[0], yy - c[1]) / n; ir = np.clip((.0195 - d) / .003, 0, 1) * np.clip(1.6 - (som @ K) / .55, 0, 1); som = som * (1 - ir[..., None] * .93) + (som @ K)[..., None] * np.array([.42, .24, .14], np.float32) * (ir * .93)[..., None] * .62
    grava(f + ".jpg", som)
if __name__ == "__main__":
    for q in sys.argv[2:]: celine(sys.argv[1]) if q == "celine" else limpa(sys.argv[1], q)
