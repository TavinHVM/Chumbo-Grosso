"""Regua que abre espaco no meio de uma fase pronta, sem remodelar nada.

A planta continua escrita nas medidas de sempre. No fim, antes de assar, a regua corta o predio em algumas linhas e afasta os dois lados:
parede, piso, forro e friso que cruzam a linha esticam (com a textura no tamanho certo); movel, porta e janela andam inteiros.
Colisao, luz, vao e janela vao junto. O que e posto depois dela (hot_folga.py) ja esta na medida do jogo.

LINHAS[fase](x, y, z) recebe o meio da peca na medida ANTIGA e devolve (cortes em x, cortes em z).
Corte (onde, quanto): quanto > 0 empurra quem esta depois; quanto < 0 puxa quem esta antes. A linha pode mudar de lugar em cada
comodo (pra nao passar no meio de uma cama), desde que a soma dos cortes seja a mesma dos dois lados de cada parede.

python3.13 ferramentas/regua.py hotel "3.0,0,7.0" "0,11.5,-8.9"     diz onde foi parar um ponto da planta (x,y,z) no jogo"""
import sys
import numpy as np

# Hotel: corredor dos andares 2,2 -> 3,4 m (z), tudo que fica atras dele recua 1,2; tres faixas de 1 m pra leste (x):
# quartos 23, 22 e 21, salao do cafe, passagem de servico, copa, rouparia, e as duas beiras da piscina
def _hotel(x, y, z):
    nv = "S" if y < -.3 else "T" if y < 4.32 else "1" if y < 7.85 else "2" if y < 11.35 else "3"
    # ---- x
    if x > 36: X = [(36., 3.)]
    elif z > 15.3 or z < -24.3: X = [] if z > 0 else [(16.2, 3.)]                                   # linha do trem e o fundo da quadra
    elif z > .8 or (z > .35 and nv in "ST") or (nv == "1" and z > .6 and y < 6.4): X = [(7.25, 3.)]        # rua: a marquise e o letreiro ficam centrados na porta
    elif nv == "S": X = [(.75 if -13.1 < z < -11.7 else 1., 1.), (13.3, 2.)]
    elif z > -.17: X = [(2.95, 1.), (7.3, 1.), (11.7, 1.)] if nv == "T" else [(2.75, 1.), (8.05, 1.), (13.4, 1.)]       # fachada, entre uma janela e outra
    elif nv == "T": X = [(2.6 if z > -7.5 else 5.25 if z > -10.5 else 5.75, 1.), (8.1 if z > -12.9 else 7.3 if z > -13.3 else 8.3, 1.), (11.7 if z > -.6 else 12.95 if z > -10.5 else 12.2 if z > -12.9 else 11.3 if z > -13.3 else 13.3, 1.)]
    elif nv == "1": X = [(2.75, 1.), (7.6, 1.), (12., 1.)] if z > -9.8 else [(5.25, 1.), (7., 1.), (12., 1.)]
    elif nv == "2": X = [(5.25 if z > -10.6 else 6.1, 1.), (8.5, 1.), (12.02, 1.)] if z < -9.9 else [(2.75, 1.), (8.05, 1.), (13.4, 1.)] if z > -.5 else [(3.35, 1.), (7.8 if z > -2.6 else 7.2 if z > -7.3 else 7.7, 1.), (12.75, 1.)]
    else: X = [(5.25, 1.), (8.9, 1.), (12.02, 1.)] if z < -9.9 else [(2.75, 1.), (8.05 if z > -.5 else 8.65 if z > -7.3 else 8.9, 1.), (13.08, 1.)]
    # ---- z
    if abs(x) > 16.25 or z > .3: Z = []
    elif x < -8.15 and nv == "S" and z >= -11.5 or x < -9.6 and nv == "T": Z = []                 # a rampa da garagem fica como esta
    elif nv == "S": Z = [(-16.5 if x < -8.05 and z < -11.5 else -8.1 if x < -.9 else -5.72, -1.2)]
    elif nv == "T": Z = [(-7.35 if x < 7.05 else -6.6 if x > 14.6 else -7.8, -1.2)]
    else: Z = [(-8.95, -.6), (-8.85, -.6)]
    return X, Z
# Bar: a rua ganha 3 m do outro lado (os carros descolam do muro e nasce uma calcada la), e o sobrado do Tonho 1,4 m pro lado do beco.
# Beco, alfaiataria, ponto e tudo mais a oeste vao junto
def _bar(x, y, z):
    X = [(-11.1 if z > 1.5 else -12.3 if z > -5.7 else -11.5 if z > -10.155 else -12.6, -1.4)]
    Z = [(10., 3.)] if x < -44 else [(12., 1.2), (15.55 if 7.5 < x < 12.9 else 14.98, 1.8)]
    return X, Z
# Estacao: a plataforma ganha 1,4 m (o trem recua) e, com o armazem, 3,2 m pra leste em duas faixas, entre uma pilha de caixote e outra
def _estacao(x, y, z):
    X = [(31.5, 3.2)] if x > 31.5 else [(17., 3.2)] if z < -16.85 else [(19.4, 1.6), (26.1, 1.6)] if z < -10.8 else [(20.5, 1.6), (26.65, 1.6)] if x > 13.72 and z < 3.6 else []
    return X, [(-12.75, -1.4)]
# Praca: so o corredor dos andares do Alencastro, de 2,5 pra 3,5 m; a caixa da escada e a parede do fundo recuam junto
def _praca(x, y, z):
    if x > 59.5: return [(59.5, 1.)], []
    if x < 44.9 or not -9.5 < z < 15.7: return [], []
    return [(53.8, .5), (53.9, .5)] if 3.25 < y < 10. and z < 8.9 else [(52.8, 1.)], []
LINHAS = {"hotel": _hotel, "bar": _bar, "estacao": _estacao, "praca": _praca}

def anda(v, cortes):
    """uma coordenada (ou vetor delas) depois dos cortes"""
    v = np.asarray(v, float); out = v.copy()
    for onde, d in cortes: out = out + np.where(v > onde, d, 0.) if d > 0 else out + np.where(v < onde, d, 0.)
    return out
def leva(fase, p, zona=None):
    """ponto da planta -> ponto do jogo"""
    if fase not in LINHAS: return tuple(float(q) for q in p)
    X, Z = LINHAS[fase](*(zona or p)); return (float(anda(p[0], X)), float(p[1]), float(anda(p[2], Z)))
def estica(fase, p, t, duro=False, mole=False):
    """caixa (meio, tamanho) -> caixa no jogo. Parede e piso esticam; o resto so anda"""
    X, Z = LINHAS[fase](*p); q = list(p); s = list(t)
    for i, C in ((0, X), (2, Z)):
        a, b = p[i] - t[i] / 2, p[i] + t[i] / 2; a2, b2 = float(anda(a, C)), float(anda(b, C))
        if not duro and (mole or t[i] >= 3.) and abs((b2 - a2) - (b - a)) > 1e-6: q[i], s[i] = (a2 + b2) / 2, b2 - a2
        else: q[i] = float(anda(p[i], C))
    return q, s

if __name__ == "__main__":
    for a in sys.argv[2:]: p = tuple(float(q) for q in a.split(",")); print(a, "->", ", ".join(f"{q:.2f}" for q in leva(sys.argv[1], p)))
