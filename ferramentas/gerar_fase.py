"""Modela uma fase, assa a luz indireta nos vertices e exporta.
Uso: python3.13 gerar_fase.py <bar|estacao> <pasta das fontes ttf> [rapido|medio] [confere] [ver]
confere: nao assa, so procura face virada do avesso (parede invisivel) a partir dos lugares onde se anda.
olha: nao assa, fotografa a malha com as luzes da fase, da altura do jogador (ver_fase.py). VISTAS="nome:x,y,z:x,y,z:lente;..."
mede: nao assa, so grava em SAIDA a colisao, os vaos, o chao e o pe-direito de cada andar, pra ferramentas/medir_mapas.py"""
import sys, os, math, json
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np
try: import pyoidn; pyoidn.Device(1).commit()      # antes do bpy: o Blender traz um OIDN sem o filtro de mapa de luz, e no Windows vale o primeiro que carregar
except ImportError: pass
import bpy, bmesh
import malha as m
from malha import *
FASE = sys.argv[1]; m.FONTES = os.path.abspath(sys.argv[2]); RAPIDO = "rapido" in sys.argv; MEDIO = "medio" in sys.argv
SAI = os.environ.get("SAIDA") or AQUI + "/../assets/cenario"
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = np.random.default_rng(7); sorte = rng.random
pi = math.pi

