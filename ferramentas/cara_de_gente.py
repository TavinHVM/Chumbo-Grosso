"""Tira a cara de manequim dos figurantes: sol na pele, barba por fazer, olheira, marca de espinha, cicatriz, sobrancelha, bigode e mullet em fio, corrente, oculos escuro e palito.
As cabecas da Rocketbox usam todas a mesma folha (olho, nariz e boca caem no mesmo u, v), entao os desenhos daqui servem pra qualquer uma.
Uso: python cara_de_gente.py <pasta com os originais> <pasta de saida> [nomes]      os originais sao os do commit de05f8b (git archive de05f8b assets/gente)
So mexe em gente inventada. Guto, Celine, Cido e Quintela tem ferramenta propria (limpa_rosto.py e penteado.py)."""
import sys, os, math, shutil
import numpy as np, cv2
from penteado import Glb, Tela, raizes, folha_curta, folha, curto, cranio, nrm, CEN, RAIO, transporte
PX = 2048
PRETO, CASTANHO, RUIVO, GRISALHO = (.030, .024, .021), (.060, .040, .028), (.10, .058, .034), (.36, .34, .32)
# pele = cor da bochecha depois do sol. barba = sombra da barba feita, 0 a 1. fio = cor do pelo
GENTE = {
 "capanga1": dict(barba=.30, fio=PRETO, espinha=.5, olheira=.4, suor=.7, sobr=.2, corrente=dict(cai=.150, r=.0026, lim=26)),
 "capanga2": dict(barba=.25, fio=PRETO, espinha=.6, olheira=.6, suor=.5, palito=1),
 "capanga3": dict(pele=(140, 91, 65), barba=.55, fio=CASTANHO, espinha=.7, olheira=.6, sol=1., sobr=.9, bigode="cheio", mullet=1),
 "capanga4": dict(barba=0, fio=PRETO, espinha=.4, olheira=.6, sol=.5, sobr=.5),
 "capanga5": dict(barba=.45, fio=PRETO, espinha=.3, olheira=.3, suor=.5, sobr=.3, oculos=1),
 "capanga6": dict(barba=.25, fio=PRETO, espinha=.6, olheira=.8, suor=.6, sobr=.2),
 "capanga7": dict(pele=(136, 88, 64), barba=.70, fio=CASTANHO, espinha=.6, olheira=.7, sol=1., ruga=.9, sobr=.7, bigode="ferradura", cicatriz=[(.592, .300), (.601, .325), (.598, .352), (.607, .378)]),
 "capanga8": dict(barba=.30, fio=CASTANHO, espinha=.8, olheira=.7, sol=.9, ruga=.7, sobr=.3, corrente=dict(cai=.135, r=.0030)),
 "capanga9": dict(pele=(139, 94, 69), barba=.75, fio=CASTANHO, espinha=1.3, olheira=.8, sol=.6, sobr=.6, bigode="fino"),
 "tamandua1": dict(pele=(142, 92, 69), barba=.45, fio=GRISALHO, espinha=.6, olheira=.7, sol=1.2, ruga=1., bigode="cheio"),
 "tamandua2": dict(barba=.30, fio=PRETO, espinha=.5, olheira=.5, suor=.8, sobr=.2),
 "tamandua3": dict(pele=(130, 86, 63), barba=.95, fio=CASTANHO, espinha=.6, olheira=.8, sol=1.2, ruga=.6, sobr=.6, suor=.6),
 "tamandua4": dict(pele=(121, 82, 61), barba=.50, fio=PRETO, espinha=.8, olheira=.4, sol=.8, sobr=.5, bigode="fino", suor=.6),
 "guarda": dict(pele=(138, 92, 70), barba=.35, fio=GRISALHO, espinha=.5, olheira=.8, sol=.8, ruga=1., bigode="cheio"),
 "guarda2": dict(pele=(133, 90, 67), barba=.60, fio=PRETO, espinha=.8, olheira=.4, sol=.5, sobr=.8, bigode="fino"),
 "trava2": dict(barba=.80, fio=CASTANHO, espinha=1.2, olheira=1.4, sobr=.2),
 "trava4": dict(espinha=.6, olheira=1.2, fio=CASTANHO, barba=0),
 "tonho": dict(pele=(150, 101, 78), barba=.55, fio=CASTANHO, espinha=.5, olheira=.6, sol=.8, ruga=.5, sobr=.3, suor=.7),
 "carimbo": dict(pele=(146, 98, 76), barba=.60, fio=CASTANHO, espinha=.5, olheira=.9, sol=.3, ruga=.4),
 "olimpio": dict(barba=.1, fio=GRISALHO, espinha=.4, olheira=.5, sol=.4, ruga=.6),
 "secretario": dict(barba=.20, fio=GRISALHO, espinha=.3, olheira=.6, sol=.4, ruga=.7),
}
le = lambda a: cv2.cvtColor(cv2.imread(a), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
def grava(a, im, q=94): cv2.imwrite(a, cv2.cvtColor((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, q])
vv, uu = np.mgrid[0:PX, 0:PX].astype(np.float32) / PX
def poli(L, s=0., esp=0):
    m = np.zeros((PX, PX), np.uint8); P = [np.int32(np.array(L) * PX)]
    cv2.fillPoly(m, P, 255) if not esp else cv2.polylines(m, P, False, 255, esp, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), s * PX).astype(np.float32) / 255 if s else m.astype(np.float32) / 255
esp_ = lambda L: [(1 - u, v) for u, v in L][::-1]
def curva(L, n=40):
    L = np.array(L, float); t = np.linspace(0, len(L) - 1, n); return np.stack([np.interp(t, range(len(L)), L[:, i]) for i in (0, 1)], 1)
def nuvem(r, f, o=4):
    h = np.zeros((PX, PX), np.float32); a = 1.; s = 0.
    for k in range(o): q = r.random((f * 2 ** k + 3,) * 2).astype(np.float32); h += a * cv2.resize(q, (PX, PX), interpolation=cv2.INTER_CUBIC); s += a; a *= .55
    return h / s
# folha do rosto
LABIO = [(.447, .411), (.468, .399), (.488, .3915), (.5, .394), (.512, .3915), (.532, .399), (.553, .411), (.535, .423), (.516, .4285), (.5, .4295), (.484, .4285), (.465, .423)]
FRENTE = [(.36, .20), (.64, .20), (.665, .30), (.65, .42), (.60, .52), (.5, .56), (.40, .52), (.35, .42), (.335, .30)]
BARBA = [(.338, .285), (.350, .305), (.366, .345), (.398, .392), (.424, .402), (.446, .378), (.476, .368), (.5, .372), (.524, .368), (.554, .378), (.576, .402), (.602, .392), (.634, .345), (.650, .305), (.662, .285), (.672, .36), (.660, .44), (.622, .515), (.560, .560), (.5, .572), (.440, .560), (.378, .515), (.340, .44), (.328, .36)]
SOBR = [(.392, .264), (.402, .2525), (.424, .2445), (.448, .2465), (.468, .2545), (.470, .264), (.450, .2585), (.424, .2555), (.404, .2605)]
BIGODE = {
 "cheio": [(.5, .372), (.476, .3655), (.456, .378), (.438, .400), (.432, .4185), (.444, .420), (.462, .4045), (.482, .3985), (.5, .4005)],
 "fino": [(.5, .3825), (.480, .3800), (.462, .388), (.446, .4035), (.450, .408), (.468, .398), (.486, .3915), (.5, .394)],
 "ferradura": [(.5, .374), (.476, .368), (.455, .380), (.434, .402), (.427, .43), (.424, .468), (.434, .472), (.4425, .44), (.448, .418), (.464, .404), (.482, .3985), (.5, .4005)]}
for k in BIGODE: BIGODE[k] = BIGODE[k] + esp_(BIGODE[k])

def cabelo():
    """onde nasce cabelo na folha: lados, nuca e topo ate a testa"""
    L = [(0, 0), (.36, 0), (.40, .06), (.385, .115), (.362, .165), (.350, .215), (.336, .262), (.322, .300), (.300, .318), (.285, .30), (.262, .33), (.20, .37), (0, .42)]; return np.clip(poli(L) + poli(esp_(L)) + poli([(.355, 0), (.645, 0), (.63, .105), (.585, .128), (.54, .138), (.5, .142), (.46, .138), (.415, .128), (.37, .105)]), 0, 1)
def riscos(r, D, n, comp, cor, larg=1, alfa=(.35, .8), fora=1., varia=.35):
    """fios curtos desenhados um a um, nascendo onde D manda"""
    A = np.zeros((PX, PX), np.float32); C = np.zeros((PX, PX, 3), np.float32); C[:] = cor; D = np.where(D > .03, D, 0); ys, xs = np.nonzero(D); w = D[ys, xs]; i = r.choice(len(ys), n, p=w / w.sum()); x, y = xs[i] + r.random(n), ys[i] + r.random(n)
    u, v = x / PX - .5, y / PX; dx = np.clip(u * 9 * fora, -1.4, 1.4) + r.normal(0, varia, n); dy = np.ones(n) + r.normal(0, varia * .5, n); q = np.hypot(dx, dy); L = r.uniform(*comp, n); x2, y2 = x + dx / q * L, y + dy / q * L; al = r.uniform(*alfa, n); f = 16
    for k in np.argsort(al):
        lum = float(r.lognormal(0, .28)); a, b = (int(x[k] * f), int(y[k] * f)), (int(x2[k] * f), int(y2[k] * f))
        cv2.line(A, a, b, float(al[k]), larg, cv2.LINE_AA, 4); cv2.line(C, a, b, tuple(float(c) * lum for c in cor), larg, cv2.LINE_AA, 4)
    return A, C

def pinta(nome, de, para, c):
    r = np.random.default_rng(sum(map(ord, nome)) * 7 + 3); a = f"{de}/tex/cabeca_{nome}"; b = f"{para}/tex/cabeca_{nome}"
    im = cv2.resize(le(a + ".jpg"), (PX, PX), interpolation=cv2.INTER_CUBIC); nn = cv2.resize(le(a + "_n.jpg"), (PX, PX), interpolation=cv2.INTER_CUBIC) * 2 - 1; orm = cv2.resize(le(a + "_r.jpg"), (1024, 1024), interpolation=cv2.INTER_CUBIC)
    im = np.clip(im + (im - cv2.GaussianBlur(im, (0, 0), 2.2)) * .55, 0, 1); orm[..., 0] = np.maximum(orm[..., 0], .30); alt = np.zeros((PX, PX), np.float32); bri = np.zeros((PX, PX), np.float32)
    boch = np.concatenate([im[int(.31 * PX):int(.35 * PX), int(x0 * PX):int((x0 + .045) * PX)].reshape(-1, 3) for x0 in (.385, .57)]).mean(0); lum = float(boch.mean())
    # pele: tudo que tem o tom da bochecha, menos olho, boca de dentro, bone e quepe
    lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB); lb = cv2.cvtColor(boch[None, None].astype(np.float32), cv2.COLOR_RGB2LAB)[0, 0]; dc = np.hypot(lab[..., 1] - lb[1], lab[..., 2] - lb[2]); pele = np.clip(1.6 - dc / 11, 0, 1) * np.clip((lab[..., 0] - lb[0] * .34) / (lb[0] * .22), 0, 1); pele *= 1 - np.clip((vv - .70) * 40, 0, 1); pele = cv2.GaussianBlur(pele, (0, 0), 4)
    rosto = poli(FRENTE, .02); razao = np.ones(3, np.float32)
    if "pele" in c:
        razao = np.array(c["pele"], np.float32) / 255 / boch; forte = (1 - np.clip((vv - .72) * 60, 0, 1))[..., None]      # o cabelo claro escurece junto, um pouco menos
        im = im * (1 + (razao - 1) * np.maximum(pele, .55 * (lab[..., 2] > 4))[..., None] * forte); boch = boch * razao; lum = float(boch.mean())
    P3 = pele[..., None]
    # sangue e sol: o rosto nunca tem uma cor so
    n1, n2 = nuvem(r, 7), nuvem(r, 26); im *= 1 + P3 * ((n1 - .5) * .30 + (n2 - .5) * .16)[..., None] * np.array([.7, 1., 1.15], np.float32)
    verm = poli([(.476, .30), (.524, .30), (.532, .352), (.468, .352)], .010) * .9 + .6 * sum(poli([(x - .034, .315), (x + .034, .315), (x + .03, .352), (x - .03, .352)], .016) for x in (.408, .592)) + .4 * poli([(.43, .18), (.57, .18), (.56, .225), (.44, .225)], .02)
    im *= 1 + (verm * (.30 + .55 * c.get("sol", .3)) * pele)[..., None] * np.array([.05, -.13, -.17], np.float32)
    if c.get("sol", 0):
        man = np.zeros((PX, PX), np.float32)
        for _ in range(int(150 * c["sol"])): cv2.circle(man, (int(r.uniform(.35, .65) * PX), int(r.uniform(.17, .47) * PX)), int(r.integers(2, 7)), float(r.uniform(.15, .6)), -1, cv2.LINE_AA)
        im *= 1 - (cv2.GaussianBlur(man, (0, 0), 1.7) * pele * rosto)[..., None] * np.array([.30, .42, .48], np.float32)
    # poro e marca de espinha
    por = r.random((PX, PX)).astype(np.float32); por = cv2.GaussianBlur((por > .986).astype(np.float32), (0, 0), 1.25) * 6; alt -= por * .22 * pele * rosto; im *= 1 - (por * .055 * pele * rosto)[..., None]
    if c.get("espinha"):
        m = np.zeros((PX, PX), np.float32); f = np.zeros((PX, PX), np.float32)
        for _ in range(int(85 * c["espinha"])):
            s = r.choice((-1, 1)); x, y = int((.5 + s * r.uniform(.055, .15)) * PX), int(r.uniform(.30, .46) * PX); q = int(r.integers(3, 8)); cv2.ellipse(f, (x, y), (q, int(q * r.uniform(.6, 1.3))), float(r.uniform(0, 180)), 0, 360, float(r.uniform(.3, 1)), -1, cv2.LINE_AA)
            if r.random() < .22: cv2.circle(m, (x + 9, y - 6), int(r.integers(3, 6)), float(r.uniform(.3, .8)), -1, cv2.LINE_AA)
        f = cv2.GaussianBlur(f, (0, 0), 1.6) * pele; m = cv2.GaussianBlur(m, (0, 0), 2.2) * pele; alt -= f * 1.1; alt += m * 1.0; im *= 1 - f[..., None] * np.array([.10, .15, .16], np.float32); im *= 1 + m[..., None] * np.array([.10, -.24, -.24], np.float32)
    # olheira, bolsa e canto do olho
    ol = c.get("olheira", .5)
    for s in (0, 1):
        q = [(.400, .2935), (.418, .3015), (.440, .3035), (.462, .298), (.468, .306), (.448, .3165), (.424, .3155), (.404, .306)]; fu = curva([(.407, .3045), (.424, .3135), (.446, .3145), (.463, .3065)]); q, fu = (esp_(q), 1 - fu * [1, -1] + [0, -1]) if s else (q, fu); fu = np.stack([fu[:, 0], np.abs(fu[:, 1])], 1)
        im *= 1 - (poli(q, .0042) * .52 * ol)[..., None] * np.array([.42, .52, .44], np.float32); L = poli(fu, .0012, 2) * ol; alt -= L * 2.6; im *= 1 - (L * .55)[..., None] * np.array([.5, .6, .6], np.float32)
    # ruga: testa, pe de galinha, bigode chines
    ru = c.get("ruga", .25); T = [curva([(.425, y + .004), (.455, y - .002), (.5, y + .003), (.545, y - .002), (.575, y + .004)]) + r.normal(0, .0007, (40, 2)) for y in (.196, .2095, .2235)]
    F_ = [[(.4655, .353), (.449, .371), (.4385, .391), (.434, .410)], [(.388, .283), (.372, .278)], [(.388, .287), (.370, .290)], [(.390, .291), (.374, .301)], [(.4925, .236), (.4915, .252)]]
    for L, k in [(t, .75) for t in T] + [(x, 1.25 if i in (0, 5) else .7) for i, x in enumerate(F_ + [esp_(f) for f in F_])]:
        i_ = F_ + [esp_(f) for f in F_]; g = poli(curva(L), .0011, 2) * ru * k; alt -= g * 3.2; im *= 1 - (g * .60)[..., None] * np.array([.5, .62, .62], np.float32) * pele[..., None]
    # cicatriz: valeta clara com a beirada repuxada
    if "cicatriz" in c:
        L = curva(c["cicatriz"]) + np.stack([np.sin(np.linspace(0, 9, 40)) * .0006, np.zeros(40)], 1); g = poli(L, .0010, 5); h = poli(L, .0032, 9); alt += h * 2.4 - g * 5.; im = im * (1 - g[..., None] * .8) + g[..., None] * .8 * np.clip(boch * np.array([1.28, 1.16, 1.14], np.float32), 0, 1); im *= 1 - (np.clip(h - g, 0, 1) * .5)[..., None] * np.array([.1, .45, .42], np.float32); bri -= g * .12
        for t in (6, 13, 20, 27, 34): x, y = L[t]; q = poli([(x - .0058, y - .001), (x + .0058, y + .001)], .0007, 3); im *= 1 - (q * .5)[..., None] * np.array([.2, .5, .5], np.float32); alt -= q * 1.2
    # boca: cor de sangue, seca (a boca lisa refletia o ceu e ficava azul)
    la = poli(LABIO, .0024); gris = im.mean(2, keepdims=True); alvo = np.array([1.36, .84, .80], np.float32) if lum > .30 else np.array([1.26, .88, .84], np.float32); im = im * (1 - la[..., None] * .72) + la[..., None] * .72 * gris * alvo * (1.03 if lum > .30 else 1.12); ra = r.random((1, PX)).astype(np.float32); ra = cv2.GaussianBlur(np.repeat(ra, PX, 0), (0, 0), 1.6) - .5; alt += la * ra * 5; im *= 1 + (la * ra * .8)[..., None]
    # pelo
    fio = np.array(c["fio"], np.float32); D = poli(BARBA, .010) * (1 - poli([(u + (u - .5) * .16, v + (.004 if v > .41 else -.002)) for u, v in LABIO], .0035)); D *= .55 + .9 * nuvem(r, 22, 3); fino_ = c["fio"] is GRISALHO
    if c["barba"]:
        so = fio * .6 + np.array([.05, .055, .065], np.float32) if not fino_ else np.array([.30, .30, .31], np.float32); k = np.clip(D * c["barba"], 0, 1)[..., None]; im = im * (1 - k * .40) + k * .40 * (so * .5 + boch * .38)
        A, C = riscos(r, D, int(15000 * (.35 + c["barba"])), (3, 5 + 7 * c["barba"]), fio * (1.2 if not fino_ else 1.25), 1, (.25, .55 + .35 * c["barba"])); im = im * (1 - A[..., None]) + C * A[..., None]; alt += cv2.GaussianBlur(A, (0, 0), .7) * 1.3; bri += np.clip(D * c["barba"], 0, 1) * .07
    if c.get("sobr"):
        for q in (SOBR, esp_(SOBR)):
            A, C = riscos(r, poli(q, .0022), int(900 * c["sobr"]), (9, 19), fio * 1.1, 1, (.4, .9), 0, .1); M = np.float32([[1, 0, 0], [0, 1, 0]]); im = im * (1 - A[..., None]) + C * A[..., None]; k = poli(q, .0030)[..., None] * .45 * c["sobr"]; im = im * (1 - k) + k * fio * 1.3; alt += A * 1.6
    if c.get("bigode"):
        m = poli(BIGODE[c["bigode"]], .0026); k = m[..., None] * (.72 if c["bigode"] != "fino" else .58); im = im * (1 - k) + k * (fio * .9 + boch * .06); A, C = riscos(r, m, 5200 if c["bigode"] != "fino" else 2600, (16, 34) if c["bigode"] != "fino" else (9, 18), fio * 1.35, 1, (.5, .95), 2.2, .22); im = im * (1 - A[..., None]) + C * A[..., None]; alt += A * 1.8; bri += m * .15
    # olho: iris castanha com anel escuro, branco do olho menos branco e a sombra da palpebra de cima
    ex, ey = (.1896, .7168) if nome == "capanga2" else (.264, .932); q = np.hypot(uu - ex, vv - ey); fora_ = np.clip((.060 - q) * 60, 0, 1); ir = np.clip((.0178 - q) * 420, 0, 1); an = np.exp(-((q - .0158) / .0022) ** 2); pal = np.clip((ey - .0015 - vv) * 95, 0, 1) * fora_
    im *= 1 - (fora_ * (1 - ir))[..., None] * np.array([.10, .16, .20], np.float32); g_ = im.mean(2, keepdims=True); luzinha = np.clip((g_ - .62) * 5, 0, 1); im = im * (1 - ir[..., None]) + ir[..., None] * (np.clip(g_ * 1.05, 0, .55) * np.array([1.02, .62, .36], np.float32) * (1 - luzinha) + g_ * luzinha); im *= 1 - (an * .55 + pal * .34)[..., None].clip(0, .85)
    orm[..., 0] *= 1 - .92 * cv2.resize((np.clip((.212 - uu) * 90, 0, 1) * np.clip((vv - .60) * 60, 0, 1) * (1 - fora_)).astype(np.float32), (1024, 1024)); vi = np.clip(poli(curva([(.445, .4115), (.458, .4085), (.478, .4055), (.5, .4045), (.522, .4055), (.542, .4085), (.555, .4115)]), .0009, 8) * 1.5, 0, 1); orm[..., 0] *= 1 - .95 * cv2.resize(vi, (1024, 1024), interpolation=cv2.INTER_AREA); im *= 1 - (vi * .82)[..., None]      # o vinco entre os labios
    if c.get('bigode'): orm[..., 0] *= 1 - .92 * cv2.resize(np.clip(cv2.GaussianBlur(cv2.dilate(poli(BIGODE[c['bigode']]), np.ones((23, 23), np.uint8)), (0, 0), 5), 0, 1), (1024, 1024), interpolation=cv2.INTER_AREA)
    if c.get("mullet"): k = np.clip(cv2.GaussianBlur(cabelo(), (0, 0), 12) * 1.5, 0, 1)[..., None] * (.55 + .45 * nuvem(r, 90, 2)[..., None]); im = im * (1 - k * .96) + fio * 1.7 * k * .96; bri += k[..., 0] * .3
    # couro cabeludo e cabelo raspado nao brilham feito touca de natacao
    ca = np.clip(cv2.GaussianBlur(cabelo(), (0, 0), 6), 0, 1) * np.clip((.84 - cv2.GaussianBlur(im.mean(2), (0, 0), 7) / lum) * 4, 0, 1) * np.clip((.375 - vv) * 45, 0, 1); ca = np.maximum(ca, k[..., 0]) if c.get("mullet") else ca; fios_ = Glb(f'{de}/{nome}.glb').malha('Fio') or c.get('mullet'); bri += ca * .22; orm[..., 0] *= 1 - (.62 if fios_ else .50) * cv2.resize(ca.astype(np.float32), (1024, 1024), interpolation=cv2.INTER_AREA)
    # suor e gordura: testa, nariz e bochecha brilham mais que o resto
    ge = np.clip(verm - .55 * poli([(.484, .28), (.516, .28), (.522, .35), (.478, .35)], .008), 0, 1) * (.05 + .13 * c.get("suor", .2)) * (.5 + nuvem(r, 60, 2)); bri -= ge * pele
    gx, gy = cv2.Sobel(alt, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(alt, cv2.CV_32F, 0, 1, ksize=3) / 8; nn[..., 0] -= gx * .62; nn[..., 1] += gy * .62; nn = nrm(np.dstack([nn[..., :2], np.maximum(nn[..., 2:], .2)]))
    bri = cv2.resize(bri, (1024, 1024), interpolation=cv2.INTER_AREA); la1 = cv2.resize(la, (1024, 1024)); orm[..., 1] = np.clip(orm[..., 1] + bri, .30, 1); orm[..., 1] = orm[..., 1] * (1 - la1) + np.maximum(orm[..., 1], .58) * la1
    grava(b + ".jpg", im); grava(b + "_n.jpg", nn * .5 + .5, 92); grava(b + "_r.jpg", orm, 92); return razao, boch

# Os quatro principais (arquivos privados, so no PC): a foto fica, entra por cima o que a foto nao tem. Uso: python cara_de_gente.py retrato <originais> <saida> <pasta com cabeca_capanga1.jpg original>
RETRATO = {
 "heroi": dict(olheira=.45, barba=.16, ruga=.12, tira=[[(.392, .216), (.432, .216), (.432, .240), (.392, .236)], [(.478, .222), (.494, .222), (.494, .242), (.478, .242)]]),
 "cido": dict(olheira=.35, barba=.18, ruga=.12, tira=[[(.494, .150), (.506, .150), (.506, .206), (.494, .206)]]),
 "quintela": dict(olheira=.45, barba=.34, ruga=.18, tira=[]),
 "celine": dict(olheira=.06, barba=0, ruga=0, tira=[], mulher=1),
}
def retoca(nome, de, para, olho, c):
    r = np.random.default_rng(sum(map(ord, nome))); a, b = f"{de}/tex/cabeca_{nome}", f"{para}/tex/cabeca_{nome}"; im = cv2.resize(le(a + ".jpg"), (PX, PX)); nn = cv2.resize(le(a + "_n.jpg"), (PX, PX)) * 2 - 1; orm = cv2.resize(le(a + "_r.jpg"), (1024, 1024)); orm[..., 0] = np.maximum(orm[..., 0], .30); mu = c.get("mulher"); z = lambda m: cv2.resize(np.asarray(m, np.float32), (1024, 1024), interpolation=cv2.INTER_AREA)
    for q in c["tira"]:      # fio de cabelo que veio na foto
        m = poli(q) > .5; g = im.mean(2); esc = (cv2.GaussianBlur(g, (0, 0), 14) - g > .022) & m; im = cv2.inpaint((im * 255).astype(np.uint8), cv2.dilate(esc.astype(np.uint8), np.ones((7, 7), np.uint8)), 7, cv2.INPAINT_TELEA).astype(np.float32) / 255
    im = np.clip(im + (im - cv2.GaussianBlur(im, (0, 0), 2.4)) * .40, 0, 1); alt = np.zeros((PX, PX), np.float32); bri = np.zeros((PX, PX), np.float32); boch = np.concatenate([im[int(.31 * PX):int(.35 * PX), int(x0 * PX):int((x0 + .045) * PX)].reshape(-1, 3) for x0 in (.385, .57)]).mean(0); lum = float(boch.mean()); lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB); lb = cv2.cvtColor(boch[None, None].astype(np.float32), cv2.COLOR_RGB2LAB)[0, 0]; dc = np.hypot(lab[..., 1] - lb[1], lab[..., 2] - lb[2])
    pele = cv2.GaussianBlur(np.clip(1.6 - dc / 11, 0, 1) * np.clip((lab[..., 0] - lb[0] * .45) / (lb[0] * .25), 0, 1) * (1 - np.clip((vv - .70) * 40, 0, 1)), (0, 0), 4); rosto = poli(FRENTE, .02); escuro = cv2.GaussianBlur(im.mean(2), (0, 0), 3.5) / lum
    k = .45 if mu else 1.; im *= 1 + pele[..., None] * ((nuvem(r, 9) - .5) * .16 * k + (nuvem(r, 30) - .5) * .10 * k)[..., None] * np.array([.7, 1., 1.15], np.float32); verm = poli([(.476, .30), (.524, .30), (.532, .352), (.468, .352)], .010) * .8 + .7 * sum(poli([(x - .034, .315), (x + .034, .315), (x + .03, .352), (x - .03, .352)], .016) for x in (.408, .592)); im *= 1 + (verm * .30 * pele)[..., None] * np.array([.05, -.13, -.15], np.float32)
    por = cv2.GaussianBlur((r.random((PX, PX)) > .986).astype(np.float32), (0, 0), 1.25) * 6; alt -= por * (.10 if mu else .22) * pele * rosto; im *= 1 - (por * (.022 if mu else .055) * pele * rosto)[..., None]
    if not mu:
        f = np.zeros((PX, PX), np.float32); [cv2.circle(f, (int((.5 + r.choice((-1, 1)) * r.uniform(.05, .15)) * PX), int(r.uniform(.19, .46) * PX)), int(r.integers(2, 5)), float(r.uniform(.2, .8)), -1, cv2.LINE_AA) for _ in range(38)]; f = cv2.GaussianBlur(f, (0, 0), 1.5) * pele; im *= 1 - f[..., None] * np.array([.16, .24, .26], np.float32)
    for s in (0, 1):
        q = [(.400, .2935), (.418, .3015), (.440, .3035), (.462, .298), (.468, .306), (.448, .3165), (.424, .3155), (.404, .306)]; q = esp_(q) if s else q; im *= 1 - (poli(q, .0050) * .45 * c["olheira"] * pele)[..., None] * np.array([.42, .52, .44], np.float32)
    if c["ruga"]:
        for L in [curva([(.425, y + .004), (.455, y - .002), (.5, y + .003), (.545, y - .002), (.575, y + .004)]) + r.normal(0, .0007, (40, 2)) for y in (.2095, .2235)] + [curva(q) for F in ([(.4655, .353), (.449, .371), (.4385, .391), (.434, .410)], [(.388, .283), (.372, .278)], [(.388, .287), (.370, .290)]) for q in (F, esp_(F))]: g = poli(L, .0011, 2) * c["ruga"]; alt -= g * 3.; im *= 1 - (g * .5 * pele)[..., None]
    # barba: onde a foto ja e escura nasce fio de verdade
    fio = np.array([.050, .038, .031], np.float32); perto_b = poli([(u + (u - .5) * .10, v + (.003 if v > .41 else -.001)) for u, v in LABIO], .0025)
    if not mu:
        reg = poli([(.42, .362), (.47, .355), (.5, .362), (.53, .355), (.58, .362), (.592, .43), (.575, .50), (.5, .53), (.425, .50), (.408, .43)], .006) * (1 - perto_b); D = np.clip((.86 - escuro) / .40, 0, 1) * reg; n = int(9e5 * D.mean())
        if n > 200: A, C = riscos(r, D, n, (9, 21), fio, 1, (.35, .9), 1.6, .30); im = im * (1 - A[..., None]) + C * A[..., None]; alt += cv2.GaussianBlur(A, (0, 0), .7) * 1.6; orm[..., 0] *= 1 - .55 * z(np.clip(D * 1.5, 0, 1))
        D = poli(BARBA, .010) * (1 - perto_b) * (.55 + .9 * nuvem(r, 22, 3)); k = np.clip(D * c["barba"], 0, 1)[..., None]; im = im * (1 - k * .35) + k * .35 * (np.array([.07, .07, .075], np.float32) * .5 + boch * .4); A, C = riscos(r, D * (pele > .3), int(9000 * (.35 + c["barba"])), (3, 7), fio * 1.2, 1, (.18, .50)); im = im * (1 - A[..., None]) + C * A[..., None]; alt += A * .9
    for q in (SOBR, esp_(SOBR)):
        q = np.array(q); m = q.mean(0); D = poli((q - m) * [1.12, 2.0] + m, .004) * np.clip((.90 - escuro) / .35, 0, 1); n = int((3.2e5 if mu else 4.5e5) * D.mean())
        if n > 40: A, C = riscos(r, D, n, (9, 17), fio * 1.1, 1, (.3, .8), 0, .25); im = im * (1 - A[..., None]) + C * A[..., None]; alt += A * 1.2
    # globo do olho: a foto tinha posto pele em cima dele
    ex, ey = .264, .932; q = np.hypot(uu - ex, (vv - ey)); m = np.clip((.0585 - q) * 130, 0, 1)[..., None]; g = cv2.resize(le(olho), (PX, PX), interpolation=cv2.INTER_CUBIC); im = im * (1 - m) + g * m; ir = np.clip((.0182 - q) * 420, 0, 1); an = np.exp(-((q - .0160) / .0022) ** 2); fora_ = m[..., 0]; pal = np.clip((ey - .0015 - vv) * 95, 0, 1) * fora_; im *= 1 - (fora_ * (1 - ir))[..., None] * np.array([.06, .11, .15], np.float32); g_ = im.mean(2, keepdims=True); lz = np.clip((g_ - .62) * 5, 0, 1); im = im * (1 - ir[..., None]) + ir[..., None] * (np.clip(g_ * .85, 0, .45) * np.array([1.02, .60, .36], np.float32) * (1 - lz) + g_ * lz); im *= 1 - (an * .60 + pal * .32)[..., None].clip(0, .85)
    vi = np.clip(poli(curva([(.445, .4115), (.458, .4085), (.478, .4055), (.5, .4045), (.522, .4055), (.542, .4085), (.555, .4115)]), .0009, 7) * 1.5, 0, 1); im *= 1 - (vi * (.70 if mu else .80))[..., None]; orm[..., 0] *= 1 - .95 * z(vi); orm[..., 0] *= 1 - .92 * z(np.clip((.212 - uu) * 90, 0, 1) * np.clip((vv - .60) * 60, 0, 1) * (1 - fora_)); la = z(poli(LABIO, .0024)); orm[..., 1] = orm[..., 1] * (1 - la) + np.maximum(orm[..., 1], .46 if mu else .56) * la
    ca = np.clip(cv2.GaussianBlur(cabelo(), (0, 0), 6), 0, 1) * np.clip((.70 - escuro) * 4, 0, 1) * np.clip((.45 - vv) * 40, 0, 1); orm[..., 0] *= 1 - .62 * z(ca); orm[..., 1] = np.clip(orm[..., 1] + z(ca) * .2 - z(verm * pele) * (.04 if mu else .07), .30, 1)
    gx, gy = cv2.Sobel(alt, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(alt, cv2.CV_32F, 0, 1, ksize=3) / 8; nn[..., 0] -= gx * .62; nn[..., 1] += gy * .62; nn = nrm(np.dstack([nn[..., :2], np.maximum(nn[..., 2:], .2)])); grava(b + ".jpg", im); grava(b + "_n.jpg", nn * .5 + .5, 92); grava(b + "_r.jpg", orm, 92)
class Boneco3D:
    def __init__(s, arq):
        s.g = g = Glb(arq); sk = g.g["skins"][0]; ibm = g.le(sk["inverseBindMatrices"]).reshape(-1, 4, 4); nos = [g.g["nodes"][j]["name"] for j in sk["joints"]]; s.J = {n: np.linalg.inv(ibm[i].T.astype(float))[:3, 3] for i, n in enumerate(nos)}; s.ix = {n: i for i, n in enumerate(nos)}; s.cab = s.J["Head"]
        s.h, s.c = (s.malha(n) for n in ("Cabeca", "Corpo"))
    def malha(s, n):
        p = s.g.g["meshes"][s.g.malha(n)["mesh"]]["primitives"][0]; a = p["attributes"]; q = lambda k: s.g.le(a[k]); W = q("WEIGHTS_0"); W = W.astype(float) / (255 if W.dtype == np.uint8 else 65535 if W.dtype == np.uint16 else 1); return dict(V=q("POSITION").astype(float), N=q("NORMAL").astype(float), U=q("TEXCOORD_0").astype(float), T=s.g.le(p["indices"]).reshape(-1, 3).astype(int), J=q("JOINTS_0"), W=W, p=p)
    def em(s, u, v):
        """ponto da pele e normal onde cai este u, v da folha"""
        h = s.h; Q = h["U"][h["T"]]; p = np.array([u, v]); a, b, c = Q[:, 0], Q[:, 1], Q[:, 2]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); d = np.where(np.abs(d) < 1e-12, 1e-12, d)
        w1 = ((p[0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (p[1] - a[:, 1])) / d; w2 = ((b[:, 0] - a[:, 0]) * (p[1] - a[:, 1]) - (p[0] - a[:, 0]) * (b[:, 1] - a[:, 1])) / d; w = np.stack([1 - w1 - w2, w1, w2], 1); i = int(np.argmax(w.min(1))); t = h["T"][i]; return w[i] @ h["V"][t], nrm(w[i] @ h["N"][t])
    def poe(s, nome, V, N, U, T, J=None, W=None):
        g = s.g; n = len(V)
        if J is None: J = np.zeros((n, 4), np.uint8); J[:, 0] = s.ix["Head"]; W = np.zeros((n, 4)); W[:, 0] = 1
        at = dict(POSITION=g.poe(V.astype(np.float32), "VEC3"), NORMAL=g.poe(nrm(N).astype(np.float32), "VEC3"), TEXCOORD_0=g.poe(U.astype(np.float32), "VEC2"), JOINTS_0=g.poe(np.ascontiguousarray(J), "VEC4"), WEIGHTS_0=g.poe(np.ascontiguousarray(W, np.float32), "VEC4")); f = dict(attributes=at, indices=g.poe(T.astype(np.uint32).ravel()[:, None], "SCALAR"), material=s.h["p"].get("material", 0)); no = g.malha(nome)
        if no: g.g["meshes"][no["mesh"]]["primitives"] = [f]; return
        g.g["meshes"].append(dict(name=nome, primitives=[f])); b = g.malha("Cabeca"); k = g.g["nodes"].index(b); g.g["nodes"].append(dict(b, name=nome, mesh=len(g.g["meshes"]) - 1)); pai = next((x for x in g.g["nodes"] if k in x.get("children", [])), None); (pai["children"] if pai else g.g["scenes"][0]["nodes"]).append(len(g.g["nodes"]) - 1)

def macia(b, nome):
    """divide cada triangulo em quatro e poe o ponto do meio na curva que as normais pedem: some a quina da cabeca e do ombro, sem mudar o molde nem a folha"""
    g = b.g; d = b.malha(nome); V, N, U, T, J, W = d["V"], nrm(d["N"]), d["U"], d["T"], d["J"].astype(int), d["W"]; _, dono = np.unique(np.round(V, 5), axis=0, return_inverse=True); dono = dono.ravel(); M = np.zeros((dono.max() + 1, 3)); np.add.at(M, dono, N); M = nrm(M)[dono]      # ponto repetido na emenda da folha usa a mesma normal, senao abre fresta
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E = np.sort(E, 1); E, iv = np.unique(E, axis=0, return_inverse=True); iv = iv.ravel(); a, c = E[:, 0], E[:, 1]; e = V[c] - V[a]; de = -((e * M[a]).sum(1)[:, None] * M[a] - (e * M[c]).sum(1)[:, None] * M[c]) / 8; ab = (M[a] * M[c]).sum(1); de *= np.clip((ab - .15) / .35, 0, 1)[:, None]; t = np.linalg.norm(de, axis=1); lim = np.minimum(.16 * np.linalg.norm(e, axis=1), .006)
    if nome == 'Cabeca': mu = (U[a] + U[c]) / 2; de *= np.min([np.clip((np.linalg.norm((mu - p) / q, axis=1) - 1) * 2.5, 0, 1) for p, q in (((.5, .407), (.075, .026)), ((.437, .281), (.045, .022)), ((.563, .281), (.045, .022)))], 0)[:, None]      # boca e palpebra ficam como estao
    de *= np.minimum(1, lim / np.maximum(t, 1e-9))[:, None]
    n = len(V); V2 = np.vstack([V, (V[a] + V[c]) / 2 + de]); N2 = np.vstack([N, nrm(N[a] + N[c])]); U2 = np.vstack([U, (U[a] + U[c]) / 2]); nj = J.max() + 1; Wm = np.zeros((len(E), nj)); i = np.arange(len(E))
    for q in (a, c):
        for k in range(J.shape[1]): np.add.at(Wm, (i, J[q, k]), W[q, k] / 2)
    Jm = np.argsort(-Wm, 1)[:, :4]; Wk = np.take_along_axis(Wm, Jm, 1); Wk /= Wk.sum(1, keepdims=True); J2 = np.vstack([J, Jm]).astype(np.uint8); W2 = np.vstack([W, Wk]); m = len(T); x, y, z = iv[:m] + n, iv[m:2 * m] + n, iv[2 * m:] + n; T2 = np.concatenate([np.stack(q, 1) for q in ((T[:, 0], x, z), (x, T[:, 1], y), (z, y, T[:, 2]), (x, y, z))])
    mt = d["p"].get("material", 0); b.poe(nome, V2, N2, U2, T2, J2, W2); g.g["meshes"][g.malha(nome)["mesh"]]["primitives"][0]["material"] = mt; return len(T2)
def dentro(L, U): m = poli(L); q = np.clip((U * PX).astype(int), 0, PX - 1); return m[q[:, 1], q[:, 0]] > .5
def subdivide(V, U, T, n=3):
    for _ in range(n):
        A = np.stack([V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]], 1); B = np.stack([U[T[:, 0]], U[T[:, 1]], U[T[:, 2]]], 1); ma, mb = [(X + np.roll(X, -1, 1)) / 2 for X in (A, B)]
        f = lambda X, M: np.concatenate([np.stack(q, 1) for q in ((X[:, 0], M[:, 0], M[:, 2]), (M[:, 0], X[:, 1], M[:, 1]), (M[:, 2], M[:, 1], X[:, 2]), (M[:, 0], M[:, 1], M[:, 2]))]).reshape(-1, X.shape[-1]); V, U = f(A, ma), f(B, mb); T = np.arange(len(V)).reshape(-1, 3)
    return V, U, T
def bigode(b, tipo, r):
    """placas de fio nascendo no labio de cima, caindo pros lados"""
    h = b.h; c0 = b.em(.5, .385)[0]; perto = (np.abs(h["U"][h["T"]].mean(1) - [.5, .41]) < [.11, .075]).all(1); V, U, T = subdivide(h["V"], h["U"], h["T"][perto], 3); ok = dentro(BIGODE[tipo], U[T].mean(1)); T3, U3 = V[T[ok]], U[T[ok]]
    from scipy.spatial import cKDTree
    K = cKDTree(h["V"]); tela = Tela(); n = {"cheio": 420, "ferradura": 560, "fino": 300}[tipo]; comp, sobe = {"cheio": ((.0085, .0135), .0034), "ferradura": ((.0085, .0135), .0036), "fino": ((.0040, .0062), .0005)}[tipo]
    for p in raizes(T3, n, r):
        _, i = K.query(p, k=4); nn = nrm(h["N"][i].mean(0)); x = (p[0] - c0[0]) / .026; baixo = np.clip((c0[1] - p[1] - .016) / .012, 0, 1); f = np.array([np.clip(x * 1.25, -1.05, 1.05) * (1 - .92 * baixo) + r.normal(0, .14), -.62 - .5 * abs(x) - .8 * baixo, 0.]); f -= nn * (f @ nn); f = nrm(f); C = r.uniform(*comp) * (.8 + .35 * min(abs(x), 1)); s = np.linspace(0, 1, 6)[:, None]
        P = p - nn * .0006 + f * C * s + nn * sobe * r.uniform(.5, 1.2) * np.sin(np.minimum(s * 2.1, 2.5)); l = nrm(np.cross(f, nn)); gi = r.normal(0, .30 if tipo != 'fino' else .12); l = l * math.cos(gi) + nn * math.sin(gi); tela.fita(P, np.repeat(l[None], 6, 0), np.repeat(nrm(nn + r.normal(0, .15, 3) + [0, .25, 0])[None], 6, 0), (r.uniform(.0040, .0068) if tipo != 'fino' else r.uniform(.0026, .0040)) * np.array([.85, 1, 1, .95, .8, .55]), r.integers(8), 8, r.random() < .5, r.uniform(0, .25), 1.)
    b.poe("Bigode", *tela.fecha())
def mullet(b, nome, para, r, cor):
    """curto em cima e do lado, comprido na nuca"""
    from scipy.spatial import cKDTree
    h = b.h; V, U, T, cab = h["V"], h["U"], h["T"], b.cab; im = le(f"{para}/tex/cabeca_{nome}.jpg"); d = V - cab; k, _ = cranio(V, cab + CEN); topo = cabelo()
    q = np.clip((U * PX).astype(int), 0, PX - 1); sel = (topo[q[:, 1], q[:, 0]] > .5) & (d[:, 1] > .010) & ~((np.abs(d[:, 0]) > .070) & (d[:, 1] < .085) & (d[:, 2] > -.02)); T3 = V[T[sel[T].sum(1) >= 2]]
    A = curto(T3, cab, dict(semente=77, n=3000, comp=(.020, .034), sobe=.0060, frente=.40)); tela = Tela(); c = cab + CEN; Vc, Nc = np.vstack([b.c["V"], V]), np.vstack([b.c["N"], h["N"]]); K = cKDTree(Vc); tras = T3[(T3.mean(1)[:, 2] < cab[2] - .030) & (T3.mean(1)[:, 1] < cab[1] + .085)]
    for p in raizes(tras, 230, r):
        nn = nrm((p - c) / RAIO ** 2); N = 13; C = r.uniform(.050, .085) + max(0, p[1] - cab[1] - .01) * .95; ds = C / (N - 1); v = nrm(np.array([r.normal(0, .14) + (p[0] - cab[0]) * 1.2, -1., -.02])); P = [p - nn * .002]; folga = r.uniform(1.02, 1.075); ph = r.uniform(0, 6.3)
        for j in range(1, N):
            v = nrm(v * .62 + np.array([0, -1., .52 if j < N - 4 else -.55]) * .42); w = P[-1] + v * ds; a, e = cranio(w, c, folga)
            if a < 1 and w[1] > cab[1] + .02: w = c + e / a * RAIO * folga
            _, i = K.query(w, k=4); nv = nrm(Nc[i].mean(0)); fo = float((w - Vc[i].mean(0)) @ nv); mg = .005 + .013 * (folga - 1.02) / .055
            if fo < mg: w = w + nv * (mg - fo)
            v = nrm(w - P[-1]); P.append(w)
        P = np.array(P); s = np.linspace(0, 1, N); P[:, 0] += .0045 * np.sin(ph + s * 7) * s; P[:, 2] -= .006 * s ** 3; T_ = nrm(np.gradient(P, axis=0)); rad = P - [cab[0], 0, cab[2] - .01]; rad[:, 1] = 0; rad = nrm(rad); l = nrm(np.cross(T_, rad)); gi = r.normal(0, .25); l = l * math.cos(gi) + np.cross(T_, l) * math.sin(gi); tela.fita(P, l, nrm(rad + r.normal(0, .08, 3)), r.uniform(.013, .021) * np.interp(s, [0, .2, .75, 1], [.7, 1, .9, .55]), r.integers(8), 8, r.random() < .5, r.uniform(0, .1), 1.)
    B = tela.fecha(); n = len(A[0]); V2, N2, U2, T2 = np.vstack([A[0], B[0]]), np.vstack([A[1], B[1]]), np.vstack([A[2], B[2]]), np.vstack([A[3], B[3] + n]); W = np.zeros((len(V2), 4)); y = V2[:, 1] - cab[1]; k = np.clip((-y - .01) / .12, 0, 1); W[:, 0] = 1 - k; W[:, 1] = k * (1 - k); W[:, 2] = k * k; W /= W.sum(1, keepdims=True); J = np.zeros((len(V2), 4), np.uint8); J[:] = [b.ix["Head"], b.ix["Neck"], b.ix["Chest"], 0]; b.poe("Fio", V2, N2, U2, T2, J, W)
    a, e = folha_curta(cor, 1., 1024, 8, 77); cv2.imwrite(f"{para}/tex/fio_{nome}.png", cv2.cvtColor((a * 255).astype(np.uint8), cv2.COLOR_RGBA2BGRA)); cv2.imwrite(f"{para}/tex/fio_{nome}_n.jpg", cv2.cvtColor((e * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); print(nome, "mullet", len(T2))
class Junta:
    def __init__(s): s.V, s.N, s.T, s.k = [], [], [], 0
    def cano(s, P, raio, n=6, fechado=False):
        P = np.asarray(P, float); m = len(P); T, A, B = transporte(P)
        if fechado: c = P.mean(0); T = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); A = nrm(P - c); B = nrm(np.cross(T, A)); A = np.cross(B, T)
        t = np.linspace(0, 2 * math.pi, n, endpoint=False); D = A[:, None] * np.cos(t)[None, :, None] + B[:, None] * np.sin(t)[None, :, None]; ra = np.broadcast_to(raio, (m,))[:, None, None]; s.V.append((P[:, None] + D * ra).reshape(-1, 3)); s.N.append(D.reshape(-1, 3)); F = []
        for i in range(m if fechado else m - 1):
            for j in range(n): a, b, c_, d = i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j; F += [[a, b, c_], [a, c_, d]]
        F = np.array(F); q = s.V[-1]; t0 = F[0]; vira = np.cross(q[t0[1]] - q[t0[0]], q[t0[2]] - q[t0[0]]) @ s.N[-1][t0[0]] < 0; s.T.append((F[:, ::-1] if vira else F) + s.k); s.k += m * n
    def chapa(s, V, N, T): s.V.append(V); s.N.append(N); s.T.append(np.asarray(T) + s.k); s.k += len(V)
    def fecha(s): V = np.vstack(s.V); return V, np.vstack(s.N), np.zeros((len(V), 2)), np.vstack(s.T)
MOLDES = {"capanga1": (.12, .04, .045), "capanga8": (.12, .08, .19)}      # iguais aos do figurino.gd: a corrente deita na camisa ja alargada
def corrente(b, nome, c):
    from scipy.spatial import cKDTree
    V, N = b.c["V"].copy(), b.c["N"]; cx, cy, cz = MOLDES[nome]; sm = lambda a, e, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (e - a), 0, 1)); y = V[:, 1]; tr = sm(.63, 1.07, y) * (1 - sm(1.423, 1.568, y)) * (1 - sm(.19, .41, np.abs(V[:, 0]))); om = sm(1.06, 1.38, y); V[:, 0] *= 1 + tr * (cy + (cx - cy) * om); q = cz * (.55 + sm(-.05, .098, V[:, 2])); V[:, 2] *= 1 + tr * (q + (cx - q) * om)
    Vt = np.vstack([V, b.h["V"]]); Jt, Wt = np.vstack([b.c["J"], b.h["J"]]), np.vstack([b.c["W"], b.h["W"]]); pe = b.J["Neck"]; th = np.linspace(0, 2 * math.pi, 200, endpoint=False); P = []
    F = np.vstack([b.c["T"], b.h["T"] + len(V)]); A = Vt[F]; mk = (A[:, :, 1].max(1) > pe[1] - .30) & (np.abs(A[:, :, 0]).max(1) < .26); A = A[mk]
    def tiro(o, d):
        e1, e2 = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1); a = np.where(np.abs(a) < 1e-12, 1e-12, a); s = o - A[:, 0]; u = (s * h).sum(1) / a; q = np.cross(s, e1); v = (d * q).sum(1) / a; t = (e2 * q).sum(1) / a; ok = (u > -.001) & (v > -.001) & (u + v < 1.001) & (t > 0); t = np.where(ok, t, 9.); i = int(np.argmin(t)); return (t[i], i) if t[i] < 1 else (None, 0)
    im = cv2.cvtColor(cv2.GaussianBlur(le(c["tex"]), (0, 0), 3), cv2.COLOR_RGB2LAB); Ua = np.vstack([b.c["U"], b.h["U"]])[F][mk]; cab_ = (F.min(1) >= len(V))[mk]; lado_ = .066
    def olha(x, y):      # de fora pra dentro, na frente: camiseta, pescoco ou lapela?
        k, i = tiro(np.array([x, y, pe[2] + .5]), np.array([0, 0, -1.])); return (None, None) if k is None else (np.array([x, y, pe[2] + .5 - k]), None if cab_[i] else im[tuple(np.clip((Ua[i].mean(0) * len(im)).astype(int), 0, len(im) - 1)[::-1])])
    ref = olha(0., pe[1] - c["cai"])[1]; vis = []
    for t in th:
        if math.cos(t) > -.15:
            q = (math.cos(t) + .15) / 1.15; x = math.copysign(lado_ * (1 - q ** 1.5) ** .75, math.sin(t)) if t else 0.; y = pe[1] + .028 - (c["cai"] + .028) * q ** .85; p, cor_ = olha(x, y)
            if p is not None:
                solta = cor_ is None or ref is None or np.linalg.norm((cor_ - ref) * [.7, 1.6, 1.6]) < c.get("lim", 14); vis.append(solta); P.append(p + [0, 0, .0022 + c["r"] * .6 if solta else -.018]); continue
        P.append(np.array([pe[0] + math.sin(t) * lado_, pe[1] + .030, pe[2] + math.cos(t) * .060]))
    print(nome, "corrente a vista em", round(float(np.mean(vis)), 2))
    P = np.array(P); 
    for _ in range(5): P = np.where(np.linalg.norm(P - np.array([pe[0], 0, pe[2]]), axis=1)[:, None] > 0, (np.roll(P, 1, 0) + P * 2 + np.roll(P, -1, 0)) / 4, P)
    L = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1); s = np.concatenate([[0], np.cumsum(L)]); n = int(s[-1] / (c["r"] * 4.1)); Q = np.stack([np.interp(np.linspace(0, s[-1], n, endpoint=False), s, np.append(P[:, i], P[0, i])) for i in range(3)], 1); j = Junta(); K = cKDTree(Vt); donos = []
    for i in range(n):
        T = nrm(Q[(i + 1) % n] - Q[i - 1]); u = nrm(Q[i] - [pe[0], Q[i][1], pe[2]]); u = nrm(u - T * (u @ T)); w = np.cross(T, u); u = u if i % 2 else w; t = np.linspace(0, 2 * math.pi, 9, endpoint=False); j.cano(Q[i] + T * np.cos(t)[:, None] * c["r"] * 2.5 + u * np.sin(t)[:, None] * c["r"] * 1.35, c["r"] * .48, 5, True); donos += [K.query(Q[i])[1]] * 45
    # pingente: medalha redonda
    f = Q[int(np.argmin(Q[:, 1]))]; no = nrm(np.array([0, .12, 1.])); ce = f + [0, -.013, .001]; t = np.linspace(0, 2 * math.pi, 20, endpoint=False); ex, ey = np.array([1., 0, 0]), nrm(np.cross(no, [1., 0, 0])); an = ce + ex * np.cos(t)[:, None] * .0105 + ey * np.sin(t)[:, None] * .0105; j.cano(an, .0014, 6, True); j.chapa(np.vstack([ce + no * .0012, an + no * .0004]), np.repeat(no[None], 21, 0), [[0, 1 + i, 1 + (i + 1) % 20] for i in range(20)]); d = K.query(f)[1]; donos += [d] * (20 * 6 + 21)
    V2, N2, U2, T2 = j.fecha(); donos = np.array(donos); b.poe("Ouro", V2, N2, U2, T2, Jt[donos].astype(b.c["J"].dtype), Wt[donos]); print(nome, "corrente", len(T2))
