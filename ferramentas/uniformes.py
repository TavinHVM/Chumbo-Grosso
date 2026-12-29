"""Tira o ingles dos uniformes e refaz o grandao: em vez de bombeiro, homem de camara fria com macacao termico e balaclava.
Uso: python uniformes.py <pasta assets/gente>     (parte sempre dos originais guardados em ferramentas/materia/uniformes)"""
import sys, os, shutil, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); G = sys.argv[1] + "/tex/"; O = AQUI + "/materia/uniformes/"; os.makedirs(O, exist_ok=True)
def orig(n):
    if not os.path.exists(O + n): shutil.copy(G + n, O + n)
    return cv2.cvtColor(cv2.imread(O + n), cv2.COLOR_BGR2RGB)
def grava(n, im): cv2.imwrite(G + n, cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
def apaga(im, L):
    n = len(im); m = np.zeros((n, n), np.uint8)
    for q in L:
        if len(q) == 3: cv2.circle(m, (int(q[0] * n), int(q[1] * n)), int(q[2] * n), 255, -1)
        else: cv2.rectangle(m, (int(q[0] * n), int(q[1] * n)), (int(q[2] * n), int(q[3] * n)), 255, -1)
    s = cv2.inpaint(im, m, 7, cv2.INPAINT_TELEA).astype(np.float32); r = np.random.default_rng(2); ru = cv2.GaussianBlur(r.normal(size=(n, n)).astype(np.float32), (0, 0), 1.2) * 3; k = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None] / 255.; return np.clip(im * (1 - k) + (s + ru[..., None]) * k, 0, 255)
