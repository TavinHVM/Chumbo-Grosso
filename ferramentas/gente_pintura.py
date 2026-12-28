"""Pintura das texturas. Cada ponto da textura sabe onde fica no corpo, entao costura, dobra, sujeira e desgaste
sao pintados em 3D e nao quebram na emenda do UV."""
import numpy as np, cv2
from scipy.ndimage import distance_transform_edt

_rng = np.random.default_rng(11)
_L = 64
_TAB = [_rng.random((_L, _L, _L), np.float32) for _ in range(4)]


def ruido(p, freq, k=0):
    """ruido suave de 0 a 1 em 3D"""
    q = np.asarray(p, np.float32) * np.asarray(freq, np.float32) + 17.3 * (k + 1); i = np.floor(q); f = q - i; f = f * f * (3 - 2 * f); i = i.astype(np.int32) % _L; j = (i + 1) % _L; t = _TAB[k % 4]
    x0, y0, z0 = i.T; x1, y1, z1 = j.T; fx, fy, fz = f.T
    a = t[x0, y0, z0] * (1 - fz) + t[x0, y0, z1] * fz; b = t[x0, y1, z0] * (1 - fz) + t[x0, y1, z1] * fz
    c = t[x1, y0, z0] * (1 - fz) + t[x1, y0, z1] * fz; d = t[x1, y1, z0] * (1 - fz) + t[x1, y1, z1] * fz
    return (a * (1 - fy) + b * fy) * (1 - fx) + (c * (1 - fy) + d * fy) * fx

def nuvem(p, freq, oitavas=4, k=0):
    s, a, t = 0, 1.0, 0
    for o in range(oitavas): s = s + a * ruido(p, np.asarray(freq) * 2 ** o, k + o); t += a; a *= .5
    return np.clip((s / t - .5) * 1.7 + .5, 0, 1)

def crista(p, freq, k=0):
    """linha fina de dobra: 1 na crista, 0 longe"""
    return 1 - np.abs(ruido(p, freq, k) * 2 - 1)

