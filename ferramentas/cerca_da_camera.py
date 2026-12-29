"""Paredes, lajes e vigas de verdade viram uma cerca que so a camera sente: ela nao entra em parede, teto, viga nem armario grande.
python ferramentas/cerca_da_camera.py [fase ...]   le assets/cenario/<fase>.glb e escreve assets/cenario/luz/<fase>_camera.bin
Rodar depois de assar a fase."""
import sys, json, struct, pathlib
import numpy as np
P = pathlib.Path(__file__).resolve().parents[1] / "assets" / "cenario"
FASES = ["bar", "estacao", "hotel", "frigorifico", "praca", "secretaria", "galeria"]
FORA = ("pixo", "fig_", "luz_", "tela_", "vidro", "folha", "fio", "carimbo", "cartaz", "palmeira", "arvore", "capim")
TIPO = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NUM = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

def ler(g, b, i):
    a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; t = TIPO[a["componentType"]]; n = NUM[a["type"]]
    o = v.get("byteOffset", 0) + a.get("byteOffset", 0); passo = v.get("byteStride", 0) or t().itemsize * n
    r = np.lib.stride_tricks.as_strided(np.frombuffer(b, np.uint8, offset=o)[:passo * (a["count"] - 1) + t().itemsize * n].copy(), (a["count"], t().itemsize * n), (passo, 1)).copy()
    return r.view(t).reshape(a["count"], n)

for f in sys.argv[1:] or FASES:
    c = (P / f"{f}.glb").read_bytes(); nj = struct.unpack_from("<I", c, 12)[0]; g = json.loads(c[20:20 + nj]); b = c[28 + nj:]
    fica = []; tot = 0
    for no in g["nodes"]:
        if "mesh" not in no: continue
        assert not ({"rotation", "scale", "matrix"} & set(no)), no["name"]
        d = np.array(no.get("translation", [0, 0, 0]))
        for p in g["meshes"][no["mesh"]]["primitives"]:
            mat = g["materials"][p["material"]]["name"]
            if mat.startswith(FORA) or "folha" in mat: continue
            v = ler(g, b, p["attributes"]["POSITION"]).astype(np.float32) + d; t = v[ler(g, b, p["indices"]).reshape(-1, 3).astype(np.int64)]; tot += len(t)
            e = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); area = np.linalg.norm(e, axis=1) / 2
            lado = np.linalg.norm(t - np.roll(t, 1, 1), axis=2); fino = 2 * area / np.maximum(lado.max(1), 1e-6)     # altura do triangulo: tira cano, fio e filete
            fica.append(t[(area > 0.045) & (fino > 0.09)])
    t = np.concatenate(fica).astype(np.float32); t.tofile(P / "luz" / f"{f}_camera.bin"); print(f, tot, "->", len(t), "triangulos")