def escreve(im, t, u, v, alt, cor=(196, 194, 188), vira=False, caixa=True):
    n = len(im); f = ImageFont.truetype(AQUI + "/fontes/bebas.ttf", int(alt * n * 4)); b = f.getbbox(t); w, h = b[2] - b[0], b[3] - b[1]; p = int(h * .32) if caixa else 0; q = Image.new("L", (w + 2 * p + 8, h + 2 * p + 8), 0); d = ImageDraw.Draw(q); d.text((p + 4 - b[0], p + 4 - b[1]), t, font=f, fill=255)
    if caixa: d.rectangle((2, 2, q.width - 3, q.height - 3), outline=255, width=max(3, int(h * .07)))
    q = q.resize((q.width // 4, q.height // 4), Image.LANCZOS); q = q.rotate(180) if vira else q; a = np.asarray(q, np.float32)[..., None] / 255; r = np.random.default_rng(4); a = a * np.clip(cv2.GaussianBlur(r.normal(size=a.shape[:2]).astype(np.float32), (0, 0), 1.4) * 2.2 + .92, .35, 1)[..., None]; x, y = int(u * n - q.width / 2), int(v * n - q.height / 2); z = im[y:y + q.height, x:x + q.width]; im[y:y + q.height, x:x + q.width] = z * (1 - a) + np.array(cor, np.float32) * a; return im
g = apaga(orig("corpo_guarda.jpg"), [(.530, .446, .586, .470), (.153, .522, .031), (.858, .522, .031)]); grava("corpo_guarda.jpg", g)
g = apaga(orig("corpo_guarda2.jpg"), [(.425, .183, .572, .247), (.584, .548, .638, .580)]); g = escreve(g, "VIGILÂNCIA", .500, .215, .030, vira=True); grava("corpo_guarda2.jpg", g)
g = apaga(orig("cabeca_guarda2.jpg"), [(.655, .918, .735, .948)]); g = escreve(g, "VIGIA", .694, .933, .013, caixa=False); grava("cabeca_guarda2.jpg", g)
# ---- o grandao da camara fria
g = apaga(orig("corpo_bruto.jpg"), [(.438, .215, .565, .262), (.136, .612, .040), (.859, .612, .040)]).astype(np.float32) / 255; n = len(g); L = g @ np.array([.3, .59, .11], np.float32); hsv = cv2.cvtColor(g, cv2.COLOR_RGB2HSV); am = np.clip((hsv[..., 1] - .22) * 4, 0, 1) * np.clip(1 - np.abs(hsv[..., 0] - 45) / 26, 0, 1); am = cv2.GaussianBlur(am, (0, 0), 1.2)[..., None]
r = np.random.default_rng(7); ru = lambda s: cv2.normalize(cv2.GaussianBlur(r.normal(size=(n, n)).astype(np.float32), (0, 0), s), None, 0, 1, cv2.NORM_MINMAX); suj = np.clip((ru(30) * .6 + ru(8) * .4 - .47) * 5, 0, 1)[..., None]; Ln = np.clip(L / .40, 0, 1.35)[..., None]
pano = np.array([.50, .54, .55], np.float32) * Ln; pano = pano * (1 - suj * .45) + np.array([.20, .155, .11], np.float32) * Ln * suj * .45
# sangue velho de boi, respingado na frente e na manga
v, u = np.mgrid[0:n, 0:n].astype(np.float32) / n; fr = np.exp(-(((u - .5) / .13) ** 2 + ((v - .68) / .12) ** 2)) + .55 * np.exp(-(((u - .16) / .09) ** 2 + ((v - .74) / .07) ** 2)) + .55 * np.exp(-(((u - .85) / .09) ** 2 + ((v - .74) / .07) ** 2)); sg = np.clip((ru(5) * .55 + ru(1.6) * .35 + ru(16) * .4 - .93 + fr * .42) * 9, 0, 1)[..., None]; pano = pano * (1 - sg * .85) + np.array([.17, .022, .016], np.float32) * (.6 + .5 * Ln) * sg * .85
g = g * (1 - am) + pano * am; grava("corpo_bruto.jpg", np.clip(g, 0, 1) * 255)
h = orig("cabeca_bruto.jpg").astype(np.float32) / 255; n = len(h); v, u = np.mgrid[0:n, 0:n].astype(np.float32) / n; abre = np.clip((1 - np.sqrt(((u - .497) / .150) ** 2 + ((v - .285) / .036) ** 2)) * 7, 0, 1); la = np.clip((.655 + .14 * np.exp(-((u - .5) / .25) ** 2) - v) * 40, 0, 1) * (1 - abre); la *= 1 - np.clip((v - .60) * 30, 0, 1) * np.clip((.36 - u) * 30, 0, 1)
tr = .5 + .5 * np.sin(u * n * 2 * np.pi / 7.) * np.cos(v * n * 2 * np.pi / 9. + np.sin(u * n * 2 * np.pi / 7.) * 1.2); bor = np.clip(1 - np.abs(np.sqrt(((u - .497) / .150) ** 2 + ((v - .285) / .036) ** 2) - 1.12) * 9, 0, 1); lan = np.array([.072, .078, .088], np.float32) * (.62 + .62 * tr[..., None]) * (.8 + .4 * ru(22)[..., None]) * (1 + .5 * bor[..., None]); h = h * np.array([1.5, 1.45, 1.4], np.float32) * (1 - la[..., None]) + lan * la[..., None]; grava("cabeca_bruto.jpg", np.clip(h, 0, 1) * 255)
nn = orig("cabeca_bruto_n.jpg").astype(np.float32) / 255; m = len(nn); k = cv2.resize(la, (m, m))[..., None]; t = cv2.resize(tr, (m, m)); gx, gy = cv2.Sobel(t, cv2.CV_32F, 1, 0), cv2.Sobel(t, cv2.CV_32F, 0, 1); q = np.stack([.5 - gx * .10, .5 + gy * .10, np.full_like(t, .97)], -1); grava("cabeca_bruto_n.jpg", np.clip(nn * (1 - k) + q * k, 0, 1) * 255)
o = orig("cabeca_bruto_r.jpg").astype(np.float32) / 255; k = cv2.resize(la, (len(o), len(o))); o[..., 1] = o[..., 1] * (1 - k) + .93 * k; grava("cabeca_bruto_r.jpg", o * 255)
# ---- mecha solta da mesma cor do cabelo pintado na cabeca
for q in ("trava3", "trava4"):
    if not os.path.exists(O + f"fio_{q}.png"): shutil.copy(G + f"fio_{q}.png", O + f"fio_{q}.png")
    f = cv2.imread(O + f"fio_{q}.png", cv2.IMREAD_UNCHANGED).astype(np.float32); c = cv2.imread(G + f"cabeca_{q}.jpg").astype(np.float32); n = len(c); z = c[int(.03 * n):int(.32 * n), int(.05 * n):int(.28 * n)].reshape(-1, 3); a = f[..., 3] > 128; z = z[z.mean(1) > 12]; mz, mf = z.mean(0), f[a][:, :3].mean(0); f[..., :3] = np.clip((f[..., :3] - mf) * .62 * (mz.mean() / mf.mean()) + mz * 1.12, 0, 255); f[..., :3][f[..., 3] < 60] = mz; cv2.imwrite(G + f"fio_{q}.png", f.astype(np.uint8)); print(q, mz, mf)
# ---- o capanga de colete tinha a mesma cara do Olimpio: barba preta, pele queimada de sol e cicatriz no supercilio
c = orig("cabeca_capanga8.jpg").astype(np.float32) / 255; n = len(c); v, u = np.mgrid[0:n, 0:n].astype(np.float32) / n; b = cv2.GaussianBlur(c, (0, 0), 3); sat = 1 - b.min(2) / np.maximum(b.max(2), 1e-3); ba = np.clip((.40 - sat) * 9, 0, 1) * np.clip((v - .30) * 14, 0, 1) * np.clip((.60 - v) * 20, 0, 1) * np.clip((.27 - np.abs(u - .5)) * 14, 0, 1); ba = cv2.GaussianBlur(ba, (0, 0), 5)[..., None]; det = c - cv2.GaussianBlur(c, (0, 0), 4)
ca = np.clip((.205 - b.mean(2)) * 14, 0, 1) * np.clip((.42 - v) * 20, 0, 1); ca = cv2.GaussianBlur(ca, (0, 0), 3)[..., None]; pel = c * np.array([.86, .78, .72], np.float32); bar = c * np.array([.40, .33, .29], np.float32) + det * .25; z = pel * (1 - ba) + bar * ba; z = z * (1 - ca * .45); olho = np.clip((v - .84) * 30, 0, 1)[..., None] * (u < .40)[..., None]; z = z * (1 - olho) + c * olho
for k in range(40): t = k / 39; cv2.circle(z, (int((.385 + .030 * t) * n), int((.205 + .062 * t + .004 * np.sin(t * 9)) * n)), 1, (.60, .43, .37), -1, cv2.LINE_AA)
grava("cabeca_capanga8.jpg", np.clip(z, 0, 1) * 255)
