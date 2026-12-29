"""Imprime a rota de camera pra fotografar marcas de parede. Uso: python mira_marca.py <fase> <grupos separados por virgula> <quantas> [distancia]"""
import json, sys, random, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "cenario"); f, g, n = sys.argv[1], sys.argv[2].split(","), int(sys.argv[3]); d = float(sys.argv[4]) if len(sys.argv) > 4 else 3.4; T = json.load(open(f"{A}/marcas/marcas.json")); L = [m for m in json.load(open(f"{A}/{f}_marcas.json")) if T[m[0]]["g"] in g]; random.seed(3); random.shuffle(L)
print(";".join(f"{f[:3]}{i}:{m[1] + m[4] * d + m[6] * .9:.2f},{max(m[2], 1.5):.2f},{m[3] + m[6] * d - m[4] * .9:.2f}:{m[1]:.2f},{m[2]:.2f},{m[3]:.2f}:62" for i, m in enumerate(L[:n])))