# nome: [textura, metros por repeticao, tinta, aspereza, metal, verniz, relevo]
MAT = {
 "azulejo": ["azulejo", 1.2, "c9cdbf", .32, 0, 0, 1], "parede": ["reboco", 3.0, "b9b39c", .9, 0, 0, 1], "parede_verde": ["reboco", 3.0, "7f8f7c", .75, 0, 0, 1],
 "granilite": ["granilite", 1.1, "8f877a", .5, 0, 0.12, 1], "forro": ["forro", 1.5, "8d8068", .85, 0, 0, 1], "viga": ["madeira_crua", 1.6, "5b4a3a", .8, 0, 0, 1],
 "madeira": ["movel", 1.3, "8a6244", .5, 0, 0.35, 1], "madeira_escura": ["movel", 1.1, "50372a", .45, 0, 0.3, 1], "caixote": ["madeira_crua", 1.0, "a08863", .9, 0, 0, 1],
 "ocre": ["ocre", 3.4, "c9b28a", .9, 0, 0, 1.3], "creme": ["reboco", 2.6, "cfc3a2", .85, 0, 0, 1], "concreto": ["concreto", 2.6, "8a867d", .85, 0, 0, 1.2], "tijolo": ["tijolo", 2.4, "cfc6ba", .85, 0, 0, 1.2],
 "lata_v": ["lata", .9, "8c1a14", .5, .25, .5, .6], "lata_a": ["lata", .9, "b8893a", .5, .25, .5, .6], "lata_verde": ["lata", .9, "2f4a3d", .5, .25, 0.1, .6], "lata_cinza": ["lata", 1.1, "6f7475", .5, .5, 0, .6], "lata_branca": ["lata", 1.4, "c9c7bb", .4, .1, 0.25, .5], "lata_azul": ["lata", 1.2, "3d5568", .45, .3, .5, .5],
 "aco": ["", 1, "8d9094", .32, .9, 0, 0], "inox": ["", 1, "b9bcbe", .22, .95, 0, 0], "latao": ["", 1, "a9803c", .3, .9, 0, 0], "ferro": ["", 1, "26282a", .6, .5, 0, 0], "cobre": ["", 1, "8a5236", .4, .8, 0, 0],
 "preto": ["", 1, "0f0f10", .5, 0, 0, 0], "borracha": ["", 1, "171717", .85, 0, 0, 0], "branco": ["", 1, "d6d1c3", .35, 0, 0.2, 0], "vermelho": ["", 1, "8c1410", .4, 0, .5, 0], "amarelo": ["", 1, "c09030", .45, 0, .3, 0], "verde": ["", 1, "2c5a40", .45, 0, .3, 0], "azul": ["", 1, "27405f", .45, 0, .3, 0],
 "feltro": ["", 1, "1d4a33", .95, 0, 0, 0], "papel": ["", 1, "cfc6ad", .9, 0, 0, 0], "papelao": ["papelao", .8, "a08460", .95, 0, 0, 1], "couro": ["", 1, "5a1f18", .55, 0, .2, 0], "osso": ["", 1, "c9bc9c", .5, 0, .2, 0], "saco": ["", 1, "141518", .28, 0, .4, 0],
 "massa": ["", 1, "a86c2c", .75, 0, 0, 0], "cafe": ["", 1, "1a0d07", .1, 0, .5, 0], "planta": ["", 1, "33452c", .8, 0, 0, 0], "folha_a": ["", 1, "7f6a34", .85, 0, 0, 0], "terra": ["", 1, "2c2018", .95, 0, 0, 0],
 # daqui pra baixo entrou depois do bar: material novo sempre no fim, pra nao trocar a ordem da paleta
 "desc_creme": ["descascado", 4.6, "c4b48c", .85, 0, 0, 1], "desc_verde": ["descascado", 4.0, "8fa08c", .8, 0, 0, 1], "desc_azul": ["descascado", 3.0, "7f92a0", .8, 0, 0, 1], "desc_branco": ["descascado", 5.2, "c9c6bb", .85, 0, 0, 1], "teto": ["descascado", 5.6, "a9a392", .9, 0, 0, 1],
 "pastilha": ["pastilha", 1.44, "6f8f86", .35, 0, 0, 1], "pastilha_v": ["pastilha", 1.44, "8c4030", .35, 0, 0, 1], "tabua_verde": ["tinta_madeira", 1.9, "4d6a58", .75, 0, 0, 1], "tabua_azul": ["tinta_madeira", 1.5, "4a6175", .75, 0, 0, 1], "tabua_crua": ["madeira_crua", .9, "8d7a5e", .95, 0, 0, 1.2],
 "brita": ["brita", 1.4, "8c867c", .95, 0, 0, 1.4], "vagao_v": ["lata_velha", 1.3, "6e2a1c", .7, .2, 0, 1], "vagao_a": ["aco_podre", 1.3, "2f4657", .5, .2, 0.08, 1], "vagao_c": ["aco_podre", 1.3, "b8a878", .5, .2, 0.08, 1], "aco_velho": ["lata_velha", .8, "5a5048", .7, .5, 0, 1],
 "lona": ["", 1, "8a7f62", .85, 0, 0, 0], "tabua_branca": ["tinta_madeira", 1.9, "928d7c", .75, 0, 0, 1], "taco_g": ["taco", 1.6, "b09a80", .5, 0, 0.3, 1], "telha": ["telha", 2.0, "b08a70", .95, 0, 0, 1.2],
 "couro_verde": ["", 1, "26382c", .5, 0, .3, 0], "caroco": ["", 1, "d8a022", .35, 0, .6, 0], "plastico": ["", 1, "9aa0a0", .25, 0, .4, 0], "jornal": ["", 1, "a39c88", .95, 0, 0, 0], "gelo": ["", 1, "b9c6cc", .3, 0, .5, 0],
 # armas novas (obj_armas_2.py)
 "oxidado": ["", 1, "1e2126", .36, .75, 0, 0], "fosfato": ["", 1, "2c2f33", .55, .5, 0, 0], "polimero": ["", 1, "141516", .72, 0, .1, 0], "areia": ["", 1, "75634a", .7, 0, 0, 0], "oliva": ["", 1, "3b4130", .7, 0, 0, 0],
 "niquel": ["", 1, "a2a4a6", .3, .9, 0, 0], "lente": ["", 1, "1c2748", .06, .3, 1, 0], "barbante": ["", 1, "8c7650", .95, 0, 0, 0], "fio": ["", 1, "dcdfe0", .26, .5, 0, 0],
 "coronha": ["madeira_fina", 1, "b4835a", .42, 0, .6, .5], "nogueira": ["madeira_fina", 1, "a08c72", .5, 0, .4, .5], "cabo": ["madeira_fina", -1, "9a7c5e", .45, 0, .5, .5], "coronha_e": ["madeira_fina", 1, "6a5844", .7, 0, 0, .5], "lamina": ["concreto", 5, "b3b0aa", .4, .75, 0, .12],
 # hotel (hot_*.py)
 "papel_t": ["papel_coqueiro", 1.9, "cbb88a", .85, 0, 0, .8], "papel1": ["papel_coqueiro", 1.9, "a9b894", .85, 0, 0, .8], "papel2": ["papel_coqueiro", 1.9, "c79c84", .85, 0, 0, .8], "papel3": ["papel_coqueiro", 1.9, "93a9b0", .85, 0, 0, .8],
 "carpete_v": ["carpete", 1.5, "6d1f1a", .95, 0, 0, 1], "carpete_m": ["carpete", 1.5, "4a1916", .34, 0, .6, .7], "pastilha_a": ["pastilha", 1.44, "8fb7bf", .3, 0, 0, 1], "azulejo_a": ["azulejo", 1.2, "9fc0c2", .3, 0, 0, 1], "ocre_h": ["ocre", 3.4, "b9a184", .9, 0, 0, 1.3],
 "tinta_porta": ["tinta_porta", 2.2, "a49c86", .5, 0, 0.08, .5], "tinta_porta_v": ["tinta_porta", 2.2, "6f8274", .5, 0, 0.08, .5],
 "lencol": ["", 1, "b3ada0", .95, 0, 0, 0], "colcha": ["", 1, "4b2a2c", .95, 0, 0, 0], "pano_branco": ["tecido", .35, "cfccc2", .95, 0, 0, .6], "pano_azul": ["tecido", .35, "5b7390", .95, 0, 0, .6], "pano_lona": ["tecido", .35, "a08f66", .95, 0, 0, .6], "chao_lote": ["mofo", 5.0, "6b6455", .95, 0, 0, 1], "folha_e": ["", 1, "10180f", .95, 0, 0, 0], "casca": ["casca", 1.1, "a89c8c", .92, 0, 0, 1.2], "vidro_carro": ["vidro", 2, "20282a", .05, 0, 0, 0], "neon_morto": ["", 1, "54484a", .2, 0, .6, 0], "palha": ["", 1, "8a6f42", .9, 0, 0, 0],
}
# figuras com imagem propria: UV de 0 a 1
for n, asp in dict(tamandua=.5, chapa_letreiro=.55, quadro=.8, folhinha=.9, cartaz_baile=.9, cartaz_ouro=.9, cartaz_circo=.9, fliper_lado=.5, muro_pintado=.9, mural=.9, mapa=.85, jornal=.95).items(): MAT["fig_" + n] = ["fig", 1, n, asp, 0, 0, 0]
for n, asp in dict(sereia=.3, baleia=.35, marinha=.6, fotos=.45, retrato=.4).items(): MAT["fig_" + n] = ["fig", 1, n, asp, 0, 0, 0]   # hotel
# frigorifico (fri_*.py): so material com textura, pra nao mexer na paleta
MAT.update({"azulejo_b": ["fri_azulejo", 2.4, "b4b5af", .4, 0, 0, 1], "azulejo_v": ["fri_azulejo", 2.4, "7a1f18", .4, 0, 0, 1], "painel": ["fri_painel", 1.2, "a2a8aa", .52, .1, 0, .8], "zinco": ["fri_zinco", 1.1, "a4a8aa", .75, .3, 0, 1], "piso_b": ["fri_piso", 1.4, "aaa59c", .8, 0, 0.08, 1], "geada": ["fri_geada", .9, "c6d4dc", .7, 0, 0, 1.2],
 "chapa": ["fri_painel", 1.6, "7f878a", .60, .2, 0, .7], "pint_b": ["fri_painel", 2.1, "b9b7ab", .45, .1, 0.2, .4], "pint_v": ["fri_painel", 2.1, "8e2018", .42, .1, 0.25, .4], "pint_a": ["fri_painel", 2.1, "3f5a70", .42, .1, 0.25, .4], "pint_g": ["fri_painel", 1.3, "41605a", .5, .15, 0.1, .5]})
for n in ("placa", "bau", "caixa", "degelo", "avisos", "diploma", "cortes", "higiene", "lousa", "manometro", "termometro", "pano", "nomes"): MAT["fig_fri_" + n] = ["fig", 1, "fri_" + n, .85 if n != "manometro" else .3, 0, 0, 0]
MAT.update({"grama": ["grama", 1.7, "8f9a80", .95, 0, 0, 1.2], "espelho_dagua": ["fri_painel", 3.0, "1c2830", .06, .1, 1, .3], "grelha": ["fri_painel", .5, "5a5f62", .55, .6, 0, 1], "lona_v": ["reboco", 2.4, "8a1c14", .92, 0, 0, .3]})   # praca
# acabamentos novos (paredes.py): cada fase com a parede dela, em vez do mesmo descascado em todo canto
for _c, _h in dict(creme="cbbd98", verde="93a48f", azul="8296a4", branco="cfccc1", salmao="c4a184").items():
    MAT.update({f"trinca_{_c}": ["trinca", 2.6, _h, .82, 0, 0, .8], f"massa_{_c}": ["massa", 3.1, _h, .85, 0, 0, .8], f"lasca_{_c}": ["lasca", 2.8, _h, .82, 0, 0, .9], f"mofo_{_c}": ["mofo", 3.0, _h, .9, 0, 0, .9]})
