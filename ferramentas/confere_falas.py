"""Confere se toda fala dos roteiros esta em falas.json e em docs/FALAS.txt, e se nada sobrou la que o jogo nao usa.
Nao usa os padroes do lista_de_falas.py de proposito: anda pelos parenteses de cada chamada e pega todo texto que esta dentro. Uso: python3 ferramentas/confere_falas.py"""
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); FASES = "boteco estacao hotel frigorifico praca secretaria galeria fase".split()
LARGURA = 70; PAPEL = 90          # letras por linha da legenda; letras por tira de quadrinho
NAO_GRAVA = {"5 pega o rifle. C olha pela luneta."}
def fecha(t, i):
    """i aponta logo depois do ( ou [. Devolve os textos de dentro, menos o que e objetivo na tela"""
    nivel, textos = 1, []
    while nivel:
        c = t[i]
        if c == '"':
            j = i + 1
            while t[j] != '"': j += 2 if t[j] == "\\" else 1
            if not t[:i].endswith("_tarefa("): textos.append(t[i + 1:j].replace("\\n", "\n").replace('\\"', '"'))
            i = j
        elif c == "#": i = t.index("\n", i)
        elif c in "([{": nivel += 1
        elif c in ")]}": nivel -= 1
        i += 1
    return textos
def parece_fala(f): return len(f) >= 4 and not f.startswith("res:") and (" " in f and f[0].isupper() or f[-1] in ".?!" and f[0].isupper())
usa = {}
for arq in FASES:
    t = open(f"{R}/scripts/{arq}.gd").read()
    t = re.sub(r"(?m)^\s*##.*$", "", t)
    for m in re.finditer(r"(?<!func )\b(?:tela\.narrar|tela\.fala|conversa|papo)\(|\"fala\": (?=\")|p\.call\(|(?:const FALAS|const PESO_MORTO|var falas) := \[", t):
        if m[0].startswith('"fala"'): textos = [re.match(r'"((?:[^"\\]|\\.)*)"', t[m.end():])[1].replace("\\n", "\n").replace('\\"', '"')]
        else: textos = fecha(t, m.end())
        for f in textos:
            if parece_fala(f) and f not in NAO_GRAVA and f != "O volante ficou na ": usa.setdefault(f, arq)
t = open(R + "/scripts/capanga.gd").read(); i = t.index("const GRITOS := {") + 17
for f in fecha(t, i):
    if parece_fala(f): usa.setdefault(f, "capanga")
erro = 0
def reclama(*x):
    global erro; erro += 1; print(*x)
quadros = [x for p in json.load(open(R + "/assets/textos/quadrinhos.json")).values() for q in p for x in q["t"]]
for f in list(usa):
    for l in f.split("\n"):
        if len(l) > LARGURA: reclama(f"linha com {len(l)} letras, nao cabe na legenda:", repr(l))
    if f.count("\n") > 1: reclama("mais de duas linhas:", repr(f))
for f in quadros:
    usa.setdefault(f, "quadrinho")
    if len(f) > PAPEL: reclama(f"tira de quadrinho com {len(f)} letras:", repr(f))
mapa = json.load(open(R + "/assets/textos/falas.json")); lista = {int(a): b for a, b in re.findall(r"(?m)^(\d{4})  (.*)$", open(R + "/docs/FALAS.txt").read())}
for f in usa:
    if f not in mapa: reclama("no jogo e fora do falas.json:", usa[f], repr(f))
for f, n in mapa.items():
    if f not in usa: reclama("no falas.json e fora do jogo:", n, repr(f))
    if n not in lista: reclama("sem linha no FALAS.txt:", n, repr(f))
    else:
        corpo = re.sub(r"(^|\n)[A-ZÁÉÍÓÚÂÊÔÃÕÇ0-9 ]{3,24}: ", lambda m: " / " if m[1] else "", f).replace("\n", " ")
        if lista[n] != corpo: reclama("texto diferente no FALAS.txt:", n, repr(lista[n]), repr(corpo))
if len(set(mapa.values())) != len(mapa): reclama("numero repetido no falas.json")
for n in set(lista) - set(mapa.values()): reclama("so no FALAS.txt:", n, lista[n])
for f in list(usa) + [open(R + "/docs/FALAS.txt").read()]:
    if "\u2014" in f or "\u2013" in f: reclama("travessao:", repr(f[:80]))
print(f"{len(usa)} falas no jogo, {len(mapa)} no falas.json, {len(lista)} no FALAS.txt, {erro} problema(s)"); sys.exit(bool(erro))
