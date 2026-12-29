"""Procura buraco nas fases: de toda camera que o jogador consegue ter, solta raios e ve se bate no avesso de uma parede ou no nada.
python ferramentas/teste/buracos.py hotel [pontos]   precisa de numpy e embreex. Escreve build/teste/buracos_<fase>.json"""
import sys, os, json, struct, subprocess, pathlib, collections
import numpy as np
RAIZ = pathlib.Path(__file__).resolve().parents[2]; SAIDA = RAIZ / "build" / "teste"; SAIDA.mkdir(parents=True, exist_ok=True)
_v = lambda x: ','.join(f'{float(k):.2f}' for k in x)
fase = sys.argv[1]; pontos = sys.argv[2] if len(sys.argv) > 2 else "400"
if "so" not in sys.argv:
    r = subprocess.run([os.environ.get("GODOT", "godot"), "--headless", "--fixed-fps", "60", "--path", str(RAIZ), "-s", str(RAIZ / "ferramentas/teste/buracos.gd")], env={**os.environ, "CENA": f"res://cenas/{fase}.tscn", "PONTOS": pontos, "SAIDA": SAIDA.as_posix(), "SEM_TELA_CHEIA": "1"}, capture_output=True, text=True, timeout=900)
    print("\n".join(dict.fromkeys(l for l in (r.stdout + r.stderr).splitlines() if "malhas" in l or "cameras" in l or "SCRIPT" in l)))
b = (SAIDA / "geo.bin").read_bytes(); nomes = json.loads((SAIDA / "geo.json").read_text()); o = 0; V = []; F = []; D = []; N = []; base = 0
while o < len(b):
    i, d, vira, nv, ni = struct.unpack_from("<5I", b, o); o += 20
    v = np.frombuffer(b, np.float32, nv * 3, o).reshape(-1, 3); o += nv * 12
    f = np.frombuffer(b, np.int32, ni, o).reshape(-1, 3).copy(); o += ni * 4
    if vira: f = f[:, ::-1]
    V.append(v); F.append(f + base); D.append(np.full(len(f), d)); N.append(np.full(len(f), i)); base += nv
V = np.concatenate(V); F = np.concatenate(F); D = np.concatenate(D); N = np.concatenate(N)
c = np.frombuffer((SAIDA / "cam.bin").read_bytes(), np.float32).reshape(-1, 16)
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
cena = rs.EmbreeScene(); TriangleMesh(cena, V[F].astype(np.float32))
P = V[F]; nor = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); nor /= np.linalg.norm(nor, axis=1, keepdims=True) + 1e-12; nor = -nor   # no Godot a frente gira no sentido do relogio
gx, gy = np.meshgrid(np.linspace(-.95, .95, 9), np.linspace(-.9, .9, 6)); gx = gx.ravel(); gy = gy.ravel()
t = np.tan(np.radians(c[:, 12]) / 2)[:, None]
dir = c[:, None, 3:6] * (gx * t * 16 / 9)[..., None] + c[:, None, 6:9] * (gy * t)[..., None] - c[:, None, 9:12]
dir = (dir / np.linalg.norm(dir, axis=2, keepdims=True)).reshape(-1, 3).astype(np.float32)
ori = np.repeat(c[:, None, 0:3], len(gx), 1).reshape(-1, 3).astype(np.float32)
hit = np.empty(len(ori), np.int64)
for k in range(0, len(ori), 400000): hit[k:k + 400000] = cena.run(ori[k:k + 400000] + dir[k:k + 400000] * 0.05, dir[k:k + 400000])
ok = hit >= 0; lado = np.einsum("ij,ij->i", nor[np.where(ok, hit, 0)], dir)
fachada = "fachada" in sys.argv       # mostra o avesso das paredes de dois lados tambem: e onde o predio pode parecer de papelao
simples = D[np.where(ok, hit, 0)] == 0
if fachada: simples = np.array([n.startswith("fixo~") and not n.startswith(("fixo~luz", "fixo~folha", "fixo~fig", "fixo~pixo")) for n in nomes])[N[np.where(ok, hit, 0)]]
avesso = ok & (lado > 0.02) & simples
nada = ~ok & (dir[:, 1] < -0.03)     # olhando pra baixo tem que bater em alguma coisa
print(f"{fase}: {len(c)} cameras, {len(F)} triangulos, avesso em {avesso.reshape(-1, len(gx)).any(1).mean()*100:.1f}% das cameras, nada em {nada.reshape(-1, len(gx)).any(1).mean()*100:.1f}%")
grupos = collections.defaultdict(list)
h = hit[avesso]; pt = P[h].mean(1)
idx = np.nonzero(avesso)[0] // len(gx)
for a, p, i in zip(N[h], pt, idx): grupos[(nomes[a].split("|")[0], tuple(np.round(p / 2).astype(int) * 2))].append(int(i))
lista = sorted(((len(v), k, v[len(v) // 2]) for k, v in grupos.items()), reverse=True)
for n, k, i in lista[:40]: print(f"  avesso {n:5d}  {k[0][:46]:46s} perto de {tuple(int(x) for x in k[1])}  camera {_v(c[i,0:3])} olha {_v(-c[i,9:12])} boneco {_v(c[i,13:16])}")
g2 = collections.Counter(); ex = {}
for i in np.nonzero(nada)[0]:
    j = i // len(gx); k = tuple(np.round(c[j, 0:3] / 3).astype(int) * 3); g2[k] += 1; ex.setdefault(k, (j, dir[i]))
for k, n in g2.most_common(25): j, d = ex[k]; print(f"  nada {n:5d} camera {_v(c[j,0:3])} raio {_v(d)} boneco {_v(c[j,13:16])}")
alvo = lambda o, d: ",".join(f"{float(a):.2f}" for a in o) + ":" + ",".join(f"{float(a):.2f}" for a in np.array(o) + np.array(d) * 3)
print("FOTOS_NADA", ";".join(f"n{q}:{alvo(c[ex[k][0],0:3], ex[k][1])}:62" for q, (k, n) in enumerate(g2.most_common(8))))
print("FOTOS_AVESSO", ";".join(f"a{q}:{alvo(c[i,0:3], P[hit[i*len(gx):(i+1)*len(gx)][avesso[i*len(gx):(i+1)*len(gx)]][0]].mean(0)-c[i,0:3])}:62" for q, (n, k, i) in enumerate(lista[:8])))
json.dump([[int(n), k[0], [int(x) for x in k[1]], c[i].tolist()] for n, k, i in lista], open(SAIDA / f"buracos_{fase}.json", "w"))
