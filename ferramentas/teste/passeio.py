"""python passeio.py <fase> <quantos> [semente]: pontos espalhados pela fase, cada um olhando pro lado mais aberto, no formato do `rodar.py foto`"""
import sys, json, math, pathlib, numpy as np
P = np.array(json.loads((pathlib.Path(__file__).parents[1] / "pontos" / f"pontos_{sys.argv[1]}.json").read_text())); K = int(sys.argv[2]); r = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 0)
E = P * np.array([1, 3, 1]); I = [int(r.integers(len(P)))]; d = np.linalg.norm(E - E[I[0]], axis=1)
while len(I) < K: I.append(int(d.argmax())); d = np.minimum(d, np.linalg.norm(E - E[I[-1]], axis=1))
sai = []
for n, i in enumerate(I):
    v = P - P[i]; m = (abs(v[:, 1]) < 1) & (np.hypot(v[:, 0], v[:, 2]) > 1.5) & (np.hypot(v[:, 0], v[:, 2]) < 14); a = np.degrees(np.arctan2(-v[m, 0], -v[m, 2])); g = np.arange(0, 360, 15); c = [(abs((a - q + 180) % 360 - 180) < 22).sum() for q in g]; q = int(g[int(np.argmax(c))]) + 25 * (1 if n % 2 else -1)
    x, y, z = P[i]; sai.append(f"p{n:02d}:{x:.1f},{z:.1f},{y + .05:.2f}:{q}:{-2 if n % 3 else 4}")
print(";".join(sai))
