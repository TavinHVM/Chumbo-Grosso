"""Imprime fotos prontas (pro rodar.py camera) dos grupos de objetos de uma fase. Uso: python ver_objetos.py <fase> [quantas] [pula]"""
import json, math, sys, pathlib
f = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 6; pula = int(sys.argv[3]) if len(sys.argv) > 3 else 0
L = json.load(open(pathlib.Path(__file__).parents[2] / f"assets/cenario/{f}_objetos.json")); G = []
for o in L:
    if G and math.dist(G[-1][0][1:4], o[1:4]) < 1.7: G[-1].append(o)
    else: G.append([o])
G = [g for g in G if len(g) > 1][pula::max(1, len(G) // n)][:n]; out = []
for i, g in enumerate(G):
    a = math.radians(g[0][5]); c = [sum(o[k] for o in g) / len(g) for k in (1, 2, 3)]; out.append(f"v_{f}{i}:{c[0] + math.sin(a) * 2.7:.2f},{c[1] + 1.45:.2f},{c[2] + math.cos(a) * 2.7:.2f}:{c[0]:.2f},{c[1] + .3:.2f},{c[2]:.2f}:62")
print(";".join(out))