def oculos(b):
    """aviador: aro fino dourado e lente escura que acompanha a curva do rosto"""
    o1, o2 = b.em(.437, .281)[0], b.em(.563, .281)[0]; c = (o1 + o2) / 2; na = b.em(.5, .300)[0]; e = Junta(); lentes = Junta(); meio = abs(o1[0] - o2[0]) / 2; zf = max(na[2] - .004, max(o1[2], o2[2]) + .0185); forma = np.array([(-.0225, .0135), (-.012, .0185), (.004, .0195), (.0185, .0165), (.0262, .0085), (.0250, -.0060), (.0165, -.0205), (.0030, -.0275), (-.0100, -.0255), (-.0190, -.0130)])
    f2 = []; m = len(forma)
    for i in range(m):          # contorno macio
        for t in np.linspace(0, 1, 5, endpoint=False): p0, p1, p2, p3 = (forma[(i + k) % m] for k in (-1, 0, 1, 2)); f2.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    f2 = np.array(f2); casca = lambda x, y: np.array([c[0] + x, c[1] - .002 + y, zf - 4.2 * x * x - 1.2 * (y + .004) ** 2]); pontas = []
    for s in (-1, 1):
        A = np.array([casca(s * (meio + x * s * s), y) for x, y in f2]); e.cano(A, .00085, 6, True); n = len(A); an = [A.mean(0) + (A - A.mean(0)) * k for k in (.66, .33)]; ce = np.array([casca((A.mean(0) - c)[0], 0)]); fl = [casca(p[0] - c[0], p[1] - c[1] + .002) for a in an for p in a]; V = np.vstack([A, np.array(fl), ce]); F = []
        for k in range(2):
            for i in range(n): a, b_, c_, d = k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i; F += [[a, b_, c_], [a, c_, d]]
        F += [[2 * n + i, 2 * n + (i + 1) % n, 3 * n] for i in range(n)]; lentes.chapa(V, nrm(np.stack([8.4 * (V[:, 0] - c[0]), 2.4 * (V[:, 1] - c[1]), np.ones(len(V))], 1)), F); pontas.append((A[np.argmin(A[:, 0] * s)] , A[np.argmax(A[:, 0] * s)]))
    (i1, f1), (i2, f2_) = pontas; up = np.array([0, .0125, 0])
    for h_ in (0, 1): e.cano([casca(x, .0065 + h_ * .0085 + .002 * math.cos(x / .012)) + [0, 0, .0016] for x in np.linspace(-(meio - .0215 + h_ * .006), meio - .0215 + h_ * .006, 9)], .0008, 6)
    for s, f in ((-1, f1), (1, f2_)):
        H = b.h["V"]; or_ = H[(np.abs(H[:, 2] - (b.cab[2] - .004)) < .02) & (H[:, 0] * s > .06) & (np.abs(H[:, 1] - c[1]) < .03)]; xo = (np.abs(or_[:, 0]).max() if len(or_) else .082) - .006; pf = np.array([s * xo, c[1] - .004, b.cab[2] - .004]); a = f + [0, .006, 0]; mei = (a + pf) / 2 + [s * .004, 0, 0]; e.cano([a, a + [s * .0035, 0, -.004], mei, pf, pf + [-s * .002, -.012, -.014], pf + [-s * .004, -.028, -.020]], .0010, 6); e.cano([casca(s * (meio + .0245), .0065), a], .0010, 5)
    b.poe("Aro", *e.fecha()); b.poe("Fume", *lentes.fecha())
