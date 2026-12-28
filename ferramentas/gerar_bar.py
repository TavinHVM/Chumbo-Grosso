"""Modela o Bar do Tonho e a rua (dezembro de 1994), assa a luz indireta nos vertices e exporta.
Uso: python3.13 gerar_bar.py <pasta das fontes ttf> [rapido]"""
import sys, os, math, json
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np, bpy, bmesh
import malha as m
from malha import *
m.FONTES = sys.argv[1]; RAPIDO = "rapido" in sys.argv
SAI = AQUI + "/../assets/cenario"
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = np.random.default_rng(7); sorte = rng.random
pi = math.pi

# nome: [textura, metros por repeticao, tinta, aspereza, metal, verniz, relevo]
MAT = {
 "azulejo": ["azulejo", 1.2, "c9cdbf", .32, 0, 0, 1], "parede": ["reboco", 3.0, "b9b39c", .9, 0, 0, 1], "parede_verde": ["reboco", 3.0, "7f8f7c", .75, 0, 0, 1],
 "granilite": ["granilite", 1.1, "8f877a", .5, 0, .3, 1], "forro": ["forro", 1.5, "8d8068", .85, 0, 0, 1], "viga": ["madeira", 1.6, "5b4a3a", .8, 0, 0, 1],
 "madeira": ["madeira", 1.3, "8a6244", .5, 0, .8, 1], "madeira_escura": ["madeira", 1.1, "50372a", .45, 0, .8, 1], "caixote": ["madeira", 1.0, "a08863", .9, 0, 0, 1],
 "ocre": ["ocre", 3.4, "c9b28a", .9, 0, 0, 1.3], "creme": ["reboco", 2.6, "cfc3a2", .85, 0, 0, 1], "concreto": ["concreto", 2.6, "8a867d", .85, 0, 0, 1.2], "tijolo": ["tijolo", 2.4, "8d8880", .85, 0, 0, 1.2],
 "lata_v": ["lata", .9, "8c1a14", .5, .25, .5, .6], "lata_a": ["lata", .9, "b8893a", .5, .25, .5, .6], "lata_verde": ["lata", .9, "2f4a3d", .5, .25, .3, .6], "lata_cinza": ["lata", 1.1, "6f7475", .5, .5, 0, .6], "lata_branca": ["lata", 1.4, "c9c7bb", .4, .1, .5, .5], "lata_azul": ["lata", 1.2, "3d5568", .45, .3, .5, .5],
 "aco": ["", 1, "8d9094", .32, .9, 0, 0], "inox": ["", 1, "b9bcbe", .22, .95, 0, 0], "latao": ["", 1, "a9803c", .3, .9, 0, 0], "ferro": ["", 1, "26282a", .6, .5, 0, 0], "cobre": ["", 1, "8a5236", .4, .8, 0, 0],
 "preto": ["", 1, "0f0f10", .5, 0, 0, 0], "borracha": ["", 1, "171717", .85, 0, 0, 0], "branco": ["", 1, "d6d1c3", .35, 0, .5, 0], "vermelho": ["", 1, "8c1410", .4, 0, .5, 0], "amarelo": ["", 1, "c09030", .45, 0, .3, 0], "verde": ["", 1, "2c5a40", .45, 0, .3, 0], "azul": ["", 1, "27405f", .45, 0, .3, 0],
 "feltro": ["", 1, "1d4a33", .95, 0, 0, 0], "papel": ["", 1, "cfc6ad", .9, 0, 0, 0], "papelao": ["papelao", .8, "a08460", .95, 0, 0, 1], "couro": ["", 1, "5a1f18", .55, 0, .2, 0], "osso": ["", 1, "c9bc9c", .5, 0, .2, 0], "saco": ["", 1, "141518", .28, 0, .4, 0],
 "massa": ["", 1, "a86c2c", .75, 0, 0, 0], "cafe": ["", 1, "1a0d07", .1, 0, .5, 0], "planta": ["", 1, "33452c", .8, 0, 0, 0], "folha_a": ["", 1, "7f6a34", .85, 0, 0, 0], "terra": ["", 1, "2c2018", .95, 0, 0, 0],
}
# figuras com imagem propria: UV de 0 a 1
for n, asp in dict(tamandua=.5, chapa_letreiro=.55, quadro=.8, folhinha=.9, cartaz_baile=.9, cartaz_ouro=.9, cartaz_circo=.9, fliper_lado=.5, muro_pintado=.9).items(): MAT["fig_" + n] = ["fig", 1, n, asp, 0, 0, 0]
# coisas que acendem: cor, forca no jogo, forca na luz assada
LUZ = {"luz_lampada": ("ffcf86", 5.0, 9), "luz_neon_v": ("ff2a34", 5.5, 14), "luz_neon_a": ("ffb545", 4.5, 10), "luz_neon_b": ("bfe6ff", 3.4, 8), "luz_letra": ("e8d6ae", .75, 1.2), "luz_fria": ("dcefe4", 2.4, 5), "luz_geladeira": ("cfe4ee", 1.5, 4), "luz_vermelha": ("ff3020", 2.6, 4), "luz_verde": ("5fd08a", 2.0, 2), "luz_quente": ("ffb060", 1.6, 4)}
for n in ("tv", "fliper", "tamandua"): LUZ["tela_" + n] = ("c8d4d8" if n == "tv" else "d8b45a" if n == "tamandua" else "8f7fd0", {"tv": 1.7, "fliper": 1.5, "tamandua": .95}[n], 3)
def linear(c):
    v = np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return tuple(np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4))
