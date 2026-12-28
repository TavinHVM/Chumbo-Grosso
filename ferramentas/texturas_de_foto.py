"""Texturas de foto (Poly Haven e ambientCG, CC0) no lugar das desenhadas.
Uso: python texturas_de_foto.py <pasta com os clones de github.com/zuujis-cc0>
Cada uma mantem o nome que o jogo ja usa. "neutra": tira a cor da tinta e deixa a ferrugem e a sujeira, porque o jogo pinta por cima."""
import sys, os, glob
import numpy as np, cv2
FONTE = sys.argv[1]; S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "texturas")
def acha(pad):
    f = glob.glob(f"{FONTE}/*/{pad}"); assert f, pad; return cv2.imread(f[0]).astype(np.float32) / 255
def le(n):
    if n[0].isupper(): return acha(f"{n}/2K-JPG/*_Color.jpg"), acha(f"{n}/1K-JPG/*_NormalGL.jpg"), acha(f"{n}/1K-JPG/*_Roughness.jpg")
    return acha(f"{n}/2k/*_diff_2k.jpg"), acha(f"{n}/1k/*_nor_gl_1k.jpg"), acha(f"{n}/1k/*_rough_1k.jpg")
def lum(a): return a @ np.array([.11, .59, .30], np.float32)
def neutra(a, quanto=1.):
    """divide pela cor da tinta (a mediana): a tinta vira cinza, o que fugia dela continua fugindo"""
    m = np.median(a.reshape(-1, 3), 0); return a / (m / lum(m[None])[0]) ** quanto
def brilho(a, alvo): return a * (alvo / max(lum(a).mean(), 1e-3))
def reta(a, f=.7):
    """tira a mancha enorme, que e o que denuncia a repeticao"""
    b = cv2.resize(cv2.GaussianBlur(cv2.copyMakeBorder(cv2.resize(a, (128, 128), interpolation=cv2.INTER_AREA), 64, 64, 64, 64, cv2.BORDER_WRAP), (0, 0), 24)[64:192, 64:192], a.shape[1::-1], interpolation=cv2.INTER_CUBIC)
    return a / np.maximum(b / b.mean((0, 1)), .2) ** f
def contraste(a, k):
    m = a.mean((0, 1)); return m + (a - m) * k
def grava(n, c, nm, r):
    q = lambda v: (np.clip(v, 0, 1) * 255).astype(np.uint8)
    cv2.imwrite(f"{S}/{n}.jpg", q(c), [1, 92]); cv2.imwrite(f"{S}/{n}_n.jpg", q(nm), [1, 94]); cv2.imwrite(f"{S}/{n}_r.jpg", q(r if r.ndim == 2 else r[..., 1]), [1, 90]); print(n, c.shape[:2], "brilho %.2f" % lum(c).mean())
def vira(c, nm, r):
    """um quarto de volta: a tabua deitada fica em pe, e o relevo acompanha"""
    c, nm, r = (np.rot90(v).copy() for v in (c, nm, r)); g, x = nm[..., 1].copy(), nm[..., 2].copy(); nm[..., 2] = 1 - g; nm[..., 1] = x; return c, nm, r

def cor_viva(a, k): l = lum(a)[..., None]; return l + (a - l) * k
def simples(n, fonte, alvo, tira=0., plano=.7, k=1., de_pe=False, viva=1.):
    c, nm, r = le(fonte)
    if c.shape[0] < c.shape[1] * .8: c, nm, r = (cv2.resize(np.tile(v, (3, 2, 1)), (t, t), interpolation=cv2.INTER_AREA) for v, t in ((c, 2048), (nm, 1024), (r, 1024)))   # foto mais larga que alta: 2 x 3 fecha um quadrado
    if de_pe: c, nm, r = vira(c, nm, r)
    c = reta(c, plano) if plano else c
    if tira: c = neutra(c, tira)
    if viva != 1.: c = cor_viva(c, viva)
    grava(n, brilho(contraste(c, k), alvo), nm, r)
