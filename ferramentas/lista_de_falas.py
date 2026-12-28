"""Junta tudo que se fala no jogo numa lista pra gravar (docs/FALAS.txt) e no mapa que o jogo usa (assets/textos/falas.json: frase -> numero).
Quem ja tem numero nao muda. Uso: python3 ferramentas/lista_de_falas.py"""
import re, json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); M = R + "/assets/textos/falas.json"; velho = json.load(open(M)) if os.path.exists(M) else {}
FASES = [("boteco", "Fase 1. Bar do Tonho", "GUTO"), ("estacao", "Fase 2. Estação", "GUTO"), ("hotel", "Fase 3. Hotel Beira-Mar", "GUTO"), ("frigorifico", "Fase 4. Frigorífico", "GUTO"), ("praca", "Fase 5. Praça Cívica", "CELINE"), ("secretaria", "Fase 6. Secretaria do Frio", "GUTO"), ("galeria", "Fase 7. Galeria do Botafogo", "GUTO")]
S = r'"((?:[^"\\]|\\.)*)"'; mapa = {}; lista = {}
def entra(quem, onde, base, frase, chave):
    if chave in mapa: return
    n = velho.get(chave)
    if n is None:
        usados = set(velho.values()) | set(mapa.values()); n = base + 1
        while n in usados: n += 1
    mapa[chave] = n; lista.setdefault(quem, {}).setdefault(onde, []).append((n, frase))
for i, (arq, nome, dono) in enumerate(FASES):
    t = open(f"{R}/scripts/{arq}.gd").read(); achados = []
    for pad in (rf'\[\s*{S}\s*,\s*[\d.]+', rf'narrar\(\s*{S}', rf'"fala":\s*{S}', rf'p\.call\(\w+,\s*{S}'):
        achados += [(m.start(), m[1]) for m in re.finditer(pad, t)]
    for _, f in sorted(achados):
        f = f.replace('\\n', '\n').replace('\\"', '"')
        if " " not in f and not f.endswith((".", "?", "!")) or f.startswith("res:") or len(f) < 4: continue
        m = re.match(r"([A-ZÁÉÍÓÚÂÊÔÃÕÇ0-9 ]{3,24}): (.*)", f, re.S); quem, frase = (m[1], m[2]) if m else (dono, f); entra(quem, nome, (i + 1) * 1000, frase.replace("\n", " "), f)
q = json.load(open(R + "/assets/textos/quadrinhos.json"))
for pg, qs in q.items():
    for qd in qs:
        for f in qd["t"]:
            m = re.match(r"([A-ZÁÉÍÓÚÂÊÔÃÕÇ ]{3,20}): (.*)", f, re.S); entra(m[1] if m else "CELINE" if qd["azul"] else "GUTO", "Quadrinho " + pg, 9000, (m[2] if m else f).strip('"“”'), f)
c = open(R + "/scripts/capanga.gd").read(); c = c[c.index("const GRITOS"):]; c = c[:c.index("}")]
for k, l in re.findall(r'"(\w+)": \[(.*?)\]', c, re.S):
    for f in re.findall(S, l): entra("CAPANGAS (todo amigo grava todas)", {"viu": "Viram o Guto", "ferido": "Levaram tiro", "morreu": "Caiu um deles", "carrega": "Recarregando", "perdeu": "Perderam de vista", "beirada": "Dando a volta", "so_eu": "Sobrou um só"}.get(k, k), 8000, f, f)
json.dump(mapa, open(M, "w"), ensure_ascii=False, indent=0)
L = ["CHUMBO GROSSO: FALAS PRA GRAVAR", "Versão 2: as sete fases e os quadrinhos", "", "COMO GRAVAR", "1. Um áudio só por personagem. Pode ser no Audacity ou no celular, bem perto da boca, num quarto com cama e cortina (não faz eco).", "2. Fala o número, espera um segundo, fala a frase, espera dois segundos, vai pra próxima.", "3. Errou, repete o número e fala de novo. Vale a última.", "4. Salva em WAV ou FLAC se der. Áudio de WhatsApp serve, mas perde qualidade.", "5. Joga nesta pasta mesmo (vozes) com o nome do personagem: guto.wav, celine.wav, capanga1.wav, capanga2.wav.", "Não precisa gravar tudo de uma vez. O que tiver voz fala, o que não tiver continua só com a legenda.", "", "O JEITO", "Dublagem de filme de madrugada. Sério demais, com pausa onde não precisa. Ninguém ri da própria piada.", "Pode trocar palavra e botar gíria de vocês. Só mantém a ideia da frase.", ""]
ordem = sorted(lista, key=lambda p: ({"GUTO": 0, "CELINE": 1, "CIDO": 2}.get(p, 3), -sum(map(len, lista[p].values()))))
for p in ordem:
    n = sum(map(len, lista[p].values())); L += ["", "=" * 53, f"{p}  ({n} {'fala' if n == 1 else 'falas'})", "=" * 53]
    for onde, fs in lista[p].items(): L += ["", onde] + [f"{a}  {b}" for a, b in fs]
open(R + "/docs/FALAS.txt", "w").write("\n".join(L) + "\n"); print(len(mapa), "falas;", {p: sum(map(len, lista[p].values())) for p in ordem})