def sobe(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def sino(x, larg): return np.exp(-(x / larg) ** 2)
def cor(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
def mistura(a, b, t): t = np.asarray(t)[..., None] if np.ndim(t) else t; return a * (1 - t) + b * t


class Tela:
    """a textura aberta em cima da malha: P posicao, N normal, uv0 lugar na foto antiga, parte"""
    def __init__(s, m, uv, n):
        s.n = n; s.m = m; img = np.full((n, n), -1, np.int32); q = np.round(uv * n * 16 - 8).astype(np.int32)
        for i in range(len(q)): cv2.fillConvexPoly(img, q[i], i, cv2.LINE_8, 4)
        s.ok = img >= 0; s.y, s.x = np.nonzero(s.ok); t = img[s.ok]; s.t = t
        a, b, c = uv[t, 0] * n, uv[t, 1] * n, uv[t, 2] * n; p = np.stack([s.x + .5, s.y + .5], 1)
        d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); d = np.where(np.abs(d) < 1e-9, 1e-9, d)
        w1 = ((p[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (p[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / d
        w2 = ((b[:, 0] - a[:, 0]) * (p[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (p[:, 0] - a[:, 0])) / d
        w = np.clip(np.stack([1 - w1 - w2, w1, w2], 1), 0, 1); s.w = (w / w.sum(1, keepdims=True)).astype(np.float32)
        s.P = s.vert(m.pos); nn = s.vert(m.normais()); s.N = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        s.uv0 = (m.uv[t] * s.w[..., None]).sum(1).astype(np.float32); s.parte = m.parte[t]
        g = m.pos[m.tri]; a3 = np.linalg.norm(np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]), axis=1); e = (uv[:, 1:] - uv[:, :1]) * n
        dens = np.sqrt(np.abs(e[:, 0, 0] * e[:, 1, 1] - e[:, 0, 1] * e[:, 1, 0]) / np.maximum(a3, 1e-12)); s.dens = np.clip(dens, 50, np.percentile(dens, 98))[t]
        s.perto = distance_transform_edt(~s.ok, return_distances=False, return_indices=True)
    def vert(s, v):
        """leva um valor por vertice pra textura"""
        v = np.asarray(v, np.float32)[s.m.tri[s.t]]; return (v * (s.w[..., None] if v.ndim == 3 else s.w)).sum(1)
    def foto(s, img):
        h, l = img.shape[:2]; k = len(s.x); L = 8192; q = -(-k // L)     # o remap do OpenCV nao aceita lista comprida: vira um tapete
        mx, my = np.zeros(q * L, np.float32), np.zeros(q * L, np.float32); mx[:k] = s.uv0[:, 0] * l - .5; my[:k] = s.uv0[:, 1] * h - .5
        r = cv2.remap(np.ascontiguousarray(img), mx.reshape(q, L), my.reshape(q, L), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
        return r.reshape(q * L, -1)[:k] if img.ndim == 3 else r.reshape(-1)[:k]
    def cheia(s, v):
        """de lista de pontos pra imagem inteira, com a borda esticada pra fora das ilhas"""
        v = np.asarray(v, np.float32); r = np.zeros((s.n, s.n) + v.shape[1:], np.float32); r[s.ok] = v; return r[tuple(s.perto)]
    def borra(s, v, px): return cv2.GaussianBlur(s.cheia(v), (0, 0), px)[s.ok]
    def le(s, img): return cv2.resize(img, (s.n, s.n), interpolation=cv2.INTER_CUBIC)[s.ok]
    def relevo(s, h):
        """altura em metros vira mapa de normal"""
        i = s.cheia(h); d = s.cheia(s.dens)
        dx, dy = cv2.Sobel(i, cv2.CV_32F, 1, 0, scale=1 / 8) * d, cv2.Sobel(i, cv2.CV_32F, 0, 1, scale=1 / 8) * d
        n = np.dstack([-dx, dy, np.ones_like(dx)]); return n / np.linalg.norm(n, axis=2, keepdims=True)


def salvar(caminho, img, q=93): cv2.imwrite(caminho, cv2.cvtColor((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, q])
def ler(caminho):
    i = cv2.imread(caminho, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    if i.ndim == 2: return i
    i[..., :3] = i[..., 2::-1]; return i

def fundo(foto, larg=26, forca=1.0):
    """altura tirada da foto: dobra e costura escura vira fundo. -1 a 1 mais ou menos"""
    l = foto[..., :3].mean(2); b = cv2.GaussianBlur(l, (0, 0), larg); r = (l + .08) / (b + .08) - 1
    return np.clip(cv2.GaussianBlur(r, (0, 0), 1.0), -1, 1) * forca

def costura(t, g, s=None, vao=.004, dupla=True, sulco=.0011):
    """g: distancia com sinal ate a linha da costura; s: distancia ao longo dela. Devolve altura e mascara de linha"""
    h = -sulco * sino(g, .0016) + sulco * .8 * (sino(g - .004, .0035) + sino(g + .004, .0035)); linha = np.zeros_like(h)
    if s is not None:
        for d in ((-vao * 1.5, vao * 1.5) if dupla else (vao * 1.5,)):
            l = sino(g - d, .0009) * (np.mod(s, .0052) < .0034); linha = np.maximum(linha, l); h = h - .0006 * sino(g - d, .0014) + .0007 * l
    return h, linha


def sombra(partes, uvs, quais, n=1024, amostras=24, dist=.12):
    """oclusao de ambiente no Cycles, com o personagem inteiro fazendo sombra. Devolve uma imagem por parte pedida"""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = amostras; sc.cycles.use_denoising = False
    w = bpy.data.worlds.new("w"); sc.world = w; w.light_settings.distance = dist; obs = {}
    mat = bpy.data.materials.new("m"); mat.use_nodes = True; no = mat.node_tree.nodes.new("ShaderNodeTexImage"); mat.node_tree.nodes.active = no
    for nome, m in partes.items():
        me = bpy.data.meshes.new(nome); me.from_pydata(m.pos.tolist(), [], m.tri.tolist())
        me.uv_layers.new(name="uv").data.foreach_set("uv", ((uvs[nome] if nome in uvs else m.uv) * [1, -1] + [0, 1]).astype(np.float32).ravel()); me.shade_smooth()
        ob = bpy.data.objects.new(nome, me); sc.collection.objects.link(ob); me.materials.append(mat); obs[nome] = ob
    r = {}
    for nome in quais:
        im = bpy.data.images.new(nome, n, n, float_buffer=True); no.image = im
        for o in obs.values(): o.select_set(o.name == nome)
        bpy.context.view_layer.objects.active = obs[nome]; bpy.ops.object.bake(type="AO", margin=6)
        a = np.zeros(n * n * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(n, n, 4)[::-1, :, 0]; r[nome] = cv2.GaussianBlur(cv2.medianBlur(a.astype(np.float32), 3), (0, 0), 1.2)
    return r