def cores(n):
    if n in LUZ: c = linear(LUZ[n][0]); return (*c, LUZ[n][2], *c)
    t = MAT[n]; return linear({"fig": "8a7350"}.get(t[0], t[2]))

def cx(mat, p, t, ch=.012, r=(0, 0, 0), seg=1, g="fixo", div=0): por(mat, caixa(*t, ch, seg), p, r, grupo=g, divide=div)
def grade(M, passo):
    """fatia qualquer malha em quadriculado, pra receber luz assada"""
    V, F, _ = M; bm = bmesh.new(); vs = [bm.verts.new(v) for v in V]
    for f in F:
        try: bm.faces.new([vs[i] for i in f])
        except ValueError: pass
    for e in range(3):
        a, b = V[:, e].min(), V[:, e].max(); n = [0, 0, 0]; n[e] = 1
        for q in np.arange(math.floor(a / passo) * passo + passo, b, passo):
            if q - a > .03 and b - q > .03: c = [0, 0, 0]; c[e] = q; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=c, plane_no=n)
    bm.verts.index_update(); return m._bm(bm)
def tubo(mat, pts, r, n=8, g="fixo", suaviza=0, fechado=False): por(mat, cano(suave(pts, suaviza, fechado) if suaviza else pts, r, n, fechado), grupo=g)
def gira(mat, perfil, p, n=20, r=(0, 0, 0), g="fixo", esc=1.): por(mat, torno(perfil, n), p, r, esc, grupo=g)
def fig(nome, p, w, h, r=(0, 0, 0), g="fixo", borda=None):
    por(nome if nome.startswith("tela") else "fig_" + nome, quadro(w, h), p, r, grupo=g)
    if borda:
        R = rot(*r); q = lambda x, y, z=0: tuple(np.array(p) + R @ np.array([x, y, z]))
        for x, y, a, b in [(0, h / 2, w + .05, .035), (0, -h / 2, w + .05, .035), (w / 2, 0, .035, h), (-w / 2, 0, .035, h)]: por(borda, caixa(a, b, .03, .006), q(x, y), r, grupo=g)
def arco_porta(x0, x1, y0, y1, r, n=10): return [(x0, y0), (x1, y0)] + [(x1 - r + r * math.cos(a), y1 - r + r * math.sin(a)) for a in np.linspace(0, pi / 2, n)] + [(x0 + r - r * math.sin(a), y1 - r + r * math.cos(a)) for a in np.linspace(0, pi / 2, n)]
def recuo(c, d):
    """encolhe (d>0) ou cresce um contorno fechado"""
    P = np.array(c, float); n = len(P); out = []; area = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); s = 1 if area > 0 else -1
    for i in range(n):
        a = P[i] - P[i - 1]; b = P[(i + 1) % n] - P[i]; a, b = a / max(np.linalg.norm(a), 1e-9), b / max(np.linalg.norm(b), 1e-9)
        q = np.array([-a[1] - b[1], a[0] + b[0]]); q = q / max(np.linalg.norm(q), 1e-6); out.append(P[i] + s * q * d / max(abs(q @ np.array([-b[1], b[0]])), .4))
    return out
def moldura(mat, cont, z, perfil, aberto=False):
    """arrasta um perfil quadrado em volta de um contorno em pe (porta, janela, placa)"""
    P = [(x, y, z) for x, y in cont]; por(mat, cano(P, perfil, 8, not aberto))

PASSO = .8 if RAPIDO else .42
ALT = 3.5
exec(open(AQUI + "/bar_predio.py").read()); exec(open(AQUI + "/bar_dentro.py").read()); exec(open(AQUI + "/bar_rua.py").read()); exec(open(AQUI + "/bar_pecas.py").read())
exec(open(AQUI + "/bar_assar.py").read())