MAT.update({"laje": ["laje", 3.2, "b3afa6", .9, 0, 0, 1], "forro_placa": ["forro_placa", 5.0, "c9c5b8", .9, 0, 0, .8], "lambri": ["lambri", 1.5, "d8c0a4", .5, 0, 0.18, 1]})
def _troca(m_, x, y, z):
    if FASE == "secretaria":
        if m_ == "teto": return "laje" if y < 0 else "massa_branco" if y > 8.4 else "forro_placa"
        if m_ == "desc_branco": return "mofo_branco" if y < -.3 else "trinca_branco" if z > -12.4 else "massa_branco"
        if m_ == "desc_creme": return "trinca_creme" if y < 4 else "massa_creme"
        if m_ == "desc_azul": return "mofo_azul" if y < -.3 else "lasca_azul"
    if FASE == "frigorifico":
        if m_ == "teto": return "trinca_branco" if x > 13 and y > 6 else "laje"
        if z < -.05 and m_ == "desc_branco": return "lasca_branco"
        if z < -.05 and m_ in ("desc_verde", "desc_azul"): return m_.replace("desc", "lasca")
    if FASE == "hotel":
        if y < -.3 and m_ == "teto": return "laje"
        if m_ in ("desc_creme", "desc_verde", "desc_azul", "desc_branco"): return m_.replace("desc", "mofo" if y < -.3 else "lasca")
    if FASE == "estacao":
        if m_ in ("desc_creme", "desc_verde") and z < 0: return m_.replace("desc", "lasca")
        if m_ == "desc_branco" and x > 6: return "lasca_branco"
    if FASE == "praca":
        if m_ == "teto": return "massa_branco" if z < -40 else "lasca_branco"
        if m_ in ("desc_azul", "desc_creme"): return m_.replace("desc", "lasca")
    if FASE == "galeria" and m_.startswith("desc_"): return m_.replace("desc", "mofo")
    return m_