simples("asfalto", "Asphalt025C", .22); simples("asfalto_ruim", "Asphalt026C", .21, k=1.25)
simples("concreto", "dirty_concrete", .47, .5); simples("reboco", "PaintedPlaster011", .50, 1., .5, viva=.6); simples("descascado", "white_rough_plaster", .74, 1., .5, .74)
simples("ocre", "rough_plaster_broken", .50, 0, .5); simples("tijolo", "Bricks003", .33, 0, .6)
simples("lata", "green_metal_rust", .72, 1., .8); simples("lata_velha", "rusty_metal_04", .52, .0, .6); simples("aco_podre", "rusty_metal_sheet", .50, .4, .6)
simples("tinta_madeira", "green_rough_planks", .62, 1., .6, de_pe=True, viva=.5); simples("madeira", "Planks011", .25, 0, .6, 1.1); simples("madeira_crua", "brown_planks_09", .40, .3, .7); simples("madeira_fina", "dark_wood", .30, .3)
simples("tinta_porta", "PaintedWood008A", .62, 1., .6, .8, de_pe=True, viva=.35)
simples("forro", "Planks010", .46, 1., .6); simples("taco", "herringbone_parquet", .34, 0, .6, 1.15); simples("granilite", "Terrazzo012", .60, .3, .5)
simples("fri_painel", "blue_metal_plate", .74, 1., .9, .55, viva=.12); simples("fri_zinco", "worn_corrugated_iron", .42, .5, .5); simples("fri_piso", "worn_tile_floor", .30, .3, .4); simples("brita", "Gravel008", .34, .5, .6); simples("telha", "clay_roof_tiles_02", .30, 0, .5)
simples("grama", "Grass001", .27, 0, .7, viva=.55)

# os desenhados que valem a pena (caquinho, ladrilho, azulejo, papel, carpete) ganham a sujeira e o desgaste de uma foto
V = os.path.join(FONTE, "antigas")
def suja(n, foto, forca, rel=.5, tam=2048, ajuste=None):
    c, nm, r = (cv2.imread(f"{V}/{n}{s}.jpg").astype(np.float32) / 255 for s in ("", "_n", "_r")); fc, fn, fr = le(foto)
    c = cv2.resize(c, (tam, tam), interpolation=cv2.INTER_LANCZOS4)
    if ajuste: c = ajuste(c)
    m0 = lum(c).mean(); g = lum(reta(cv2.resize(fc, (tam, tam)), .5)); g = g / g.mean(); c = c * np.clip(g, .25, 1.8)[..., None] ** forca; c = brilho(c, m0)
    fn = cv2.resize(fn, nm.shape[1::-1]) * 2 - 1; q = nm * 2 - 1; q[..., 1:] += fn[..., 1:] * rel; q /= np.linalg.norm(q, axis=2, keepdims=True)
    r = np.clip(r[..., 1] + (cv2.resize(fr[..., 1], nm.shape[1::-1]) - fr.mean()) * .8, .05, 1); grava(n, c, q * .5 + .5, r)
def rejunte(c):
    """caquinho de verdade tem rejunte de cimento, nao buraco preto"""
    e = np.clip((.16 - lum(c)) / .07, 0, 1)[..., None]; e = e * (c.max(2, keepdims=True) - c.min(2, keepdims=True) < .13); return c * (1 - e) + np.array([.27, .30, .32], np.float32) * e
suja("caquinho", "grey_plaster_02", .9, .35, ajuste=rejunte); suja("ladrilho", "dirty_concrete", .9); suja("azulejo", "plaster_grey_04", 1.0, .3); suja("papel_coqueiro", "grey_plaster_02", .55, .6)
suja("carpete", "dirty_concrete", .35, .2); suja("pastilha", "plaster_grey_04", .9, .3); suja("fri_azulejo", "dirty_concrete", .7, .3); suja("papelao", "plaster_grey_04", .7, .5)
# mancha grande, que passa por cima de tudo em escala de parede inteira
g = lum(reta(le("grey_plaster_02")[0], .3)); g2 = lum(reta(le("dirty_concrete")[0], .3)); g = cv2.resize(g / g.mean() * .5 + g2 / g2.mean() * .5, (1024, 1024), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(np.tile(g, (3, 3)), (0, 0), 3)[1024:2048, 1024:2048]
lo, hi = np.percentile(g, [2, 98]); cv2.imwrite(f"{S}/mancha.jpg", (np.clip((g - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8), [1, 90])
