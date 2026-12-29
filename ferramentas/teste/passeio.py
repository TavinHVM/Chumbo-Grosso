"""python passeio.py <fase> <quantos> [deslocamento 0 a 1]: camera andando pela rota da fase, olhando pra frente (e de vez em quando pro lado), no formato do `rodar.py camera`"""
import sys, math, pathlib, re
T = (pathlib.Path(__file__).parent / "rodar.py").read_text(encoding="utf-8"); esc = {}
exec(T[T.index("\nROTA_FRI"):T.index("\nDESTINOS")], esc)
R = []; y = 0
for p in esc["PERCURSOS"].get(sys.argv[1], esc["ROTA_FRI"]).split(";"):
    q = [v for v in p.split(",") if re.fullmatch(r"-?[\d.]+", v)]
    if len(q) > 1: y = float(q[2]) if len(q) > 2 else 0; R.append((float(q[0]), y, float(q[1])))
K = int(sys.argv[2]); DZ = float(sys.argv[3]) if len(sys.argv) > 3 else .3; L = [0]
for a, b in zip(R, R[1:]): L.append(L[-1] + math.dist(a, b))
def em(s):
    for i in range(len(R) - 1):
        if L[i + 1] >= s and L[i + 1] > L[i]: k = (s - L[i]) / (L[i + 1] - L[i]); return [a + (b - a) * k for a, b in zip(R[i], R[i + 1])]
    return list(R[-1])
sai = []
for n in range(K):
    s = L[-1] * (n + DZ) / K; a, b = em(s), em(min(L[-1], s + 4)); g = math.atan2(b[0] - a[0], b[2] - a[2]) + ((0, .7, 0, -.7) if DZ == .3 else (1.5, 3.1, -1.5, 2.4))[n % 4]
    sai.append(f"p{n:02d}:{a[0]:.2f},{a[1] + 1.65:.2f},{a[2]:.2f}:{a[0] + 5 * math.sin(g):.2f},{a[1] + 1.55 + (b[1] - a[1]):.2f},{a[2] + 5 * math.cos(g):.2f}:70")
print(";".join(sai))