# coisas que acendem: cor, forca no jogo, forca na luz assada
LUZ = {"luz_lampada": ("ffcf86", 5.0, 9), "luz_neon_v": ("ff2a34", 5.5, 14), "luz_neon_a": ("ffb545", 4.5, 10), "luz_neon_b": ("bfe6ff", 3.4, 8), "luz_letra": ("e8d6ae", .75, 1.2), "luz_fria": ("dcefe4", 2.4, 5), "luz_geladeira": ("cfe4ee", 1.5, 4), "luz_vermelha": ("ff3020", 2.6, 4), "luz_verde": ("5fd08a", 2.0, 2), "luz_quente": ("ffb060", 1.6, 4), "luz_globo": ("ffe2b0", 2.2, 8), "luz_relogio": ("f3dfae", 1.1, 2.5)}
LUZ["luz_neon_h"] = ("ff1822", 2.6, 11); LUZ["luz_janela"] = ("ffb866", 1.5, 5)   # hotel
for n in ("tv", "fliper", "tamandua"): LUZ["tela_" + n] = ("c8d4d8" if n == "tv" else "d8b45a" if n == "tamandua" else "8f7fd0", {"tv": 1.7, "fliper": 1.5, "tamandua": .95}[n], 3)
LUZ["tela_fri_placa"] = ("d8b890", .8, 1.6)
# janela e vitrine com comodo dentro (janelas.py). "_a" e a mesma folha com a luz apagada: aparece no jogo, mas nao entra na luz assada
LUZ["tela_janelas"] = ("ffbe78", 1.25, 5); LUZ["tela_janelas_a"] = ("806040", .42, 0); LUZ["tela_vitrines"] = ("d8d0c0", 1.35, 3); LUZ["tela_vidro_arame"] = ("3a4252", 1.0, .25); LUZ["luz_placa"] = ("f2e2ba", .8, 2.2)
def vidraca(w, h, acesa, r):
    """(material, malha) de uma janela com alguem morando dentro. O corte da foto acompanha a forma do vao"""
    i = int(r.choice(10, p=[.14, .12, .10, .13, .10, .08, .13, .07, .02, .11])) if acesa else 10 + int(r.integers(6)); k = (w / h) / (1.35 / 1.6); du, dv = (.496, .496 / k) if k > 1 else (.496 * k, .496); cv = .5 + (.496 - dv) * .6; l = -1 if r.random() < .5 else 1; q = quadro(w, h)
    return ("tela_janelas" if acesa else "tela_janelas_a"), (q[0], q[1], [[((i % 4 + .5 + l * s * du) / 4, (i // 4 + cv + t * dv) / 4) for s, t in ((-1, 1), (1, 1), (1, -1), (-1, -1))]])
def _vj(w, h, chave, acesas=.34):
    """janela de vizinho: sorteio fixo pela chave, pra fachada nao mudar a cada geracao"""
    r = np.random.default_rng(abs(int(chave * 97)) + 5); return vidraca(w, h, r.random() < acesas, r)
def linear(c):
    v = np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return tuple(np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4))
def cores(n):
    if n in LUZ: c = linear(LUZ[n][0]); return (*c, LUZ[n][2], *c)
    t = MAT[n]; return linear({"fig": "8a7350"}.get(t[0], t[2]))

# letra de placa: em vez de recorte 3D liso (parecia plastico), tinta pintada a mao ou com molde, gasta (letreiro.py)
import letreiro as _lt
import regua as _rg
ESTICA = {"muro", "friso", "chapa", "laje", "piso_", "forro_", "chao_", "corredor", "quarto", "patamar", "pat2", "chao_s", "teto_s", "par_b", "sanca", "_instala", "comodo", "rolo", "fach"}   # o que e parede, piso, forro e friso: a regua (regua.py) estica; movel anda inteiro
def _jeito():
    """de quem e a peca: "mole" estica, "duro" anda pelo proprio meio, (x, z) anda junto com o movel de que faz parte.
    Vale a funcao mais de fora que recebe um lugar: a roda do onibus chama com medida do onibus, quem sabe onde ele esta e o onibus"""
    f = sys._getframe(2); mole = so_x = None; ancora = None
    while f is not None and f.f_code.co_name != "<module>":
        c = f.f_code; a = c.co_varnames[:c.co_argcount]; l = f.f_locals
        if c.co_name in ESTICA: mole = "mole"
        elif c.co_name == "fig": mole = mole or "duro"
        for u, v in (("x", "z"), ("px", "pz")):
            if u in a and v in a: ancora = (float(l[u]), float(l[v]))
        if "x" in a and "z" not in a: so_x = (float(l["x"]), None)
        f = f.f_back
    return ancora or mole or so_x
JEITO, SOLJ, CILJ = {}, {}, {}
_por_0 = por
def por(mat, M, pos=(0, 0, 0), r=(0, 0, 0), esc=1., grupo="fixo", divide=0.):
    _por_0(mat, M, pos, r, esc, grupo, divide)
    if FASE in _rg.LINHAS:
        j = _jeito()
        if j: JEITO[(grupo, mat, len(baldes[(grupo, mat)][0]) - 1)] = j
def _regua():
    """afasta os dois lados de cada corte da planta (regua.py). Roda depois que tudo foi posto, e antes de separar em lotes"""
    if FASE not in _rg.LINHAS: return
    L_ = lambda p: _rg.leva(FASE, p); avisa = []; nv = nm = 0
    for (g, mt), (Vs, F, UV, _) in baldes.items():
        if not g.startswith("fixo"): continue
        ini = np.cumsum([0] + [len(v) for v in Vs]); mudou = {}
        for i, V in enumerate(Vs):
            V = np.asarray(V, float); lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2; j = JEITO.get((g, mt, i)); c = np.array([j[0], c[1], c[2] if j[1] is None else j[1]]) if isinstance(j, tuple) else c; X, Z = _rg.LINHAS[FASE](*c); N = V.copy()
            for e, C in ((0, X), (2, Z)):
                cruza = [q for q, _d in C if lo[e] < q < hi[e]]
                if cruza and (j == "mole" or j is None and hi[e] - lo[e] >= 3.): N[:, e] = _rg.anda(V[:, e], C); mudou[i] = V
                else:
                    N[:, e] += _rg.anda(c[e], C) - c[e]
                    if cruza and j is None and hi[e] - lo[e] > .25: avisa.append((round(float(hi[e] - lo[e]), 2), "xyz"[e], mt, *np.round(c, 1).tolist()))
            Vs[i] = N; nv += 1
        if mudou and not mt.startswith(("fig_", "luz_", "tela_", "pixo_")):      # a textura continua no tamanho: a face cresceu, a figura dela tambem cresce
            for k, f in enumerate(F):
                i = int(np.searchsorted(ini, f[0], "right")) - 1
                if i not in mudou: continue
                idx = np.array(f) - ini[i]; A_, B_ = mudou[i][idx], Vs[i][idx]
                if np.abs((B_ - B_[0]) - (A_ - A_[0])).max() < 1e-6: continue
                U = np.array(UV[k], float); K, *_r = np.linalg.lstsq(A_ - A_[0], U - U[0], rcond=None); UV[k] = [tuple(q) for q in (B_ - B_[0]) @ K + U[0]]; nm += 1
    for i, q in enumerate(SOL):
        giro = abs(q[6]) > 1; j = SOLJ.get(i)
        if isinstance(j, tuple): c = (j[0], q[1], q[2] if j[1] is None else j[1]); n_ = _rg.leva(FASE, c); p, t = (q[0] + n_[0] - c[0], q[1], q[2] + n_[2] - c[2]), q[3:6]
        else: p, t = _rg.estica(FASE, q[:3], q[3:6], giro, j == "mole")
        SOL[i] = [round(float(v), 3) for v in (*p, *t, q[6])]
    for i, q in enumerate(CIL): j = CILJ.get(i); c = (j[0], q[1], q[2] if j[1] is None else j[1]) if isinstance(j, tuple) else q[:3]; n_ = _rg.leva(FASE, c); q[0], q[2] = round(q[0] + n_[0] - c[0], 3), round(q[2] + n_[2] - c[2], 3)
    for d in LAMP:
        d["p"] = [round(v, 3) for v in L_(d["p"])]
        if "alvo" in d: d["alvo"] = L_(d["alvo"])
    for i, q in enumerate(JANELAS): p, t = _rg.estica(FASE, q[:3], q[3:6], False, True); JANELAS[i] = [round(float(v), 3) for v in (*p, *t)]
    for i, (p, n, d, w, e) in enumerate(PASSAGENS): PASSAGENS[i] = (L_(p), n, d, w, e)
    OLHOS[:] = [L_(p) for p in OLHOS]
    for r in globals().get("RAMPAS", []): c = ((r[0] + r[1]) / 2, (r[3] + r[5]) / 2, (r[2] + r[4]) / 2); X, Z = _rg.LINHAS[FASE](*c); r[0], r[1], r[2], r[4] = float(_rg.anda(r[0], X)), float(_rg.anda(r[1], X)), float(_rg.anda(r[2], Z)), float(_rg.anda(r[4], Z))
    print("regua:", nv, "pecas,", nm, "faces esticadas; movel em cima da linha:", len(avisa), flush=True)
    if "confere" in sys.argv or "mede" in sys.argv: [print("  em cima da linha", *q) for q in sorted(avisa, reverse=True)[:60]]
class _Letra(tuple): pass
_texto_m, _por_m = texto, por
def texto(t, fonte, tam, esp=.02, ch=.003, res=4, alinha='CENTER', gordo=0.):
    M = _texto_m(t, fonte, tam, esp, ch, res, alinha, gordo)
    if esp > .03 or tam < .07 or not t.strip(): return M
    L_ = _Letra(M); L_.letra = (t, fonte, tam); return L_
def por(mat, M, pos=(0, 0, 0), r=(0, 0, 0), esc=1., grupo="fixo", divide=0.):
    q = getattr(M, "letra", None)
    if q is None or not grupo.startswith("fixo") or mat in LUZ or mat.startswith(("luz_", "tela_", "fig_")): return _por_m(mat, M, pos, r, esc, grupo, divide)
    V = np.asarray(M[0], float); lo, hi = V.min(0), V.max(0); w, h_ = hi[0] - lo[0], hi[1] - lo[1]; hx = MAT[mat][2]; cor = tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))
    jeito = "molde" if q[1] == "bebas" and q[2] >= .15 and FASE in ("frigorifico", "galeria", "secretaria", "estacao") else "pincel"
    nome, kx, ky = _lt.faz(q[0], q[1], cor, jeito, w / h_, m.FONTES); MAT[nome] = ["pixo", 1, nome, .75, 0, 0, 0]
    _por_m(nome, aplica(quadro(w * kx, h_ * ky), ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] + .002)), pos, r, esc, grupo)