def palito(b):
    p, n = b.em(.538, .4095); d = nrm(np.array([.42, -.24, 1.])); j = Junta(); j.cano([p - d * .010, p + d * .012, p + d * .038, p + d * .043], [.0011, .0011, .0011, .0003], 6); b.poe("Palito", *j.fecha())

def corpo(b, nome, de, para, razao):
    """o mesmo sol na mao e no braco de fora da manga"""
    a = f"{de}/tex/corpo_{nome}.jpg"; im = le(a); n = len(im); c = b.c; ma = [b.ix[k] for k in b.ix if k.split(".")[0].rstrip("1234") in ("Wrist", "Thumb", "Index", "Middle", "Ring", "Pinky")]; br = [b.ix[k] for k in b.ix if k.split(".")[0] in ("LowerArm", "UpperArm", "Neck", "Chest")]
    pm, pb = [sum(np.where(np.isin(c["J"][:, k], q), c["W"][:, k], 0) for k in range(c["J"].shape[1])) for q in (ma, br)]; m, m2 = np.zeros((n, n), np.uint8), np.zeros((n, n), np.uint8)
    for t in c["T"]:
        q = [np.int32(c["U"][t] * n)]
        if pm[t].mean() > .55: cv2.fillPoly(m, q, 255)
        elif pb[t].mean() > .4: cv2.fillPoly(m2, q, 255)
    m = cv2.dilate(m, np.ones((5, 5), np.uint8)); lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB); s = np.median(lab[m > 0], 0); d = np.hypot(lab[..., 1] - s[1], lab[..., 2] - s[2]); par = np.clip(1.7 - d / 7, 0, 1) * np.clip(1.8 - np.abs(lab[..., 0] - s[0]) / 22, 0, 1); k = np.maximum(m / 255. * np.clip(2.2 - d / 9, 0, 1), m2 / 255. * par); k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.6)[..., None]; r = np.random.default_rng(5); q = cv2.resize(r.random((n // 6, n // 6)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)[..., None]
    grava(f"{para}/tex/corpo_{nome}.jpg", im * (1 + k * (razao * (1 + (q - .5) * .12) - 1)))

if __name__ == "__main__":
    if sys.argv[1] == "retrato":
        de, para, gen = sys.argv[2:5]
        for nome in sys.argv[5:] or RETRATO:
            retoca(nome, de, para, f"{gen}/cabeca_capanga1.jpg", RETRATO[nome]); shutil.copy(f"{de}/{nome}.glb", f"{para}/{nome}.glb"); b = Boneco3D(f"{para}/{nome}.glb"); macia(b, "Cabeca"); nome != "heroi" and macia(b, "Corpo"); b.g.salva(); print(nome, "retocado", flush=True)
        sys.exit()
    de, para = sys.argv[1:3]; nomes = sys.argv[3:] or list(GENTE); os.makedirs(para + "/tex", exist_ok=True)
    a, e = folha_curta((.42, .37, .34), 1., 1024, 8, 9); cv2.imwrite(f"{para}/tex/fio_bigode.png", cv2.cvtColor((a * 255).astype(np.uint8), cv2.COLOR_RGBA2BGRA)); cv2.imwrite(f"{para}/tex/fio_bigode_n.jpg", cv2.cvtColor((e * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    for nome in nomes:
        c = GENTE[nome]; r = np.random.default_rng(len(nome) * 100 + ord(nome[-1])); razao, _ = pinta(nome, de, para, c)
        if os.path.abspath(de) != os.path.abspath(para): shutil.copy(f"{de}/{nome}.glb", f"{para}/{nome}.glb")
        b = Boneco3D(f"{para}/{nome}.glb"); macia(b, "Cabeca"); macia(b, "Corpo"); b.h, b.c = b.malha("Cabeca"), b.malha("Corpo")
        if "pele" in c: corpo(b, nome, de, para, razao)
        if c.get("bigode"): bigode(b, c["bigode"], r)
        if c.get("mullet"): mullet(b, nome, para, r, (.112, .084, .066))
        if c.get("corrente"): corrente(b, nome, dict(c["corrente"], tex=f"{para}/tex/corpo_{nome}.jpg"))
        if c.get("oculos"): oculos(b)
        if c.get("palito"): palito(b)
        b.g.salva(); print(nome, "pronto", flush=True)