CONTA = {}
if "conta" in sys.argv:
    _por = m.por
    def por(mat, M, *a, **k):
        f = sys._getframe(1)
        while f.f_back and f.f_code.co_name in ("cx", "tubo", "gira", "<listcomp>", "fig", "face", "por"): f = f.f_back
        n0 = f"{f.f_code.co_name}:{f.f_lineno if f.f_code.co_name == '<module>' else ''}"; CONTA[n0] = CONTA.get(n0, 0) + sum(len(x) for x in M[1]); return _por(mat, M, *a, **k)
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
import pixo as _px
def pixo(t, tam, cor, p, r=(0, 0, 0), jeito="mao"):
    """pichacao de spray; tam = altura da letra"""
    nome, prop = _px.faz(t, jeito, _px.CORES[cor]); h_ = tam * 1.9 * (3.7 + 2.75 * t.count("\n")) / 3.7; MAT[nome] = ["pixo", 1, nome, .75, 0, 0, 0]; por(nome, quadro(h_ * prop, h_), p, r)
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

PASSO = .8 if RAPIDO else .55 if MEDIO else .42
# colisao, luz e objetivos que o modelador combina com o jogo, pra ninguem medir a mesma parede duas vezes
SOL, CIL, LAMP = [], [], []
def sol(p, t, giro=0):
    if FASE in _rg.LINHAS: SOLJ[len(SOL)] = _jeito()
    SOL.append([round(float(v), 3) for v in (*p, *t, giro)])
def cil(p, r, alt):
    if FASE in _rg.LINHAS: CILJ[len(CIL)] = _jeito()
    CIL.append([round(float(v), 3) for v in (*p, r, alt)])
def lamp(p, cor, forca, alcance, viva=False, gente=.0, **k):
    """viva = o jogo calcula a luz na hora, com sombra, e so o rebote e assado. Senao vai toda assada; gente = quanto dela acende nos bonecos"""
    LAMP.append(dict(p=[round(float(v), 3) for v in p], cor=cor, forca=forca, alcance=alcance, viva=viva, gente=gente, **k))

def tartaruga(p, ry, cor="ffc078", forca=2.4, alcance=7, gente=.7, mat="ferro", **k):
    """luminaria de parede de corredor de servico: corpo de ferro fundido, vidro e grade. A luz vai assada"""
    R = rot(0, ry, 0); q = lambda a, b, c: tuple(np.array(p, float) + R @ np.array((a, b, c), float)); V = lambda M, d, r=(0, 0, 0): por(mat, aplica(M, d, r), p, (0, ry, 0))
    V(torno([(0, 0), (.15, 0), (.155, .02), (.15, .05), (.125, .06), (.12, .045)], 24), (0, 0, 0), (90, 0, 0)); por("luz_lampada", aplica(esfera(.105, 16, 8, .7), (0, 0, .045)), p, (0, ry, 0)); [por(mat, cano([q(-.14 * c, -.14 * s, .05), q(-.09 * c, -.09 * s, .115), q(0, 0, .135), q(.09 * c, .09 * s, .115), q(.14 * c, .14 * s, .05)], .007, 5)) for c, s in ((1, 0), (0, 1))]
    por(mat, cano([q(0, .14, .02), q(0, 1.1, .02)], .011, 6)); lamp(q(0, -.04, .28), cor, forca, alcance, gente=gente, **k)

JANELAS = []
PASSAGENS = []     # todo vao de porta: (centro no chao, normal, direcao, largura, grossura da parede)
def _portas_livres():
    """na frente de toda porta tem que caber uma pessoa passando: acusa movel, vaso e arquivo a menos de um passo do vao"""
    vistos = set()
    for (x, y, z), n, d, larg, esp in PASSAGENS:
        ch = (round(x * 2), round(y), round(z * 2))
        if ch in vistos: continue
        vistos.add(ch)
        for s in (-1, 1):
            for k in (.45, .85):
                for u in np.linspace(-1, 1, 3) * max(0., min(larg, 1.6) / 2 - .34):
                    px_, pz_ = x + n[0] * s * (esp / 2 + k) + d[0] * u, z + n[1] * s * (esp / 2 + k) + d[1] * u
                    for q in SOL:
                        if q[4] > 2.1 or q[1] + q[4] / 2 < y + .25 or q[1] - q[4] / 2 > y + 1.6: continue
                        a = math.radians(q[6]); lx = (px_ - q[0]) * math.cos(a) - (pz_ - q[2]) * math.sin(a); lz = (px_ - q[0]) * math.sin(a) + (pz_ - q[2]) * math.cos(a)
                        if abs(lx) < q[3] / 2 + .28 and abs(lz) < q[5] / 2 + .28: print(f"PORTA APERTADA vao ({x:.1f} {y:.1f} {z:.1f}) larg {larg:.1f}: movel em ({q[0]} {q[1]} {q[2]}) tamanho ({q[3]} {q[4]} {q[5]})"); break
                    else: continue
                    break
                else: continue
                break
PARES = set()
FILA, OCUPA, _LIVRE = [], [], [None]   # o eletroduto so entra depois de tudo pronto, desviando do que ja esta na parede
_por_o = por
def por(mat, M, pos=(0, 0, 0), r=(0, 0, 0), esc=1., *a, **k):
    if not k.get("divide") or len(M[1]) > 1:
        V = np.asarray(M[0], float) * esc; lo, hi = V.min(0), V.max(0); R_ = rot(*r); Q_ = np.array([(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) @ R_.T + np.asarray(pos, float); lo, hi = Q_.min(0), Q_.max(0); t_ = hi - lo
        if t_.max() < 3.2 and not (t_[1] < .2 and max(t_[0], t_[2]) > 1.2): OCUPA.append((*lo, *hi))
    return _por_o(mat, M, pos, r, esc, *a, **k)
def _instala_tudo():
    global FILA
    fora_ = lambda a, b, L, p: abs((b - a)[0] * (p - a)[1] - (b - a)[1] * (p - a)[0]) / L
    O = np.array(OCUPA) if OCUPA else np.zeros((0, 6)); fila, FILA = FILA, []; ok = 0
    for a, b, L, y0, y1, esp, vaos, A, B, pt in fila:
        # parede em dois andares de altura (escada, pe direito duplo): sem teto em cima ou sem chao embaixo, nao leva tomada nem friso
        if any(o[2] > 1 and (abs(o[3] - y1) < .05 or abs(o[4] - y0) < .05) and fora_(a, b, L, o[0]) < .12 and fora_(a, b, L, o[1]) < .12 and min(max((o[0] - a) @ (b - a), (o[1] - a) @ (b - a)) / L, L) - max(min((o[0] - a) @ (b - a), (o[1] - a) @ (b - a)) / L, 0) > .3 for o in fila): continue
        lo = np.array([min(a[0], b[0]), y0, min(a[1], b[1])]) - .25; hi = np.array([max(a[0], b[0]), y1, max(a[1], b[1])]) + .25
        perto = O[((O[:, :3] < hi) & (O[:, 3:] > lo)).all(1)]
        def livre(p, w=.05, perto=perto): p = np.asarray(p, float); return not ((perto[:, :3] < p + w) & (perto[:, 3:] > p - w)).all(1).any()
        _LIVRE[0] = livre; _instala(a, b, L, y0, y1, esp, vaos, A, B, pt); ok += 1
    print("instalacao", ok, "paredes de", len(fila), flush=True)
def _instala(a, b, L, y0, y1, esp, vaos, A, B, pt):
    """eletroduto aparente, interruptor do lado da porta, tomada, caixa de passagem e o friso de cima: reforma barata que todo predio velho tem"""
    alt = y1 - y0
    if not 2.3 < alt < 5.2 or L < 1.6: return
    ch = (round(float(a[0] + b[0]), 1), round(float(a[1] + b[1]), 1), round(y0, 1), round(float(L), 1))
    if ch in PARES: return
    PARES.add(ch); r = np.random.default_rng(int(abs(ch[0] * 131 + ch[1] * 977 + ch[2] * 53 + L * 17)) + 5); cheio = lambda u, y, w=.09: all(u + w < v[0] or u - w > v[1] or y > v[3] + .06 or y < v[2] - .06 for v in vaos) and .12 < u < L - .12
    for lado, faixas in ((1, A), (-1, B)):
        if not faixas: continue
        top = faixas[-1][1]
        if not top.startswith(("desc_", "trinca_", "massa_", "lasca_", "mofo_", "papel", "parede", "creme", "ocre", "tijolo")): continue
        k = lado * (esp / 2 + .014); P = lambda u, y, d=0.: pt(u, y, k + lado * d); rad = math.degrees(math.atan2(-(b - a)[1], (b - a)[0])) + (0 if lado > 0 else 180); g = "fixo_v"; mt = ("branco", "lata_cinza", "creme")[int(r.integers(3))]; ya = y1 - .13 - .05 * r.random()
        if top != "tijolo" and FASE != "galeria": por("creme" if not top.startswith("papel") else "madeira_escura", caixa(float(L), .055, .03, .006), pt(L / 2, y1 - .03, lado * (esp / 2 + .015)), (0, rad, 0), divide=.8)
        livre = _LIVRE[0]; sobe_ = lambda u, y: all(livre(P(u, q), .06) for q in np.arange(y - .06, ya + .05, .09))
        portas = [v for v in vaos if v[2] < y0 + .15 and 1.8 < v[3] - v[2] < 3.0]; pontos = []
        for v in portas[:2]:
            for u in ((v[1] + .24, v[0] - .24) if r.random() < .5 else (v[0] - .24, v[1] + .24)):
                if cheio(u, y0 + 1.2) and cheio(u, ya) and sobe_(u, y0 + 1.18): pontos.append((u, y0 + 1.18, 1)); break
        for _ in range(int(L // 4.5) + (not portas)):
            u = float(r.uniform(.5, max(.6, L - .5)))
            for d_ in (0, .3, -.3, .6, -.6, 1., -1.):
                if .15 < u + d_ < L - .15 and cheio(u + d_, y0 + .4) and cheio(u + d_, y0 + 1.6) and cheio(u + d_, ya) and all(abs(u + d_ - q[0]) > .8 for q in pontos) and sobe_(u + d_, y0 + .36): pontos.append((u + d_, y0 + .36, 0)); break
        if not pontos or r.random() > .85: continue
        for u, y, chave in pontos:
            por(mt, cano([P(u, y + .05 + (ya - y - .05) * i / 6) for i in range(7)], .0115, 6), grupo=g); por("branco", caixa(.078, .118, .034, .007, 2), P(u, y, .004), (0, rad, r.normal(0, 1.2)), grupo=g)
            if chave: por("creme", caixa(.02, .038, .012, .004), P(u, y, .024), (14, rad, 0), grupo=g)
            else: [por("preto", caixa(.007, .016, .004, 0), P(u + d, y, .0215), (0, rad, 0), grupo=g) for d in (-.011, .011)]
            for t in (.3, .75): por("aco", caixa(.05, .016, .026, .002), P(u, y + (ya - y) * t, .0), (0, rad, 0), grupo=g)
            por(mt, caixa(.1, .1, .045, .008), P(u, ya, .004), (0, rad, 0), grupo=g)
        U = sorted(q[0] for q in pontos); fim = U[-1] if r.random() < .4 and len(U) > 1 else (0.02 if r.random() < .5 else L - .02); u0, u1 = min(U[0], fim), max(U[-1], fim)
        if u1 - u0 > .4 and all(v[3] < ya - .05 or v[0] > u1 or v[1] < u0 for v in vaos) and all(livre(P(q, ya), .035) for q in np.arange(u0 + .08, u1 - .06, .1)): n = max(2, int((u1 - u0) / .6)); por(mt, cano([P(u0 + (u1 - u0) * i / n, ya) for i in range(n + 1)], .0115, 6), grupo=g); [por("aco", caixa(.016, .05, .026, .002), P(u0 + .3 + i * 1.3, ya), (0, rad, 0), grupo=g) for i in range(int((u1 - u0 - .3) / 1.3) + 1)]
def muro(a, b, y0, y1, esp, vaos=(), A=(), B=(), topo=None, colide=True, reveste="creme"):
    """parede com vaos. a, b = (x, z). A = faixas [(ate que altura, material)] da face a direita de quem anda de a pra b; B = a outra.
    vaos = [(inicio, fim, embaixo, em cima)], medido a partir de a"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([-d[1], d[0]]); vaos = sorted(vaos)
    colunas = {}
    for v in vaos: colunas.setdefault((v[0], v[1]), []).append(v[2:4])   # porta embaixo e janela em cima dividem a mesma coluna
    us = [0.] + [q for v in sorted(colunas) for q in v] + [L]; ret = []
    for i in range(0, len(us), 2):
        if us[i + 1] - us[i] > 1e-3: ret.append((us[i], us[i + 1], y0, y1))
    for (u0, u1), hs in colunas.items():
        y = y0
        for h0, h1 in hs + [(y1, y1)]:
            if h0 > y + 1e-3: ret.append((u0, u1, y, h0))
            y = h1
    pt = lambda u, y, k: (a[0] + d[0] * u + n[0] * k, y, a[1] + d[1] * u + n[1] * k)
    def face(mat, q, uv): por(mat, (np.array(q), [[0, 1, 2, 3]], [uv]), divide=PASSO)
    for lado, faixas in ((1, A), (-1, B)):
        if not faixas: continue
        for u0, u1, q0, q1 in ret:
            base = y0
            for alto, mat in faixas:
                alto = y1 if alto is None else alto; w0, w1 = max(q0, base), min(q1, alto); base = alto
                if w1 - w0 < 1e-3: continue
                q = [pt(u0, w0, lado * esp / 2), pt(u1, w0, lado * esp / 2), pt(u1, w1, lado * esp / 2), pt(u0, w1, lado * esp / 2)]; uv = [(u0, -w0), (u1, -w0), (u1, -w1), (u0, -w1)]
                face(mat, q if lado > 0 else q[::-1], uv if lado > 0 else uv[::-1])
    e = esp / 2
    for u0, u1, h0, h1 in vaos:   # miolo dos vaos
        face(reveste, [pt(u0, h0, e), pt(u0, h0, -e), pt(u0, h1, -e), pt(u0, h1, e)], [(0, -h0), (esp, -h0), (esp, -h1), (0, -h1)]); face(reveste, [pt(u1, h0, e), pt(u1, h0, -e), pt(u1, h1, -e), pt(u1, h1, e)][::-1], [(0, -h0), (esp, -h0), (esp, -h1), (0, -h1)][::-1])
        if h1 < y1 - 1e-3: face(reveste, [pt(u0, h1, e), pt(u0, h1, -e), pt(u1, h1, -e), pt(u1, h1, e)], [(u0, 0), (u0, esp), (u1, esp), (u1, 0)])
        if h0 > y0 + 1e-3: face(reveste, [pt(u0, h0, e), pt(u0, h0, -e), pt(u1, h0, -e), pt(u1, h0, e)][::-1], [(u0, 0), (u0, esp), (u1, esp), (u1, 0)][::-1])
    FILA.append((a, b, L, y0, y1, esp, vaos, A, B, pt)); [PASSAGENS.append((pt((v[0] + v[1]) / 2, v[2], 0), n, d, v[1] - v[0], esp)) for v in vaos if v[3] - v[2] > 1.95 and .75 < v[1] - v[0] < 3.6]
    # janela e fresta: gente e bala passam (ou o vidro decide), mas a camera nao pode sair por ali
    for v in vaos:
        if (v[2] > y0 + .3 or v[1] - v[0] < .75) and v[1] - v[0] > .15 and v[3] - v[2] > .15: c_ = pt((v[0] + v[1]) / 2, (v[2] + v[3]) / 2, 0); JANELAS.append([round(float(q), 3) for q in (*c_, abs(d[0]) * (v[1] - v[0]) + abs(n[0]) * .1, v[3] - v[2], abs(d[1]) * (v[1] - v[0]) + abs(n[1]) * .1)])
    if topo: face(topo, [pt(0, y1, e), pt(0, y1, -e), pt(L, y1, -e), pt(L, y1, e)][::-1], [(0, 0), (0, esp), (L, esp), (L, 0)][::-1])
    if colide:
        for u0, u1, q0, q1 in ret:
            c = pt((u0 + u1) / 2, (q0 + q1) / 2, 0); w = u1 - u0; sol(c, (abs(d[0]) * w + abs(n[0]) * esp, q1 - q0, abs(d[1]) * w + abs(n[1]) * esp))
def porta_fixa(x, z, y, ry, num=None, mat="tinta_porta", w=1.0, luz_=False, h_=2.1, marco="madeira_escura", ferro=False):
    """porta fechada por cima da parede: marco, almofadas, macaneta com espelho e dobradica. ry = pra onde ela olha (0 = +z)"""
    q = lambda a, b, c: tuple(np.array((x, y, z)) + rot(0, ry, 0) @ np.array((a, b, c))); g = (0, ry, 0)
    for a, b, ww, hh in ((-w / 2 - .05, h_ / 2 + .02, .11, h_ + .1), (w / 2 + .05, h_ / 2 + .02, .11, h_ + .1), (0, h_ + .06, w + .21, .12)): por(marco, caixa(ww, hh, .1, .012, 2), q(a, b, .02), g)
    por(mat, caixa(w, h_, .05, .006), q(0, h_ / 2, .02), g, divide=.5)
    if ferro:   # porta de chapa: reforco, barra de empurrar e chapa de chute gasta
        for yy in (.3, h_ - .25): por(mat, caixa(w * .86, .05, .02, .004), q(0, yy, .052), g)
        por("aco_velho", caixa(w * .9, .26, .006, .002), q(0, .17, .048), g); por("aco", cano([q(-w * .36, 1.02, .05), q(-w * .36, 1.02, .11), q(w * .36, 1.02, .11), q(w * .36, 1.02, .05)], .014, 8)); [por("lata_v", caixa(.07, .14, .05, .008), q(l * w * .36, 1.02, .065), g) for l in (-1, 1)]
    else:
        for yy, hh in ((h_ * .262, h_ * .357), (h_ * .714, h_ * .452)): por(mat, placa(arred(-w * .36, -hh / 2, w * .36, hh / 2, .02, 2), .02, [arred(-w * .29, -hh / 2 + .06, w * .29, hh / 2 - .06, .02, 2)], ch=.005), q(0, yy, .05), g)
        por("latao", esfera(.028, 12, 8), q(w * .4, 1.0, .092)); por("latao", caixa(.045, .19, .008, .003), q(w * .4, .97, .049), g); por("preto", caixa(.008, .022, .003, 0), q(w * .4, .915, .0545), g)
    for yy in (.25, h_ / 2, h_ - .22): por("latao" if not ferro else "aco", cano([q(-w / 2 - .002, yy - .045, .05), q(-w / 2 - .002, yy + .045, .05)], .009, 8))
    if num: por("latao", placa(arred(-.09, -.06, .09, .06, .03, 4), .012, ch=.003), q(0, 1.82, .066), g); por("preto", texto(num, "bebas", .1, .004, 0, 2), q(0, 1.815, .074), g)
    if luz_: por("luz_quente", caixa(w - .04, .012, .02, 0), q(0, .012, .05), g)
def friso(mat, a, b, perfil, vaos=(), lado=1, esp=0., r=0):
    """roda-pe, barrado ou sanca numa parede reta, parando nos vaos. perfil = [(pra fora, altura)]"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; ys = [p[1] for p in perfil]; u = 0.; trechos = []
    for v in sorted(vaos):
        if v[2] < max(ys) and v[3] > min(ys): trechos.append((u, v[0])); u = v[1]
    trechos.append((u, L))
    for u0, u1 in trechos:
        if u1 - u0 < .02: continue
        p, q = a + d * u0, a + d * u1
        if lado < 0: p, q = q, p
        por(mat, varre(denso([tuple(p), tuple(q)], PASSO), [(x + esp / 2, y) for x, y in perfil]))
def denso(P, passo):
    out = [P[0]]
    for a, b in zip(P, P[1:]):
        n = max(1, round(math.dist(a, b) / passo)); out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return out
ALT = 3.5
PARTES = {"objetos": ["obj_pecas", "obj_armas", "obj_armas_2"], "bar": ["bar_predio", "bar_dentro", "bar_rua", "bar_pecas", "bar_quarteirao", "cidade", "bar_luz", "bar_folga"], "estacao": ["comum_rua", "est_predio", "est_dentro", "est_trem", "est_pecas", "cidade", "est_luz", "est_folga"], "frigorifico": ["comum_rua", "fri_predio", "fri_dentro", "fri_frio", "fri_patio", "fri_pecas", "cidade", "fri_luz"]}
PARTES["armas"] = ["obj_pecas", "obj_armas", "obj_armas_2", "obj_armas_3"]
PARTES["hotel"] = ["comum_rua", "hot_predio", "hot_terreo", "hot_andares", "hot_porao", "hot_rua", "hot_pecas", "cidade", "hot_luz"]
PARTES["praca"] = ["comum_rua", "pra_praca", "fachada", "pra_predios", "pra_pecas", "cidade", "pra_luz", "pra_folga"]
PARTES["galeria"] = ["comum_rua", "gal_tunel", "gal_luz"]
PARTES["secretaria"] = ["comum_rua", "sec_predio", "sec_sub", "sec_luz"]
CHAO, SOLTOS, OLHOS = [], None, []
# x0, x1, z0, z1 do piso que o jogo desenha (reflexo), pra ele tambem receber luz assada
AREA_CHAO = {"bar": (-49.4, 18, -20.2, 18.8), "estacao": (-16, 34.4, -18.42, 17.2), "hotel": (-33.5, 36.5, -20.8, 14.9), "frigorifico": (-30.2, 30.2, -50.2, 36.3), "praca": (-48, 60, -44, 86), "secretaria": (-20, 20, 5.8, 40)}.get(FASE, (0, 1, 0, 1))
if FASE in ("secretaria", "frigorifico", "hotel", "estacao", "praca", "galeria"):
    _por_t = por
    def por(mat, M, pos=(0, 0, 0), r=(0, 0, 0), *a, **k):
        if mat == "teto" or mat.startswith("desc_"): c_ = np.asarray(M[0], float); c_ = (c_.min(0) + c_.max(0)) / 2; c_ = rot(*r) @ c_ + np.asarray(pos, float); mat = _troca(mat, *c_)
        return _por_t(mat, M, pos, r, *a, **k)
AREA_FASE = ("bar", "estacao", "hotel", "frigorifico", "praca", "secretaria")
for q_ in PARTES[FASE]:
    if q_ == "hot_luz": _instala_tudo()   # no hotel a ultima parte ja separa as pecas por andar
    exec(open(f"{AQUI}/{q_}.py").read())
_instala_tudo()
def _terreno(raio=132., px=2):
    """chao de lote em volta de tudo: quem pula e olha por cima do muro ve terra, nao o nada. Nao entra onde ja tem piso nem em cima de porao"""
    import cv2
    n = int(2 * raio * px); piso = np.zeros((n, n), np.uint8); fundo = np.zeros((n, n), np.uint8); t = lambda P: np.round((P[:, [0, 2]] + raio) * px * 16).astype(np.int32)
    x0, x1, z0, z1 = AREA_CHAO
    if x1 - x0 > 2: cv2.rectangle(piso, (int((x0 + raio) * px), int((z0 + raio) * px)), (int((x1 + raio) * px), int((z1 + raio) * px)), 255, -1)
    for (g_, mt), (Vs, F, UV, _) in baldes.items():
        if not g_.startswith("fixo") or mt.startswith(("folha", "pixo", "luz_", "tela_")): continue
        V = np.vstack(Vs); lo, hi = V[:, 1], V[:, 1]
        for f in F:
            y = lo[f]; a, b = y.min(), y.max()
            if a < -.9: cv2.fillPoly(fundo, [t(V[f])], 255, shift=4)
            elif b < .45 and a > -.4 and b - a < .3: cv2.fillPoly(piso, [t(V[f])], 255, shift=4)
    Q, F = [], []
    def lote(x, z, l):
        i, j, k = int((x + raio) * px), int((z + raio) * px), int(l * px); c = np.s_[max(0, j):j + k, max(0, i):i + k]
        if fundo[c].any() or piso[c].all(): return
        m_ = len(Q); Q.extend([(x, -.06, z), (x, -.06, z + l), (x + l, -.06, z + l), (x + l, -.06, z)]); F.append([m_, m_ + 1, m_ + 2, m_ + 3])
    for i in range(44):
        for j in range(44): lote(-66 + 3 * i, -66 + 3 * j, 3.)
    for i in range(16):
        for j in range(16):
            if not (4 <= i < 12 and 4 <= j < 12): lote(-132 + 16.5 * i, -132 + 16.5 * j, 16.5)
    if F: por("chao_lote", (np.array(Q), F, None), grupo="fixo_v" if FASE != "hotel" else "fixo_v_R_0_0")
    print("terreno", len(F), "quadras", flush=True)
if FASE in AREA_FASE: _terreno()
if "confere" in sys.argv: _portas_livres(); json.dump([[*map(float, p), *map(float, n), *map(float, d), float(w), float(e)] for p, n, d, w, e in PASSAGENS], open(f"{SAI}/{FASE}_vaos.json", "w"))
if "conta" in sys.argv:
    q = sorted(((sum(len(f) for f in b[1]), k) for k, b in baldes.items()), reverse=True); print("cantos", sum(a for a, _ in q)); [print(a, *k) for a, k in q[:16]]; import collections; print(sorted(CONTA.items(), key=lambda a: -a[1])[:40]); sys.exit()
if FASE == "armas": exec(open(AQUI + "/forja.py").read()); sys.exit()
if "olha" in sys.argv: exec(open(AQUI + "/ver_fase.py").read()); sys.exit()
if "mede" in sys.argv: exec(open(AQUI + "/medir_fase.py").read()); sys.exit()
exec(open(AQUI + ("/conferir_avesso.py" if "confere" in sys.argv else "/conferir_frestas.py" if "frestas" in sys.argv else "/assar.py")).read())
